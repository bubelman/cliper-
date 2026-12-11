"""Lädt Untertitel (Transkripte) von YouTube-Tutorials, damit Claude sie lesen kann (Levin 11.12.)."""
import json, re, subprocess, sys
from pathlib import Path

ZIEL = Path("arbeit/tutorials")
ZIEL.mkdir(parents=True, exist_ok=True)
SUCHEN = [
    "how to grow a clipping channel youtube shorts",
    "how I edit viral streamer clips shorts",
    "youtube shorts algorithm explained 2026",
    "clip farming tutorial kai cenat clips",
    "how to get more views on youtube shorts retention hook",
    "tiktok clipping account grow from 0",
]
uebersicht = []
for suche in SUCHEN:
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "-J", f"ytsearch4:{suche}"],
                       capture_output=True, text=True)
    try:
        eintraege = json.loads(r.stdout).get("entries") or []
    except Exception:
        print("Suche fehlgeschlagen:", suche, r.stderr[-300:]); continue
    for e in eintraege:
        vid = e.get("id")
        if not vid or (ZIEL / f"{vid}.txt").exists():
            continue
        vtts = []
        for client in ("default", "web_safari", "tv", "mweb"):
            extra = [] if client == "default" else ["--extractor-args", f"youtube:player_client={client}"]
            rr = subprocess.run([sys.executable, "-m", "yt_dlp", "--skip-download", "--write-auto-subs", "--write-subs",
                                 "--sub-langs", "en.*,en", "--sub-format", "vtt", *extra,
                                 "-o", str(ZIEL / f"{vid}.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"],
                                capture_output=True, text=True)
            vtts = sorted(ZIEL.glob(f"{vid}*.vtt"))
            if vtts:
                break
            print("  ", client, (rr.stderr or rr.stdout).strip()[-200:])
        if not vtts:
            print("keine Untertitel:", vid); continue
        zeilen, letzte = [], ""
        for z in vtts[0].read_text(encoding="utf-8", errors="replace").splitlines():
            z = re.sub(r"<[^>]+>", "", z).strip()
            if not z or "-->" in z or z.startswith(("WEBVTT", "Kind:", "Language:")) or z == letzte:
                continue
            zeilen.append(z); letzte = z
        for v in vtts: v.unlink()
        text = " ".join(zeilen)
        kopf = f"Titel: {e.get('title')}\nKanal: {e.get('channel') or e.get('uploader')}\nViews: {e.get('view_count')}\nLink: https://www.youtube.com/watch?v={vid}\nSuche: {suche}\n\n"
        (ZIEL / f"{vid}.txt").write_text(kopf + text, encoding="utf-8")
        uebersicht.append({"id": vid, "titel": e.get("title"), "views": e.get("view_count"), "woerter": len(text.split())})
        print("ok:", vid, e.get("title"))
(ZIEL / "uebersicht.json").write_text(json.dumps(uebersicht, ensure_ascii=False, indent=1), encoding="utf-8")
