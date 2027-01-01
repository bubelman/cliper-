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


# 23.12. (Levin, B): Der Look der Texte wechselt von Clip zu Clip, damit es nicht nach
# Massen-Vorlage aussieht (YouTube/Instagram bremsen seit 2026 Vorlagen-Bearbeitung in Masse).
STILE = [
    {"farbe": "white", "rand": "borderw=7:bordercolor=black"},
    {"farbe": "0xFFE14D", "rand": "borderw=7:bordercolor=black"},
    {"farbe": "white", "rand": "box=1:boxcolor=black@0.62:boxborderw=16"},
    {"farbe": "black", "rand": "box=1:boxcolor=white@0.92:boxborderw=16"},
    {"farbe": "0x8FF0FF", "rand": "borderw=7:bordercolor=black"},
    {"farbe": "white", "rand": "box=1:boxcolor=0xE0245E@0.85:boxborderw=16"},
]
OBEN_Y = [210, 250, 300, 340]          # Höhe des oberen Texts (1920 hoch), wechselt mit
MITTE_Y = 1200                         # zweiter Text im unteren Drittel
MITTE_SEK = 2.8


def stil_fuer(schluessel):
    """Fester, aber pro Clip verschiedener Stil (gleicher Clip -> gleicher Look)."""
    h = sum((i + 1) * ord(z) for i, z in enumerate(str(schluessel or "")))
    return STILE[h % len(STILE)], OBEN_Y[(h // len(STILE)) % len(OBEN_Y)]


def text_filter(text, von, bis, y0=250, stil=None):
    teile = zeilen(sauber(text).upper())
    if not teile:
        return []
    stil = stil or STILE[0]
    groesse = 66 if max(len(x) for x in teile) <= 16 else 56
    aus = []
    for i, z in enumerate(teile):
        y = y0 + i * (groesse + 14 + (24 if "box=1" in stil["rand"] else 0))
        aus.append(f"drawtext=fontfile='{SCHRIFT}':text='{esc(z)}':fontsize={groesse}:fontcolor={stil['farbe']}:"
                   f"{stil['rand']}:x=(w-text_w)/2:y={y}:enable='between(t,{von:.2f},{bis:.2f})'")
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


COLD_MAX = 2.2   # 28.12.: 3,5 → 2,2 (Kurven aller Shorts: Neustart nach dem Cold Open ist der erste große Abfall; Recherche: Teaser max. ~2 s)


PUNCH_IN = False   # 01.01.: Zoom 1,12x aufs ganze Bild ließ die Trennlinie Facecam/Spiel springen (7 von 9 Clips)


def text_ueber_gesicht(quelle, y, text):
    """01.01.: Oberen Text über die Stirn setzen statt auf die Augen. Kein Platz über dem Gesicht ->
    direkt unter das Gesicht, aber über der Trennlinie (y < 900). Ohne Gesicht: y bleibt."""
    if not text:
        return y
    try:
        import cv2
        ARBEIT.mkdir(exist_ok=True)
        tmp = ARBEIT / f"_gesicht_{Path(str(quelle)).stem}.jpg"   # 01.01.: eigener Name je Clip
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "1.0", "-i", str(quelle), "-frames:v", "1",
                        "-vf", "scale=1080:1920", str(tmp)], check=True)
        bild = cv2.imread(str(tmp))
        modell = Path(__file__).parent / "modelle" / "face_detection_yunet_2023mar.onnx"
        det = cv2.FaceDetectorYN.create(str(modell), "", (bild.shape[1], bild.shape[0]), 0.6, 0.3, 50)
        _, treffer = det.detect(bild)
        if treffer is None:
            return y
        x, fy, w, h = [int(v) for v in max(treffer, key=lambda t: t[2] * t[3])[:4]]
        try:
            block = len(zeilen(sauber(text).upper())) * 94 + 20   # 01.01.: echte Zeilenzahl, Box-Stil 94 px/Zeile
        except Exception:
            block = 3 * 94 + 20
        if fy - 30 - block >= 150:                       # 01.01.: nicht in die obere App-Leiste (vorher 70)
            return min(y, fy - 30 - block)
        unten = fy + h + 40
        if unten + block <= 940:
            return unten
        return 150
    except Exception:
        return y


def brenne(quelle, ziel, oben, ende, teaser=True, coldopen=None, mitte="", schluessel=""):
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
                t_von, t_bis = a, min(b, a + COLD_MAX)   # 28.12.: auch geplante Cold Opens höchstens COLD_MAX
        if t_von is None and spitze is not None and 3.5 <= spitze <= d * 0.8:   # 01.01.: nicht das Ende vorwegnehmen
            satz = satz_um(quelle, spitze, d)
            if satz and satz[0] >= 2.0:
                t_von, t_bis = satz
            else:
                t_von = max(0.0, min(spitze - 0.9, d - TEASER_SEK))
                t_bis = t_von + TEASER_SEK
    t_len = (t_bis - t_von) if t_von is not None else 0.0
    if t_von is not None and d + t_len > 32.0:
        # 01.01.: sonst über 32 s (Levins Grenze 12–32 s) -> Cold Open kürzen oder weglassen
        t_len = max(0.0, 32.0 - d)
        if t_len < 0.8:
            t_von = t_bis = None
            t_len = 0.0
        else:
            t_bis = t_von + t_len
    d += t_len
    stil, oben_y = stil_fuer(schluessel or Path(str(quelle)).name)
    oben_y = text_ueber_gesicht(quelle, oben_y, oben)   # 01.01.: Text lag bei 9 von 9 Clips auf Augen/Stirn
    if oben:
        filter_ += text_filter(oben, 0, min(OBEN_SEK, d), oben_y, stil)
    # 23.12. (Levin, A): zweiter kurzer Text in der Mitte, der die Geschichte weitererzählt
    if mitte and d > OBEN_SEK + ENDE_SEK + MITTE_SEK + 1.0:
        # 28.12.: früher bei ~45 %; Kurven aller 13 Shorts fallen am stärksten zwischen 4 und 8 s,
        # direkt nachdem der obere Text weg ist -> Text in der Mitte schließt jetzt direkt an (4,2 s).
        m_von = min(OBEN_SEK + 0.2, d - ENDE_SEK - MITTE_SEK - 0.5)
        filter_ += text_filter(mitte, m_von, m_von + MITTE_SEK, MITTE_Y, stil)
    if ende and d > OBEN_SEK + ENDE_SEK:
        filter_ += text_filter(ende, d - ENDE_SEK, d + 1, oben_y, stil)
    if not filter_ and t_von is None:
        return False
    # Punch-In (14.12., Tutorials): kurzer Zoom 1,12x auf den Höhepunkt (und im Cold Open)
    zooms = []
    if spitze is not None:
        zooms.append((spitze + t_len - 0.3, spitze + t_len + 1.0))
    if t_von is not None:
        zooms.append((0.0, t_len))
    zoom = ""
    if zooms and PUNCH_IN:
        an = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in zooms)
        zoom = (";[vz]split[za][zb];[zb]crop=iw/1.12:ih/1.12,scale=1080:1920,setsar=1[zc];"
                f"[za]scale=1080:1920,setsar=1[zd];[zd][zc]overlay=0:0:enable='{an}'[vt]")
    if not zoom:
        zoom = ";[vz]null[vt]"
    text = ("," + ",".join(filter_)) if filter_ else ""
    if t_von is None:
        fc = (f"[0:v]null[vz]{zoom};[vt]null{text}[v];"
              f"[0:a]afade=t=out:st={max(0, d - 0.08):.2f}:d=0.08,aresample=48000[a]")   # 01.01.: weiches Ende
        befehl = ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "160k"]
    else:
        fc = (f"[0:v]trim={t_von:.2f}:{t_bis:.2f},setpts=PTS-STARTPTS[tv];"
              f"[0:a]atrim={t_von:.2f}:{t_bis:.2f},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d=0.04,afade=t=out:st={max(0, t_len - 0.06):.2f}:d=0.06[ta];"
              "[0:v]setpts=PTS-STARTPTS[gv];[0:a]asetpts=PTS-STARTPTS[ga];"
              f"[tv][ta][gv][ga]concat=n=2:v=1:a=1[vz][ca]{zoom};[vt]null{text}[v];"
              f"[ca]afade=t=out:st={max(0, d - 0.08):.2f}:d=0.08,aresample=48000[a]")   # 01.01.: weiches Ende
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
            if schnitt and len(schnitt) == 2 and float(schnitt[1]) - float(schnitt[0]) >= 12:
                if cold and len(cold) == 2:   # 01.01.: nur verschieben, wenn wirklich geschnitten wird
                    cold = [float(cold[0]) - float(schnitt[0]), float(cold[1]) - float(schnitt[0])]
                kurz = ARBEIT / ("s_" + name)
                r0 = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{float(schnitt[0]):.2f}",
                                     "-to", f"{float(schnitt[1]):.2f}", "-i", str(quelle),
                                     "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                     "-af", "afade=t=in:d=0.03", "-c:a", "aac", "-b:a", "160k", str(kurz)])
                if r0.returncode != 0 or not kurz.exists():
                    raise RuntimeError("Zuschneiden fehlgeschlagen")
                quelle = kurz
            if not brenne(quelle, ziel, p.get("oben", ""), p.get("ende", ""), p.get("teaser", True) is not False, cold,
                          p.get("mitte", ""), p.get("id", "")):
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
