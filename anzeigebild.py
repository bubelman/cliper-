"""Anzeigebild (Thumbnail) für einen YouTube-Short bauen (Levin 01.01.2027).

01.01. zweite Fassung (Test an 10 Clips: nur 1 von 10 gut): nimmt die 5 lautesten Momente,
sucht in jedem das Bild mit dem größten, schärfsten Gesicht, zoomt auf das Gesicht
(füllt ca. 45 % der Breite) und schreibt 1-3 große Wörter darüber oder darunter.
Bilder aus der Zeit, in der der eigene obere oder End-Text eingebrannt ist, werden gemieden.

Aufruf:  python anzeigebild.py <video> <ziel.jpg> "HE FELL" [sekunde]
"""
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

SCHRIFT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MODELL = Path(__file__).parent / "modelle" / "face_detection_yunet_2023mar.onnx"
TEXT_FREI_AB = 4.3      # der eigene obere Text steht 0-4 s im Bild
ENDE_TEXT = 3.2         # die End-Frage steht in den letzten ~3 s


def dauer(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def laute_momente(video, anzahl=5):
    """Die lautesten Momente (ebur128 M), mind. 1,5 s auseinander, möglichst ohne eigenen Text im Bild."""
    d = dauer(video)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-vn", "-i", str(video),
                        "-filter_complex", "ebur128=peak=none", "-f", "null", "-"],
                       capture_output=True, text=True)
    werte = [(float(t), float(m)) for t, m in re.findall(r"t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)", r.stderr)]
    frei = [(t, m) for t, m in werte if TEXT_FREI_AB <= t <= d - ENDE_TEXT] or \
           [(t, m) for t, m in werte if 0.5 <= t <= d - 0.5] or [(d / 2, 0)]
    frei.sort(key=lambda x: -x[1])
    gewaehlt = []
    for t, _ in frei:
        if all(abs(t - g) >= 1.5 for g in gewaehlt):
            gewaehlt.append(t)
        if len(gewaehlt) >= anzahl:
            break
    return gewaehlt


def bild_bei(video, sek):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{sek:.2f}", "-i", str(video), "-frames:v", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    if not r.stdout:
        return None
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)


def bestes_gesicht(bild):
    det = cv2.FaceDetectorYN.create(str(MODELL), "", (bild.shape[1], bild.shape[0]), 0.6, 0.3, 50)
    _, treffer = det.detect(bild)
    if treffer is None:
        return None
    t = max(treffer, key=lambda t: t[2] * t[3])
    x, y, w, h = [int(v) for v in t[:4]]
    if w < 60:
        return None
    # Mund offen: Abstand Mundmitte zu Nase im Verhältnis zur Gesichtshöhe (YuNet-Punkte)
    mund = max(0.0, ((t[11] + t[13]) / 2 - t[9]) / max(1, h))
    gx, gy = max(0, x), max(0, y)
    ausschnitt = cv2.cvtColor(bild[gy:gy + h, gx:gx + w], cv2.COLOR_BGR2GRAY)
    schaerfe = cv2.Laplacian(ausschnitt, cv2.CV_64F).var() if ausschnitt.size else 0
    return {"x": x, "y": y, "w": w, "h": h, "schaerfe": schaerfe, "mund": mund}


def waehle_bild(video, sekunde=None):
    """Bestes Bild: großes, scharfes Gesicht, offener Mund (Reaktion)."""
    zeiten = [float(sekunde)] if sekunde is not None else \
        [t + dt for t in laute_momente(video) for dt in (0.1, 0.3, 0.6)]
    d = dauer(video)
    # kein Gesicht in den lauten Momenten -> jede Sekunde im freien Bereich durchsuchen
    reserve = [x * 1.0 for x in range(int(TEXT_FREI_AB), int(max(TEXT_FREI_AB + 1, d - ENDE_TEXT)))]
    best = None
    for t in zeiten + [None] + reserve:
        if t is None:
            if best is not None and best[0] > 0:
                break
            continue
        bild = bild_bei(video, t)
        if bild is None:
            continue
        bild = cv2.resize(bild, (1080, 1920))
        g = bestes_gesicht(bild)
        if g is None or g["schaerfe"] < 40:
            wert = 0.0
        else:
            wert = 0.5 * min(1, g["w"] / 500) + 0.3 * min(1, g["schaerfe"] / 400) + 0.2 * min(1, g["mund"] / 0.5)
        if best is None or wert > best[0]:
            best = (wert, t, bild, g)
    return best


def auf_gesicht_zoomen(bild, g):
    """Ausschnitt 9:16 um das Gesicht, sodass es ca. 45 % der Breite füllt (höchstens 2,5x Zoom)."""
    if g is None:
        return bild, None
    zoom = min(2.5, max(1.0, 0.45 * 1080 / g["w"]))
    bw, bh = int(1080 / zoom), int(1920 / zoom)
    cx, cy = g["x"] + g["w"] // 2, g["y"] + g["h"] // 2
    x0 = min(max(0, cx - bw // 2), 1080 - bw)
    y0 = min(max(0, cy - int(bh * 0.45)), 1920 - bh)   # Gesicht etwas über der Mitte -> Platz für Text
    neu = {"x": int((g["x"] - x0) * zoom), "y": int((g["y"] - y0) * zoom),
           "w": int(g["w"] * zoom), "h": int(g["h"] * zoom)}
    return cv2.resize(bild[y0:y0 + bh, x0:x0 + bw], (1080, 1920), interpolation=cv2.INTER_LANCZOS4), neu


def zeilen_fuer(text):
    w = text.upper().split()
    if len(w) <= 2:
        return [" ".join(w)] if len(" ".join(w)) <= 11 else w
    # 3+ Wörter: so teilen, dass beide Zeilen ähnlich lang sind
    teil = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return [" ".join(w[:teil]), " ".join(w[teil:])]


def esc(t):
    return t.replace("\\", "\\\\").replace("'", "\u2019").replace(":", "\\:").replace("%", "\\%")


def baue(video, ziel, text, sekunde=None):
    erg = waehle_bild(video, sekunde)
    if erg is None:
        raise RuntimeError("kein Bild gefunden")
    _, sek, bild, g = erg
    bild, g2 = auf_gesicht_zoomen(bild, g)   # Gesichtslage aus dem Zoom umgerechnet (Neu-Erkennung war unzuverlässig)
    tmp = Path(ziel).with_suffix(".roh.png")
    cv2.imwrite(str(tmp), bild)
    zeilen = zeilen_fuer(text)
    laenge = max(len(z) for z in zeilen)
    groesse = 170 if laenge <= 8 else 140 if laenge <= 11 else 112
    block = len(zeilen) * int(groesse * 1.12)
    if g2 and g2["y"] - 40 - block >= 100:
        y0 = g2["y"] - 40 - block                                   # über dem Kopf
    elif g2:
        y0 = min(g2["y"] + g2["h"] + 60, 1920 - block - 300)        # unter dem Kinn, nicht in die Titel-Leiste
    else:
        y0 = 150
    filter_ = ["eq=contrast=1.08:saturation=1.2"]
    for i, z in enumerate(zeilen):
        farbe = "0xFFE600" if i == len(zeilen) - 1 and len(zeilen) > 1 else "white"   # letzte Zeile gelb
        filter_.append(f"drawtext=fontfile='{SCHRIFT}':text='{esc(z)}':fontsize={groesse}:fontcolor={farbe}:"
                       f"borderw=16:bordercolor=black:shadowx=6:shadowy=6:shadowcolor=black@0.6:"
                       f"x=(w-text_w)/2:y={y0 + i * int(groesse * 1.12)}")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), "-vf", ",".join(filter_),
                    "-q:v", "3", str(ziel)], check=True)
    tmp.unlink(missing_ok=True)
    if Path(ziel).stat().st_size > 1_900_000:      # YouTube-Grenze am Handy: 2 MB
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ziel), "-q:v", "6", str(ziel)], check=True)
    return sek


if __name__ == "__main__":
    v, z, t = sys.argv[1], sys.argv[2], sys.argv[3]
    s = sys.argv[4] if len(sys.argv) > 4 else None
    print(f"Anzeigebild bei {baue(v, z, t, s):.2f} s -> {z}")
