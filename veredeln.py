"""Eigener Kontext-Text auf Clips (Levin 11.12.2026).

YouTube bremst seit 1.10.2026 Shorts, die fremde Clips ohne eigenen Beitrag hochladen.
Deshalb bekommt jeder Clip vor dem Posten eine eigene Einordnung:
  "oben": kurze Kontext-Zeile am Anfang (was vorher war / warum es wichtig ist)
  "ende": Frage an die Zuschauer in den letzten Sekunden
Die Texte schreibt der tägliche Task in clips/buffer_plan.json. Dieses Skript brennt sie ein,
lädt das Ergebnis als GitHub-Release hoch und ersetzt die url (Original bleibt in url_original).
"""
import array, json, os, re, subprocess, sys, time, unicodedata, urllib.request
from pathlib import Path

PLAN = Path(__file__).parent / "clips" / "buffer_plan.json"
ARBEIT = Path("veredelt_tmp")
SCHRIFT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
OBEN_SEK = 4.0
ENDE_SEK = 3.0


def sauber(text):
    t = "".join(z for z in unicodedata.normalize("NFKC", text or "")
                if ord(z) < 0x2000 and unicodedata.category(z)[0] != "C")
    return re.sub(r"\s+", " ", t).strip()


def zeilen(text, breite=22, maximal=3):
    aus, z = [], ""
    for w in text.split():
        if z and len(z) + 1 + len(w) > breite:
            aus.append(z)
            z = w
        else:
            z = (z + " " + w).strip()
    if z:
        aus.append(z)
    return aus[:maximal]


def esc(s):
    return (s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")
             .replace("%", "\\%").replace(",", "\\,"))


def text_filter(text, von, bis, y0=250):
    teile = zeilen(sauber(text).upper())
    if not teile:
        return []
    groesse = 66 if max(len(x) for x in teile) <= 16 else 56
    aus = []
    for i, z in enumerate(teile):
        y = y0 + i * (groesse + 14)
        aus.append(f"drawtext=fontfile='{SCHRIFT}':text='{esc(z)}':fontsize={groesse}:fontcolor=white:"
                   f"borderw=7:bordercolor=black:x=(w-text_w)/2:y={y}:enable='between(t,{von:.2f},{bis:.2f})'")
    return aus


def dauer(datei):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(datei)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


TEASER_SEK = 1.4   # 14.12. (Levin: „mehr als 1000 Views“): Clip startet mit dem Höhepunkt


def lautester_moment(datei, fenster=0.5):
    """Sekunde mit dem lautesten Ton (gleitendes Fenster), ohne numpy."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(datei), "-ac", "1", "-ar", "8000",
                        "-f", "s16le", "-"], capture_output=True)
    a = array.array("h", r.stdout)
    if not a:
        return None
    schritt = 800                       # 0,1 s
    energie = [sum(x * x for x in a[i:i + schritt:4]) for i in range(0, len(a), schritt)]
    n = max(1, int(fenster * 10))
    best, best_i = -1, 0
    for i in range(len(energie) - n):
        e = sum(energie[i:i + n])
        if e > best:
            best, best_i = e, i
    return (best_i + n / 2) / 10.0


def stille(datei, db=-30, mind=0.2):
    """Sprechpausen (Start, Ende) - für Cold Opens, die nicht mitten im Wort anfangen."""
    r = subprocess.run(["ffmpeg", "-i", str(datei), "-af", f"silencedetect=n={db}dB:d={mind}", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(st, en + [dauer(datei)] * (len(st) - len(en))))


def satz_um(datei, spitze, d):
    """21.12. (Levin: „es ist viel besser, mach das bei allen so“): statt eines Fetzens um den
    lautesten Moment den ganzen Satz/Ausruf zwischen zwei Sprechpausen als Cold Open nehmen."""
    pausen = stille(datei)
    von = max([e for s, e in pausen if e <= spitze] + [0.0])
    bis = min([s for s, e in pausen if s >= spitze] + [d])
    von, bis = max(0.0, von - 0.05), min(d, bis + 0.1)
    if 1.0 <= bis - von <= COLD_MAX:
        return von, bis
    return None


COLD_MAX = 3.5


def brenne(quelle, ziel, oben, ende, teaser=True, coldopen=None):
    d = dauer(quelle)
    filter_ = []
    # Cold Open: 1) vom Task gewählter Kernsatz (Feld "coldopen": [von, bis]),
    # 2) sonst der ganze Satz um den lautesten Moment, 3) sonst 1,4 s um den lautesten Moment
    t_von = t_bis = None
    spitze = lautester_moment(quelle) if d >= 12 else None
    if teaser and d >= 12:
        if coldopen and len(coldopen) == 2:
            a, b = max(0.0, float(coldopen[0])), min(d, float(coldopen[1]))
            if 0.8 <= b - a <= 4.5 and a >= 1.5:
                t_von, t_bis = a, b
        if t_von is None and spitze is not None and spitze >= 3.5:
            satz = satz_um(quelle, spitze, d)
            if satz and satz[0] >= 2.0:
                t_von, t_bis = satz
            else:
                t_von = max(0.0, min(spitze - 0.9, d - TEASER_SEK))
                t_bis = t_von + TEASER_SEK
    t_len = (t_bis - t_von) if t_von is not None else 0.0
    d += t_len
    if oben:
        filter_ += text_filter(oben, 0, min(OBEN_SEK, d))
    if ende and d > OBEN_SEK + ENDE_SEK:
        filter_ += text_filter(ende, d - ENDE_SEK, d + 1)
    if not filter_ and t_von is None:
        return False
    # Punch-In (14.12., Tutorials): kurzer Zoom 1,12x auf den Höhepunkt (und im Cold Open)
    zooms = []
    if spitze is not None:
        zooms.append((spitze + t_len - 0.3, spitze + t_len + 1.0))
    if t_von is not None:
        zooms.append((0.0, t_len))
    zoom = ""
    if zooms:
        an = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in zooms)
        zoom = (";[vz]split[za][zb];[zb]crop=iw/1.12:ih/1.12,scale=1080:1920,setsar=1[zc];"
                f"[za]scale=1080:1920,setsar=1[zd];[zd][zc]overlay=0:0:enable='{an}'[vt]")
    text = ("," + ",".join(filter_)) if filter_ else ""
    if t_von is None:
        fc = f"[0:v]null[vz]{zoom if zoom else ';[vz]null[vt]'};[vt]null{text}[v]"
        befehl = ["-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:a", "copy"]
    else:
        fc = (f"[0:v]trim={t_von:.2f}:{t_bis:.2f},setpts=PTS-STARTPTS[tv];"
              f"[0:a]atrim={t_von:.2f}:{t_bis:.2f},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d=0.04,afade=t=out:st={max(0, t_len - 0.06):.2f}:d=0.06[ta];"
              "[0:v]setpts=PTS-STARTPTS[gv];[0:a]asetpts=PTS-STARTPTS[ga];"
              f"[tv][ta][gv][ga]concat=n=2:v=1:a=1[vz][a]{zoom};[vt]null{text}[v]")
        befehl = ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "160k"]
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(quelle), *befehl,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                        "-movflags", "+faststart", str(ziel)])
    brenne.teaser = t_von is not None
    brenne.coldopen = [round(t_von, 2), round(t_bis, 2)] if t_von is not None else None
    return r.returncode == 0 and ziel.exists() and ziel.stat().st_size > 50000


def main():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    liste = plan if isinstance(plan, list) else next(v for v in plan.values() if isinstance(v, list))
    offen = [p for p in liste if (p.get("oben") or p.get("ende")) and not p.get("veredelt")
             and p.get("status") in ("offen", "manuell")]
    if not offen:
        print("nichts zu veredeln")
        return
    # 23.12.: Titel/Texte aufräumen (falsche Zeichen, kaputte Hashtags), siehe titel_check.py
    try:
        import titel_check
        for p in offen:
            for w in titel_check.putze(p):
                print(f"Titel-Check {p.get('id')}: {w}")
    except Exception as fehler:
        print(f"Titel-Check übersprungen ({fehler})")
    ARBEIT.mkdir(exist_ok=True)
    repo = os.environ.get("GITHUB_REPOSITORY", "bubelman/cliper-")
    tag = "veredelt-" + time.strftime("%Y%m%d-%H%M")
    subprocess.run(["gh", "release", "create", tag, "--title", tag, "--notes", "Clips mit eigenem Kontext-Text",
                    "-R", repo], check=False)
    for p in offen:
        name = Path(p["url"].split("?")[0]).name
        quelle, ziel = ARBEIT / ("q_" + name), ARBEIT / name
        try:
            urllib.request.urlretrieve(p["url"], quelle)
            # 19.12. (Levin: „du kannst den Clip noch ändern, wenn die [Prüfer] Fehler finden“):
            # optionales Feld "schnitt": [start, ende] in Sekunden -> Clip vorher neu zuschneiden
            schnitt = p.get("schnitt")
            cold = p.get("coldopen")       # Sekunden im Original-Clip wie "schnitt"
            if schnitt and cold and len(cold) == 2:
                cold = [float(cold[0]) - float(schnitt[0]), float(cold[1]) - float(schnitt[0])]
            if schnitt and len(schnitt) == 2 and float(schnitt[1]) - float(schnitt[0]) >= 12:
                kurz = ARBEIT / ("s_" + name)
                r0 = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{float(schnitt[0]):.2f}",
                                     "-to", f"{float(schnitt[1]):.2f}", "-i", str(quelle),
                                     "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                     "-c:a", "aac", "-b:a", "160k", str(kurz)])
                if r0.returncode != 0 or not kurz.exists():
                    raise RuntimeError("Zuschneiden fehlgeschlagen")
                quelle = kurz
            if not brenne(quelle, ziel, p.get("oben", ""), p.get("ende", ""), p.get("teaser", True) is not False, cold):
                raise RuntimeError("ffmpeg fehlgeschlagen")
            p["teaser"] = bool(getattr(brenne, "teaser", False))
            p["coldopen_genutzt"] = getattr(brenne, "coldopen", None)
            r = subprocess.run(["gh", "release", "upload", tag, str(ziel), "--clobber", "-R", repo],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(r.stderr[-200:])
            p["url_original"] = p["url"]
            p["url"] = f"https://github.com/{repo}/releases/download/{tag}/{name}"
            p["veredelt"] = True
            p.pop("veredelt_fehler", None)
            print("veredelt:", p["id"])
        except Exception as fehler:
            p["veredelt_fehler"] = str(fehler)[:200]
            print("FEHLER beim Veredeln:", p["id"], fehler)
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
