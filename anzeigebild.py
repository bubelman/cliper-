"""Anzeigebild (Thumbnail) für einen YouTube-Short bauen (Levin 01.01.2027).

Nimmt das Standbild mit der stärksten Reaktion (lautester Moment, nicht ganz am Anfang/Ende)
oder eine vorgegebene Sekunde, macht es 1080x1920 und schreibt 1-3 große Wörter darauf
(weiß mit dicker schwarzer Kontur, oberes Drittel, damit das Gesicht frei bleibt).
Immer derselbe Look, damit der Kanal wiedererkennbar wird.

Aufruf:  python anzeigebild.py <video> <ziel.jpg> "HE FELL" [sekunde]
"""
import re
import subprocess
import sys
from pathlib import Path

SCHRIFT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def dauer(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def lautester_moment(video):
    """Sekunde mit der höchsten Momentan-Lautheit (ebur128 M), zwischen 15 % und 85 % des Clips."""
    d = dauer(video)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video),
                        "-filter_complex", "ebur128=peak=none", "-f", "null", "-"],
                       capture_output=True, text=True)
    best, best_t = -999.0, d * 0.5
    for t, m in re.findall(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)", r.stderr):
        t, m = float(t), float(m)
        if d * 0.15 <= t <= d * 0.85 and m > best:
            best, best_t = m, t
    # Gesicht reagiert meist kurz nach dem lautesten Ton
    return min(best_t + 0.2, d - 0.3)


def text_hoehe(video, sek, block_h):
    """Text dorthin, wo er das Gesicht nicht verdeckt: über dem Gesicht, wenn oben genug Platz ist,
    sonst darunter. Ohne erkanntes Gesicht: oberes Drittel (y=300)."""
    try:
        import cv2
        tmp = "/tmp/_ab_frame.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{sek:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", tmp], check=True)
        bild = cv2.imread(tmp)
        modell = Path(__file__).parent / "modelle" / "face_detection_yunet_2023mar.onnx"
        det = cv2.FaceDetectorYN.create(str(modell), "", (bild.shape[1], bild.shape[0]), 0.6, 0.3, 50)
        _, treffer = det.detect(bild)
        gesichter = [] if treffer is None else [tuple(int(v) for v in t[:4]) for t in treffer if t[2] >= 140]
        if len(gesichter) == 0:
            return 300
        x, y, w, h = max(gesichter, key=lambda g: g[2] * g[3])
        oben = y - 60                  # Stirn/Haare frei lassen
        if oben - block_h >= 120:
            return max(120, oben - block_h)
        unten = y + h + 80
        return min(unten, 1920 - block_h - 260)   # nicht in die Titel-Leiste unten
    except Exception:
        return 300


def esc(t):
    return t.replace("\\", "\\\\").replace("'", "\u2019").replace(":", "\\:").replace("%", "\\%")


def baue(video, ziel, text, sekunde=None):
    sek = lautester_moment(video) if sekunde is None else float(sekunde)
    text = text.upper().strip()
    woerter = text.split()
    zeilen = [" ".join(woerter[:2]), " ".join(woerter[2:])] if len(woerter) > 2 else [text]
    zeilen = [z for z in zeilen if z]
    groesse = 150 if max(len(z) for z in zeilen) <= 9 else 118
    filter_ = ["scale=1080:1920:force_original_aspect_ratio=increase", "crop=1080:1920",
               "eq=contrast=1.08:saturation=1.15"]
    y0 = text_hoehe(video, sek, len(zeilen) * int(groesse * 1.15))
    for i, z in enumerate(zeilen):
        filter_.append(f"drawtext=fontfile='{SCHRIFT}':text='{esc(z)}':fontsize={groesse}:fontcolor=white:"
                       f"borderw=14:bordercolor=black:x=(w-text_w)/2:y={y0 + i * int(groesse * 1.15)}")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{sek:.2f}", "-i", str(video),
                    "-frames:v", "1", "-vf", ",".join(filter_), "-q:v", "3", str(ziel)], check=True)
    # YouTube-Grenze am Handy: 2 MB
    if Path(ziel).stat().st_size > 1_900_000:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ziel), "-q:v", "6", str(ziel)], check=True)
    return sek


if __name__ == "__main__":
    v, z, t = sys.argv[1], sys.argv[2], sys.argv[3]
    s = sys.argv[4] if len(sys.argv) > 4 else None
    print(f"Anzeigebild bei {baue(v, z, t, s):.2f} s -> {z}")
