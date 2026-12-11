"""Eigener Kontext-Text auf Clips (Levin 11.12.2026).

YouTube bremst seit 1.10.2026 Shorts, die fremde Clips ohne eigenen Beitrag hochladen.
Deshalb bekommt jeder Clip vor dem Posten eine eigene Einordnung:
  "oben": kurze Kontext-Zeile am Anfang (was vorher war / warum es wichtig ist)
  "ende": Frage an die Zuschauer in den letzten Sekunden
Die Texte schreibt der tägliche Task in clips/buffer_plan.json. Dieses Skript brennt sie ein,
lädt das Ergebnis als GitHub-Release hoch und ersetzt die url (Original bleibt in url_original).
"""
import json, os, re, subprocess, sys, time, unicodedata, urllib.request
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


def brenne(quelle, ziel, oben, ende):
    d = dauer(quelle)
    filter_ = []
    if oben:
        filter_ += text_filter(oben, 0, min(OBEN_SEK, d))
    if ende and d > OBEN_SEK + ENDE_SEK:
        filter_ += text_filter(ende, d - ENDE_SEK, d + 1)
    if not filter_:
        return False
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(quelle), "-vf", ",".join(filter_),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy",
                        "-movflags", "+faststart", str(ziel)])
    return r.returncode == 0 and ziel.exists() and ziel.stat().st_size > 50000


def main():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    liste = plan if isinstance(plan, list) else next(v for v in plan.values() if isinstance(v, list))
    offen = [p for p in liste if (p.get("oben") or p.get("ende")) and not p.get("veredelt")
             and p.get("status") in ("offen", "manuell")]
    if not offen:
        print("nichts zu veredeln")
        return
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
            if not brenne(quelle, ziel, p.get("oben", ""), p.get("ende", "")):
                raise RuntimeError("ffmpeg fehlgeschlagen")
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
