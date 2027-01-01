"""
Automatik: Holt das neueste Video (VOD) eines Kanals aus kanaele.txt,
lässt den Clipper daraus Clips schneiden und lädt sie für TikTok hoch.
Läuft einmal am Tag über die Windows-Aufgabenplanung.
"""
import re
import json, os, shutil, subprocess, sys, time
from pathlib import Path

HIER = Path(__file__).resolve().parent
os.chdir(HIER)
sys.path.insert(0, str(HIER))

KANAELE = HIER / "kanaele.txt"
ERLEDIGT = HIER / "arbeit" / "erledigte_videos.json"
# 23.12.: neu (vorher wurden abgelehnte Top-Clips bei jedem Lauf neu geladen und geprüft:
# 183 von 224 Ablehnungen in 7 Tagen waren Wiederholungen, z. B. „thats my what???“ 7x), Levin ja.
# {url: {"grund": ..., "datum": "YYYY-MM-DD", "titel": ...}} - wird von speichern.py mitgespeichert.
ABGELEHNT = HIER / "arbeit" / "abgelehnte_topclips.json"
ABGELEHNT_TAGE = 14   # Top-Clips gibt es nur für 7 Tage, ältere Einträge fliegen raus
ANZAHL = 20          # so viele Clips macht der Clipper pro Video
BEHALTEN = 20        # 21.12. (Levin: „gerne mehr als nur 10 Clips pro Tag bewerten“): alle guten hochladen
UNTERTITEL = False   # Untertitel automatisch einbrennen (True = an)
CLIP_SEKUNDEN = 60   # Länge des Grund-Clips (Varianten werden daraus geschnitten)
VORLAUF_SEKUNDEN = 4 # so viele Sekunden vor dem Höhepunkt starten
MAX_MINUTEN = 120
FACECAM_ANTEIL = 0.6   # 11.12.: Studie – Clips mit großem Gesicht schlagen Spiel-lastige 4,7–7,6x (vorher 0.5)
FACECAM_ALT = 0.42  # Höhe der Facecam oben (Levin 25.11.: „immer eine relativ große Facecam“, vorher 0.3)
FACECAM_ZOOM = 1.9    # 27.11.: enger um das Gesicht, damit oben nur Facecam ist (vorher 2.4)
FACECAM_ZOOM_ALT = 2.4     # Ausschnitt = so viel mal die Gesichtshöhe (kleiner = Gesicht größer, vorher 3.2)    # nur die ersten X Minuten eines Streams nutzen
SPERRE = HIER / "arbeit" / "automatik_laeuft.txt"
LOG = HIER / "arbeit" / "automatik_log.txt"
# Einmaliger Sonderauftrag (z. B. Levin 25.11.: Jynxzi-Schach-Clips zur Vorschau).
# {"kanal": "jynxzi", "suche": "chess", "vorschau": true} - wird nach dem Lauf gelöscht.
AUFTRAG = HIER / "arbeit" / "auftrag.json"
VORSCHAU = HIER / "clips" / "vorschau.json"
# 01.12. (Levin: „guck dir andere Clipper an, das muss besser werden“): Erfolgreiche Clip-Kanäle
# nehmen die Momente, die Zuschauer auf Twitch schon selbst geclippt haben (meiste Aufrufe =
# bewiesen gut), statt selbst im VOD zu raten. Deshalb zuerst die Top-Clips des Kanals,
# nur wenn es zu wenige gibt, wie bisher aus dem VOD.
TOPCLIPS = True
TOPCLIPS_ZEITRAUM = "7d"     # 24hr, 7d, 30d
ALT_AUFFUELLEN_BIS = 8       # 28.12.: unter so vielen neuen Top-Clips mit 30-Tage-Clips auffüllen (Levin)
ALT_FAKTOR = 3               # ältere Clips brauchen 3x so viele Aufrufe wie neue (nur die wirklich starken)
ALT_MAX = 10                 # höchstens so viele ältere Clips pro Kanal, Zeitraum und Lauf
ALT_ZEITRAEUME = []   # 01.01.2027 (Levin: „mach das, was am besten ist“): nur noch 24 h + 7 Tage. Agenten-Check: bei 5 von 9 Shorts hatten große Kanäle den Moment Wochen früher (z. B. Niko 205K). Vorher ["30d", "all"] (29.12.)
TOPCLIPS_MIN = 1             # 16.12.: kein VOD mehr als Ersatz; 24.12.: Tonspur-Suche in neuen Streams nur, wenn kein Top-Clip mind. 65 Krass-Punkte hat (KRASS_VOD_GRENZE, Levin)
TOPCLIPS_MAX_SEK = 70        # längere Clips überspringen
# 17.12.: Speeds Twitch-Clips hatten meist nur 30-185 Aufrufe und waren Werbespots, Reuploads
# oder sogar andere Streamer. Gute Läufe (Kai, Jynxzi) hatten 300 bis 165.000 Aufrufe.
TOPCLIPS_MIN_VIEWS = 150
# 24.12.: Kai und Jynxzi 150 -> 300, weil Prüfer-Noten 20.-24.12.: unter 300 Twitch-Aufrufen
# 9 Clips, Ø 3,5, keiner genommen; ab 300 Aufrufen 7 Clips, Ø 5,4. Speed bleibt 150 (seine
# genommenen Clips hatten nur 244 und 170 Aufrufe). Levin ja
TOPCLIPS_MIN_VIEWS_KANAL = {"kaicenat": 300, "jynxzi": 300}


def min_views(kanal):
    return TOPCLIPS_MIN_VIEWS_KANAL.get(kanal.lstrip("@").lower(), TOPCLIPS_MIN_VIEWS)


def log(text):
    zeile = f"{time.strftime('%Y-%m-%d %H:%M')}  {text}"
    print(zeile)
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(zeile + "\n")


def kanaele():
    if not KANAELE.exists():
        return []
    liste = []
    for zeile in KANAELE.read_text(encoding="utf-8").splitlines():
        zeile = zeile.strip()
        if zeile and not zeile.startswith("#"):
            liste.append(zeile)
    return liste


def videos_seite(kanal):
    if kanal.startswith("http"):
        return kanal
    if kanal.startswith("@"):                       # YouTube-Kanal
        return f"https://www.youtube.com/{kanal}/streams"
    return f"https://www.twitch.tv/{kanal}/videos?filter=archives&sort=time"


def neueste_videos(kanal, wie_viele=3, suche=None, max_alter_tage=None):
    befehl = [sys.executable, "-m", "yt_dlp", "--flat-playlist", "-J",
              "--playlist-end", str(wie_viele), videos_seite(kanal)]
    ergebnis = subprocess.run(befehl, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=180)
    if ergebnis.returncode != 0:
        raise RuntimeError(ergebnis.stderr.strip()[-300:])
    daten = json.loads(ergebnis.stdout)
    urls = []
    for e in daten.get("entries") or []:
        # laufende oder angekündigte Streams haben noch kein fertiges Video
        if e.get("live_status") in ("is_live", "is_upcoming", "post_live"):
            continue
        url = e.get("url") or e.get("webpage_url")
        if url and not url.startswith("http"):
            url = f"https://www.youtube.com/watch?v={url}"
        if suche and suche.lower() not in (e.get("title") or "").lower():
            continue
        if max_alter_tage:
            ts = e.get("timestamp") or e.get("release_timestamp")
            if not ts and e.get("upload_date"):
                try:
                    ts = time.mktime(time.strptime(e["upload_date"], "%Y%m%d"))
                except ValueError:
                    ts = None
            url_v = e.get("url") or e.get("webpage_url") or ""
            if not ts and url_v.startswith("http"):
                try:    # flache Liste ohne Datum: Datum einzeln abfragen (nur Metadaten)
                    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--skip-download", "--print",
                                        "%(timestamp)s", url_v], capture_output=True, text=True, timeout=90)
                    z = (r.stdout or "").strip().splitlines()
                    ts = float(z[-1]) if z and z[-1].replace(".", "").isdigit() else None
                except Exception:
                    ts = None
            if not ts or time.time() - float(ts) > max_alter_tage * 86400:
                continue        # nur neue Streams, keine alten VODs (ohne Datum lieber nicht)
        if url:
            urls.append(url)
    return urls


def top_clips(kanal, wie_viele=40, zeitraum=None):
    """Meistgesehene Twitch-Clips des Kanals (von Zuschauern gemacht), höchste Aufrufe zuerst."""
    if kanal.startswith("@") or kanal.startswith("http"):
        return []
    seite = f"https://www.twitch.tv/{kanal}/clips?filter=clips&range={zeitraum or TOPCLIPS_ZEITRAUM}"
    befehl = [sys.executable, "-m", "yt_dlp", "--flat-playlist", "-J",
              "--playlist-end", str(wie_viele), seite]
    ergebnis = subprocess.run(befehl, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=180)
    if ergebnis.returncode != 0:
        raise RuntimeError(ergebnis.stderr.strip()[-300:])
    liste = []
    for e in json.loads(ergebnis.stdout).get("entries") or []:
        url = e.get("url") or e.get("webpage_url")
        dauer = e.get("duration") or 0
        if not url or (dauer and dauer > TOPCLIPS_MAX_SEK):
            continue
        liste.append({"url": url, "titel": e.get("title") or "", "views": e.get("view_count") or 0})
    liste.sort(key=lambda x: x["views"], reverse=True)
    return liste


def untertitel_anteil(video, proben=16):
    """19.12.: Anteil der Bilder mit eingebrannten fremden Untertiteln (weiße Schrift mit
    schwarzem Rand unten in der Mitte, z. B. Live-Captions von Jynxzi/Speed). Getestet an
    19 alten Clips: mit Untertiteln 0,25-1,0, ohne 0-0,12."""
    import cv2, numpy as np
    cap = cv2.VideoCapture(str(video))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    treffer = gelesen = 0
    for i in range(proben):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * (i + 0.5) / proben))
        ok, b = cap.read()
        if not ok:
            continue
        gelesen += 1
        H, W = b.shape[:2]
        r = b[int(H * 0.85):H, int(W * 0.25):int(W * 0.75)]
        f = 480 / max(1, r.shape[1])
        r = cv2.resize(r, None, fx=f, fy=f)
        h, w = r.shape[:2]
        hsv = cv2.cvtColor(r, cv2.COLOR_BGR2HSV)
        weiss = ((hsv[..., 2] > 205) & (hsv[..., 1] < 60)).astype(np.uint8)
        rand = cv2.dilate((hsv[..., 2] < 60).astype(np.uint8), np.ones((3, 3), np.uint8))
        text = cv2.morphologyEx(weiss & rand, cv2.MORPH_CLOSE,
                                cv2.getStructuringElement(cv2.MORPH_RECT, (int(w * 0.03) + 1, 3)))
        k, _, st, _ = cv2.connectedComponentsWithStats(text)
        for j in range(1, k):
            x, y, bw, bh, fl = st[j]
            if w * 0.08 < bw < w * 0.95 and bh >= 6 and bw / bh > 3 and fl > bw * bh * 0.08:
                treffer += 1
                break
    cap.release()
    return treffer / max(1, gelesen)


def abgelehnte_laden():
    try:
        daten = json.loads(ABGELEHNT.read_text(encoding="utf-8")) if ABGELEHNT.exists() else {}
    except Exception:
        daten = {}
    grenze = time.strftime("%Y-%m-%d", time.localtime(time.time() - ABGELEHNT_TAGE * 86400))
    return {u: e for u, e in daten.items() if isinstance(e, dict) and e.get("datum", "") >= grenze}


def abgelehnt_merken(eintrag, grund):
    """23.12.: abgelehnten Top-Clip merken, damit spätere Läufe ihn nicht neu laden."""
    try:
        daten = abgelehnte_laden()
        daten[eintrag["url"]] = {"grund": grund, "datum": time.strftime("%Y-%m-%d"),
                                 "titel": eintrag.get("titel", "")[:60]}
        ABGELEHNT.write_text(json.dumps(daten, indent=1, ensure_ascii=False), encoding="utf-8")
    except Exception as fehler:
        log(f"  Abgelehnten Clip nicht gemerkt ({fehler})")


# 24.12. (Levin: „wir müssen mehr so wirklich krasse Sachen einfangen und nicht immer so random Sachen“)
KRASS_WOERTER = ("no way", "oh my god", "omg", "what the", "wtf", "bro what", "let's go", "lets go", "yo ",
                 "crazy", "insane", "are you serious", "i can't believe", "oh no", "nah", "wait wait",
                 "what?", "what!", "holy", "stop", "run", "help", "dead", "i'm done", "ain't no way",
                 # 27.12. (Levin: „wenn die was Dummes machen, das geht eigentlich immer gut“)
                 "why did i", "what did i just", "i'm so dumb", "i'm stupid", "my bad", "accidentally",
                 "oops", "i forgot", "bruh", "i messed up", "i'm trash", "how did i", "that was dumb",
                 "i broke", "i fell", "i'm an idiot", "i threw", "i blundered")
KRASS_TITEL = ("insane", "crazy", "wtf", "no way", "omg", "!!", "?!", "😂", "😭", "💀", "🤯", "w ", " l ",
               "first", "never", "almost", "lost", "won", "broke", "fight", "scam", "caught",
               "fail", "dumb", "stupid", "bruh", "blunder", "accident", "oops", "forgot", "fell", "throw",
               "throws", "threw", "idiot", "worst", "mistake", "bad",
               # 31.12. (Top-30-Tage-Clips aller drei Streamer: es läuft, wenn etwas schiefgeht,
               # jemand erschrickt, ausrastet oder erwischt wird)
               "scared", "died", "dies", "crash", "traumatized", "pardon", "???", "ends", "ended",
               "rage", "mimic", "cries", "cried", "panic", "exposed", "roast", "shocked",
               # 31.12. (meistgesehene Kai-Shorts aller Zeiten, 44-302 Mio.: Streiche, Rache, Challenges,
               # Geschenke von Promis, Überraschungen, ungewöhnliche Situationen)
               "prank", "troll", "payback", "revenge", "challenge", "tries", "gift", "sent him",
               "surprise", "woke up", "baby", "leak", "banned", "catches", "lacking", "regret", "forced",
               "cought", "got caught", "vape", "fell", "slipped", "broke", "almost")
# 31.12.: zweiter bekannter Name oder großes Ereignis -> Plus-Punkte (Top-Clips 30 Tage: 8 von 14 bei Kai
# mit Promi/Marvel, Jynxzi mit Hikaru, Speed mit Fans/Fremden und GTA-6-Ende)
PROMI_WOERTER = ("robert downey", "rdj", "downey", "anthony mackie", "mackie", "kevin feige", "marvel", "avengers",
                 "wolverine", "spider-man", "spiderman", "hikaru", "gotham", "magnus", "ronaldo", "messi",
                 "cole palmer", "snoop", "drake", "kevin hart", "john cena", "mrbeast", "druski", "lebron",
                 "agent", "fanum", "rakai", "duke dennis", "jamal", "kevin", "gta 6", "gta vi", "ending",
                 "santa", "christmas", "fan ", "stranger", "police", "cop")


MUSTER_FAKTOR = 2   # 31.12.: so viel mehr zählen Twitch-Aufrufe, wenn der Titel nach einem Top-Muster klingt


def muster(eintrag):
    """31.12.: Klingt der Twitch-Titel nach einem Moment, wie ihn die meistgesehenen Clips haben?"""
    t = " " + (eintrag.get("titel") or "").lower() + " "
    signale = [k for k in KRASS_TITEL if len(k.strip()) >= 4] + list(PROMI_WOERTER)
    return any(k in t for k in signale)


def krass_punkte(eintrag, hoechste, werte_laut, woerter, nur_krass=False):
    """Bewertung 0-100: wie krass ist der Moment? Twitch-Aufrufe (Zuschauer fanden ihn clip-würdig),
    Lautstärke-Ausschlag (Schrei, Lachen, Schock), Reaktions-Wörter, Signale im Twitch-Titel.
    Nur zum Sortieren, kein Ausschluss: ruhige, aber überraschende Momente können stark sein
    (Ketchup-Clip 16.12., bester Short) - darum nie allein wegen „zu ruhig“ aussortieren."""
    try:
        if len(werte_laut or []) < 10:
            raise ValueError("kein Ton")   # 01.01.: ohne Tonspur gab es sonst 55 Krass-Punkte (Code-Prüfung)
        dbs = sorted(db for _, db in werte_laut if db > -90)
        spitze = max((sum(db for _, db in werte_laut[i:i + 5]) / 5 for i in range(max(1, len(werte_laut) - 4))),
                     default=-90)
        mitte = dbs[len(dbs) // 2] if dbs else -90
        ausschlag = max(0.0, min(1.0, (spitze - mitte - 6) / 14))     # 6 dB -> 0, 20 dB -> 1
    except Exception:
        ausschlag = 0.0
    text = " " + " ".join(w[2] for w in woerter if len(w) == 3).lower() + " "
    reakt = min(1.0, sum(text.count(k) for k in KRASS_WOERTER) / 4)
    titel = " " + (eintrag.get("titel") or "").lower() + " "
    tsig = min(1.0, sum(k in titel for k in KRASS_TITEL) / 2 + (0.5 if sum(z.isupper() for z in eintrag.get("titel") or "") >= 6 else 0))
    krass = 100 * (0.55 * ausschlag + 0.30 * reakt + 0.15 * tsig)
    # 31.12.: Promi, Stammgast, Fan/Fremder oder großes Ereignis im Titel oder Gesagten: +12 (höchstens 100)
    if any(k in titel or k in text for k in PROMI_WOERTER):
        krass = min(100.0, krass + 12)
    if nur_krass:
        return round(krass)
    sicht = 100 * eintrag["views"] / max(1, hoechste)
    return round(0.5 * sicht + 0.5 * krass)


def clips_aus_top_clips(wc, kanal, liste, anzahl):
    """Lädt Top-Clips als Master, tippt sie mit Whisper ab und legt sie wie Clipper-Clips an."""
    clips, hoechste = [], max(1, liste[0]["views"])
    wc.LAUF["nummer"] += 1
    wc.LOKAL.lauf = wc.LAUF["nummer"]    # sonst bricht webclipper Whisper sofort ab (Abbruch)
    for eintrag in liste:
        if len(clips) >= anzahl:
            break
        if heikel(eintrag.get("titel") or ""):
            # 28.12. (Levin ja): heikler Twitch-Titel -> gar nicht laden (vorher nur Transkript geprüft)
            log(f"  Top-Clip übersprungen (heikler Titel): {eintrag['titel'][:50]}")
            abgelehnt_merken(eintrag, "heikler Titel")
            continue
        nr = len(clips) + 1
        master = wc.master_pfad(nr)
        if master.exists():
            master.unlink()
        try:
            r = subprocess.run([sys.executable, "-m", "yt_dlp", "-q", "--no-warnings",
                                "-f", "best[aspect_ratio>1][height<=1080]/best[height<=1080]/best",
                                "--merge-output-format", "mp4",
                                "-o", str(master), eintrag["url"]], timeout=300)
        except subprocess.TimeoutExpired:   # 01.01.: hing sonst den ganzen Kanal auf
            log(f"  Top-Clip-Download hängt: {eintrag['url']}")
            continue
        if r.returncode != 0 or not master.exists() or master.stat().st_size < 100000:
            log(f"  Top-Clip nicht ladbar: {eintrag['url']}")
            continue
        try:
            qb, qh = wc.masse_von(master)
        except Exception:
            qb, qh = 16, 9
        if qh > qb:
            # 01.12.: Hochkant-Clips von Twitch haben oft eingebrannte Untertitel und eigenes
            # Layout - Facecam oben/Spiel unten geht damit nicht
            log(f"  Top-Clip übersprungen (schon hochkant): {eintrag['titel'][:50]}")
            abgelehnt_merken(eintrag, "hochkant")
            master.unlink(missing_ok=True)
            continue
        try:
            gesamt = float(wc.dauer_von(master))
        except Exception:
            gesamt = 30.0
        if gesamt < 12.0:
            # 17.12.: Twitch-Clips unter 12 s ergaben 1-6-s-Clips (Levin 01.12.: mindestens ~12 s)
            log(f"  Top-Clip übersprungen (nur {gesamt:.0f} s): {eintrag['titel'][:50]}")
            abgelehnt_merken(eintrag, f"nur {gesamt:.0f} s")
            master.unlink(missing_ok=True)
            continue
        try:
            ut = untertitel_anteil(master)
        except Exception as fehler:
            ut = 0.0
            log(f"  Untertitel-Prüfung übersprungen ({fehler})")
        for anteil in (UNTEN_WEG, UNTEN_WEG2):
            if ut < 0.25:
                break
            # 21.12.: Kais AMP-Streams haben Live-Untertitel ganz unten (ca. 88-98 % der Höhe).
            # 127 Top-Clips flogen deshalb raus. Erst versuchen, den unteren Rand wegzuschneiden.
            # 22.12.: zweiter Versuch mit UNTEN_WEG2, aber nur wenn danach noch ein Gesicht da ist.
            try:
                ohne = master.with_name(master.stem + "_ohne_ut.mp4")
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(master),
                                "-vf", f"crop=iw:trunc(ih*{anteil}/2)*2:0:0", "-c:v", "libx264",
                                "-preset", "veryfast", "-crf", "17", "-c:a", "copy", str(ohne)], check=True)
                ut2 = untertitel_anteil(ohne)
                gesicht_ok = True
                if ut2 < 0.25 and anteil != UNTEN_WEG:
                    b2 = analysiere_bild(wc, ohne, proben=8)
                    gesicht_ok = bool(b2.get("facecam")) or b2.get("gesicht_x") is not None
                    if not gesicht_ok:
                        log(f"  Untertitel-Zuschnitt {anteil}: danach kein Gesicht mehr: {eintrag['titel'][:50]}")
                if ut2 < 0.25 and gesicht_ok:
                    log(f"  Untertitel unten weggeschnitten ({anteil}, {ut:.0%} -> {ut2:.0%}): {eintrag['titel'][:50]}")
                    shutil.move(str(ohne), str(master))
                    ut = ut2
                else:
                    ohne.unlink(missing_ok=True)
            except Exception as fehler:
                log(f"  Untertitel-Zuschnitt übersprungen ({fehler})")
        if ut >= 0.25:
            # 19.12.: 69 von 95 Clips flogen erst beim Einplanen raus, meist wegen fremder Untertitel
            log(f"  Top-Clip übersprungen (eingebrannte Untertitel, {ut:.0%} der Bilder): {eintrag['titel'][:50]}")
            abgelehnt_merken(eintrag, f"Untertitel {ut:.0%}")
            master.unlink(missing_ok=True)
            continue
        woerter = []
        try:
            wav = wc.ARBEITSORDNER / f"top_{nr:02d}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(master), "-vn",
                            "-ac", "1", "-ar", "16000", str(wav)], check=True)
            woerter = [[round(a, 2), round(b, 2), w.strip()] for a, b, w in wc.whisper_woerter(wav)]
            wav.unlink(missing_ok=True)
        except Exception as fehler:
            log(f"  Whisper übersprungen ({fehler})")
        # Höhepunkt = lautester Moment; der Clip beginnt ein paar Sekunden davor,
        # damit man versteht, was passiert
        try:
            werte_laut = lautstaerke(master)
            laut = max(werte_laut, key=lambda x: x[1])[0]
        except Exception:
            werte_laut, laut = [], 0.0
        # 10.12.: Shorts-Leitfäden: Zuschauer wischen in den ersten ~2 s weg -> näher an den Höhepunkt starten
        hoch = max(0.0, min(laut - 5.0, gesamt - 15.0))
        ziel = wc.AUSGABEORDNER / f"clip_{nr:02d}.mp4"
        shutil.copy(master, ziel)
        clips.append({"nummer": nr, "datei": ziel.name, "start": 0, "start_text": "0:00",
                      "dauer": round(gesamt, 1),
                      "punkte": krass_punkte(eintrag, hoechste, werte_laut, woerter),
                      "krass": krass_punkte(eintrag, hoechste, werte_laut, woerter, nur_krass=True),
                      "views_twitch": eintrag["views"], "twitch_titel": eintrag["titel"],
                      "quelle": eintrag["url"],
                      "text": " ".join(w[2] for w in woerter)[:500],
                      "hoehepunkt": round(hoch, 2), "woerter": woerter})
        log(f"  Top-Clip {nr}: {eintrag['views']} Aufrufe, krass {clips[-1].get('krass')} – {eintrag['titel'][:60]}")
    setze_hooks(clips)
    return clips


UNTEN_WEG = 0.84      # 21.12.: Anteil der Bildhöhe, der bleibt, wenn unten Live-Untertitel sind
UNTEN_WEG2 = 0.74     # 22.12.: neu (vorher nur ein Versuch mit 0,84), zweiter Versuch, wenn die Untertitel
                      # höher sitzen - seit 21.12. flogen trotz 0,84 noch 24 Top-Clips raus, Levin ja
SATZ_EGAL_AB = 5000        # 01.01.: ab so vielen Twitch-Aufrufen nie wegen „endet mitten im Satz“ aussortieren
GESICHT_EGAL_AB = 20000    # 01.01.: ab so vielen Aufrufen nicht wegen „Gesicht unter 60 %“ aussortieren (Prüfer sehen es)
KAMERA_GESICHT_MIN = 0.6   # 22.12.: neu (vorher 0,3 = gleiche Grenze wie Gesicht gefunden), Levin ja
KAMERA_HELL_MAX = 0.25     # 22.12.: neu (vorher keine Prüfung), Anteil fast weißer Pixel im Bild, Levin ja
# 26.12.: neu (vorher: Gaming, Gesicht unten, keine Facecam -> immer aussortiert, 30 Clips am 24.+25.12.).
# Jetzt wird der Bereich ums Gesicht als Facecam oben genommen, wenn das Gesicht groß und scharf genug ist. Levin ja
ERSATZ_FACECAM_MIN_PX = 60     # Gesichtshöhe im Original mind. so viele Pixel
ERSATZ_FACECAM_SCHARF = 30.0   # Schärfe (Laplace-Varianz im Gesichtsbereich) mind. so hoch
HOOK_TWITCH = False   # 11.12.: eigener Text statt Twitch-Titel (YouTube-Update 1.10.2026)
HOOK_SEKUNDEN = 2.5   # 01.12. Levin „ja“ zum Hook-Text: kurze Zeile groß im Bild, nur am Anfang


def hook_text(titel):
    """Twitch-Clip-Titel (vom Zuschauer, der den Moment geclippt hat) als Hook-Zeile.
    Nichts dazuerfinden: nur gekürzt und von Emojis befreit; unpassend -> kein Hook."""
    import re, unicodedata
    t = "".join(z for z in unicodedata.normalize("NFKC", titel or "")
                if ord(z) < 0x2000 and unicodedata.category(z)[0] != "C")
    t = re.sub(r"https?://\S+|[@#]\w+", "", t)
    t = re.sub(r"\s+", " ", t).strip(" -|:")
    buchst = [z for z in t if z.isalpha()]
    if len(t) < 4 or len(t) > 60 or len(buchst) < 3 or len(t.split()) < 3:   # „funny“, „bruh“: kein Hook
        return ""
    if sum(z.isascii() for z in buchst) / len(buchst) < 0.9:      # nur Englisch
        return ""
    if heikel(t):
        return ""
    # typische Stream-Titel („LIVE | !discord …“) sind keine Hooks
    if re.search(r"\|| !\w|^!\w|\blive\b|\bday \d+\b|\bstream\b", t.lower()):
        return ""
    return t


def setze_hooks(clips):
    # Clips ohne eigenen Titel tragen den Stream-Titel - der ist kein Hook
    zaehler = {}
    for c in clips:
        k = (c.get("twitch_titel") or "").strip().lower()
        zaehler[k] = zaehler.get(k, 0) + 1
    for c in clips:
        k = (c.get("twitch_titel") or "").strip().lower()
        h = hook_text(c.get("twitch_titel")) if zaehler.get(k, 0) < 3 else ""
        if h:
            c["hook"] = h


def hook_filter(text):
    """Zwei Zeilen höchstens, weiß mit schwarzem Rand, oben im Bild (Levin 01.12.: A, weiter oben)."""
    import webclipper as wc
    schrift = wc.finde_schrift()
    if not schrift or not text:
        return ""
    woerter, zeilen, z = text.upper().split(), [], ""
    for w in woerter:
        if z and len(z) + 1 + len(w) > 22:
            zeilen.append(z)
            z = w
        else:
            z = (z + " " + w).strip()
    zeilen.append(z)
    if len(zeilen) > 2:
        return ""
    groesse = 70 if max(len(x) for x in zeilen) <= 16 else 58
    oben = 250    # Levin 01.12.: „weiter oben“ - oben im Bild, unter der TikTok-Leiste
    teile = []
    for i, zeile in enumerate(zeilen):
        y = oben + i * (groesse + 14)
        teile.append(f"drawtext=fontfile='{schrift}':text='{wc.fuer_drawtext(zeile)}':"
                     f"fontsize={groesse}:fontcolor=white:borderw=7:bordercolor=black:"
                     f"x=(w-text_w)/2:y={y}:enable='lt(t,{HOOK_SEKUNDEN})'")
    return ",".join(teile) + ","


YUNET = HIER / "modelle" / "face_detection_yunet_2023mar.onnx"
_YUNET = {}


def hautanteil(cv2, bild, box):
    """25.11.: Auf dem Schachbrett hielt die Erkennung Figuren für Gesichter (Riesen-Bauer
    oben statt Facecam). Ein echtes Gesicht hat Hautfarbe, eine weiße Figur nicht."""
    x, y, w, h = box
    teil = bild[max(0, y):y + h, max(0, x):x + w]
    if teil.size == 0:
        return 0.0
    ycc = cv2.cvtColor(teil, cv2.COLOR_BGR2YCrCb)
    maske = cv2.inRange(ycc, (0, 133, 77), (255, 173, 127))
    return float((maske > 0).mean())


def finde_gesichter(cv2, modell, bild):
    """Gesichter als (x, y, w, h) in Pixeln. YuNet (genauer, auch mit Headset/seitlich),
    sonst die alte Haar-Erkennung."""
    if YUNET.exists():
        try:
            if "d" not in _YUNET:
                _YUNET["d"] = cv2.FaceDetectorYN.create(str(YUNET), "", (320, 320), 0.6, 0.3, 50)
            d = _YUNET["d"]
            h, w = bild.shape[:2]
            d.setInputSize((w, h))
            _, treffer = d.detect(bild)
            if treffer is None:
                return []
            boxen = [(int(t[0]), int(t[1]), int(t[2]), int(t[3])) for t in treffer
                     if t[2] >= 20 and float(t[-1]) >= 0.8]
            return [b for b in boxen if hautanteil(cv2, bild, b) >= 0.25]
        except Exception as fehler:
            log(f"  YuNet nicht nutzbar ({fehler}) - nehme Haar")
    if modell is None:
        return []
    grau = cv2.cvtColor(bild, cv2.COLOR_BGR2GRAY)
    return [b for b in modell.detectMultiScale(grau, 1.1, 5, minSize=(28, 28))
            if hautanteil(cv2, bild, tuple(int(v) for v in b)) >= 0.25]


def bewegt_sich(graue, box):
    """Mittlere Veränderung (0-255) im Gesichtsbereich zwischen aufeinanderfolgenden Proben."""
    if len(graue) < 3:
        return 99.0
    mx, my, mw, mh = box
    werte = []
    for a, b in zip(graue, graue[1:]):
        h, w = a.shape[:2]
        x0, x1 = int(max(0, (mx - mw) * w)), int(min(w, (mx + mw) * w))
        y0, y1 = int(max(0, (my - mh) * h)), int(min(h, (my + mh) * h))
        if x1 - x0 < 4 or y1 - y0 < 4 or b.shape != a.shape:
            continue
        werte.append(float(abs(a[y0:y1, x0:x1].astype("int16") - b[y0:y1, x0:x1].astype("int16")).mean()))
    return sorted(werte)[len(werte) // 2] if werte else 99.0


def analysiere_bild(wc, video, proben=14, irl=False):
    """Sucht Gesichter: feste Facecam-Position und/oder wo das Hauptgesicht ist."""
    cv2, modell = wc.hole_opencv()
    if cv2 is None or (modell is None and not YUNET.exists()):
        log("  Gesichtserkennung fehlt (OpenCV/Modell)")
        return {"facecam": None, "gesicht_x": None}
    cap = cv2.VideoCapture(str(video))
    gesamt = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    gross, zellen, graue = [], {}, []
    gelesen = 0
    for i in range(proben):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(gesamt * (i + 0.5) / proben))
        ok, bild = cap.read()
        if not ok:
            continue
        gelesen += 1
        hb, bb = bild.shape[:2]
        f = min(1.0, 1920 / bb)
        klein = cv2.resize(bild, (int(bb * f), int(hb * f)))
        K = klein.shape
        graue.append(cv2.cvtColor(cv2.resize(klein, (480, int(480 * K[0] / K[1]))), cv2.COLOR_BGR2GRAY))
        treffer = finde_gesichter(cv2, modell, klein)
        boxen = [((x + w / 2) / K[1], (y + h / 2) / K[0], w / K[1], h / K[0])
                 for x, y, w, h in treffer]
        if boxen:
            gross.append(max(boxen, key=lambda t: t[2]))
        gesehen = set()
        # 18.12.: Jynxzis Facecam ist groß (Gesicht ca. 0,12-0,2 der Bildbreite) und wurde
        # mit der festen 0,11-Grenze nicht erkannt -> Spiel oben, Gesicht unten. Bei Gaming-
        # Kanälen dürfen Facecam-Gesichter deshalb größer sein; bei IRL bleibt es bei 0,11.
        max_breite = 0.11 if irl else 0.30
        for bx in boxen:
            if bx[2] >= max_breite:
                continue
            # große Facecam-Gesichter wackeln stärker -> gröberes Raster (18.12.)
            raster = 0.08 if bx[2] < 0.11 else 0.2
            zelle = (raster, round(bx[0] / raster), round(bx[1] / raster))
            if zelle in gesehen:
                continue
            gesehen.add(zelle)
            zellen.setdefault(zelle, []).append(bx)
    cap.release()
    import statistics as st
    ergebnis = {"facecam": None, "gesicht_x": None}
    if not gelesen:
        return ergebnis
    # Facecam = kleines Gesicht, das in den meisten Bildern an derselben Stelle ist
    # 14.12.: IRL-Szenen (z. B. Kai mit dem Marvel-Cast) haben viele Leute, die still an
    # derselben Stelle sitzen - das sind keine Facecams. Eine echte Facecam-Einblendung
    # gibt es höchstens zweimal, und sie liegt am Rand, nicht mitten im Bild.
    feste = [z for z in zellen.values() if len(z) >= gelesen * 0.5]
    if len(feste) >= 3:
        log(f"  {len(feste)} feste Gesichter -> Kamera-Szene, keine Facecam")
        zellen = {}
    if zellen:
        # 28.11.: Comic-/gezeichnete Köpfe (Kanal-Banner, chess.com-Coach) stehen still.
        # Ein echtes Gesicht bewegt sich zwischen den Proben - sonst ist es keine Facecam.
        for beste in sorted(zellen.values(), key=len, reverse=True):
            if len(beste) < gelesen * 0.5:
                break
            box = tuple(st.median(b[k] for b in beste) for k in range(4))
            if 0.3 < box[0] < 0.7 and 0.3 < box[1] < 0.7:
                log(f"  Gesicht bei {box[0]:.2f}/{box[1]:.2f} liegt mitten im Bild -> keine Facecam")
                continue
            bewegung = bewegt_sich(graue, box)
            if bewegung >= 5.0:
                if ergebnis["facecam"] is None:
                    ergebnis["facecam"] = box
                    continue
                # 01.12. Levin: „wenn da zwei sind, dann auch zwei“ - zweite Facecam (Duo-Stream)
                a = ergebnis["facecam"]
                if abs(box[0] - a[0]) > 0.15 or abs(box[1] - a[1]) > 0.15:
                    ergebnis["facecam2"] = box
                    break
                continue
            log(f"  Gesicht bei {box[0]:.2f}/{box[1]:.2f} bewegt sich nicht ({bewegung:.1f}) -> kein echtes Gesicht")
    if len(gross) >= gelesen * 0.3:
        ergebnis["gesicht_x"] = st.median(g[0] for g in gross)
        ergebnis["gesicht_y"] = st.median(g[1] for g in gross)
        # 26.12.: Größe des Hauptgesichts, für die Ersatz-Facecam
        ergebnis["gesicht_b"] = st.median(g[2] for g in gross)
        ergebnis["gesicht_h"] = st.median(g[3] for g in gross)
    # 22.12.: für die Kamera-Stream-Prüfung (Gesicht oft genug da? Bild überbelichtet?)
    ergebnis["gesicht_anteil"] = len(gross) / gelesen
    import numpy as np
    ergebnis["hell_anteil"] = st.median(float(np.mean(g >= 245)) for g in graue) if graue else 0.0
    return ergebnis


def sprecher_spur(wc, video, schritt=0.25):
    """16.12. Levin: „immer die Person zeigen, die spricht“.
    Tastet das Video alle 0,25 s ab, sucht große Gesichter und misst, wie stark sich der
    Mund-Bereich (untere Gesichtshälfte) bewegt, während Ton zu hören ist. Ergebnis: Liste
    (startsekunde, x-Mitte 0..1) - wer gerade spricht. None, wenn es nur eine Person gibt."""
    import numpy as np
    cv2 = wc.cv2 if hasattr(wc, "cv2") else __import__("cv2")
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    if n <= 0:
        return None
    dauer_s = n / fps
    # Lautstärke je Abschnitt (Sprechen nur zählen, wenn Ton da ist)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-ac", "1", "-ar", "8000",
                        "-f", "s16le", "-"], capture_output=True)
    ton = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32)
    proben = []          # (t, [(x_mitte, mundbewegung, breite)])
    vorher = None
    jedes = max(1, int(round(fps * schritt)))
    for idx in range(n):
        if idx % jedes:
            if not cap.grab():
                break
            continue
        ok, bild = cap.read()
        if not ok:
            break
        t = idx / fps
        h, w = bild.shape[:2]
        f = 640 / w
        klein = cv2.resize(bild, (640, int(h * f)))
        grau = cv2.cvtColor(klein, cv2.COLOR_BGR2GRAY)
        boxen = [b for b in finde_gesichter(cv2, None, klein) if b[2] >= 640 * 0.035]
        eintraege = []
        for (x, y, bw_, bh_) in boxen:
            y0, y1 = int(y + bh_ * 0.55), int(min(grau.shape[0], y + bh_ * 1.05))
            x0, x1 = int(max(0, x + bw_ * 0.2)), int(min(640, x + bw_ * 0.8))
            bewegung = 0.0
            if vorher is not None and y1 - y0 > 3 and x1 - x0 > 3:
                bewegung = float(np.abs(grau[y0:y1, x0:x1].astype(np.int16)
                                        - vorher[y0:y1, x0:x1].astype(np.int16)).mean())
            eintraege.append(((x + bw_ / 2) / 640, bewegung, bw_ / 640))
        a, b = int(t * 8000), int((t + schritt) * 8000)
        laut = float(np.sqrt(np.mean(ton[a:b] ** 2))) if b <= len(ton) and b > a else 0.0
        proben.append((t, eintraege, laut))
        vorher = grau
    cap.release()
    if not proben:
        return None
    # Personen = Gruppen von Gesichtern an ähnlicher x-Stelle, die oft vorkommen
    alle = sorted(e[0] for _, es, _ in proben for e in es)
    gruppen = []
    for x in alle:
        if gruppen and x - gruppen[-1][-1] < 0.08:
            gruppen[-1].append(x)
        else:
            gruppen.append([x])
    personen = [sum(g) / len(g) for g in gruppen if len(g) >= len(proben) * 0.2]
    if len(personen) < 2:
        return None
    ruhe = sorted(l for _, _, l in proben)[len(proben) // 3]   # Grundrauschen
    # je Sekunde: Mundbewegung je Person aufsummieren (nur wenn lauter als Grundrauschen)
    sek = int(dauer_s) + 1
    punkte = [[0.0] * len(personen) for _ in range(sek)]
    for t, es, laut in proben:
        if laut <= ruhe * 1.3:
            continue
        for x, bew, _ in es:
            i = min(range(len(personen)), key=lambda k: abs(personen[k] - x))
            if abs(personen[i] - x) < 0.1:
                punkte[int(t)][i] += bew
    # glätten: Sprecher wechselt erst, wenn der andere 2 s lang klar vorne liegt
    spur, aktuell, seit = [], None, -99
    for s_ in range(sek):
        fenster = [sum(punkte[j][k] for j in range(s_, min(sek, s_ + 2))) for k in range(len(personen))]
        best = max(range(len(personen)), key=lambda k: fenster[k])
        if aktuell is None:
            if fenster[best] > 0:
                aktuell, seit = best, s_
                spur.append((0.0, personen[best]))
            continue
        if best != aktuell and fenster[best] > fenster[aktuell] * 1.5 and s_ - seit >= 2:
            aktuell, seit = best, s_
            spur.append((float(s_), personen[best]))
    if len(spur) < 2:
        return None
    return spur


def ausschnitt(box, qb, qh, h_ziel, b_ziel=1080):
    """Bereich um ein Gesicht im Seitenverhältnis b_ziel x h_ziel, Gesicht möglichst mittig."""
    mx, my, mw, mh = box
    min_h = min(qh, h_ziel / 3.0)                 # höchstens 3-fach hochskalieren
    h_px = min(qh, max(mh * qh * FACECAM_ZOOM, min_h))
    b_px = min(qb, h_px * b_ziel / h_ziel)
    h_px = b_px * h_ziel / b_ziel
    b, h = b_px / qb, h_px / qh
    platz = min(mx, 1 - mx) * 2
    platz_h = min(my, 1 - my) * 2
    faktor = min(1.0, platz / b if b else 1.0, platz_h / h if h else 1.0)
    if faktor >= 0.6 and h * faktor * qh >= min_h:
        b, h = b * faktor, h * faktor
    x = min(max(0.0, mx - b / 2), 1 - b)
    y = min(max(0.0, my - h / 2), 1 - h)
    return {"x": x, "y": y, "b": b, "h": h}


def gesicht_schaerfe(wc, video, box, proben=6):
    """26.12.: Schärfe im Gesichtsbereich (Median der Laplace-Varianz über einige Bilder)."""
    cv2, _ = wc.hole_opencv()
    if cv2 is None:
        return 0.0
    import statistics as st
    mx, my, mw, mh = box
    cap = cv2.VideoCapture(str(video))
    gesamt = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    werte = []
    for i in range(proben):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(gesamt * (i + 0.5) / proben))
        ok, bild = cap.read()
        if not ok:
            continue
        hb, bb = bild.shape[:2]
        x0, x1 = int(max(0, (mx - mw / 2) * bb)), int(min(bb, (mx + mw / 2) * bb))
        y0, y1 = int(max(0, (my - mh / 2) * hb)), int(min(hb, (my + mh / 2) * hb))
        if x1 - x0 < 8 or y1 - y0 < 8:
            continue
        grau = cv2.cvtColor(bild[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
        grau = cv2.resize(grau, (160, 160))
        werte.append(float(cv2.Laplacian(grau, cv2.CV_64F).var()))
    cap.release()
    return st.median(werte) if werte else 0.0


def bearbeite_clips(wc, irl=False):
    """Facecam oben + Spiel unten, sonst Ausschnitt aufs Gesicht. Dazu Untertitel."""
    wc.UNTERTITEL_SPRACHE = "en"        # nur englischsprachige Streamer (Levin, 24.11.)
    for clip in list(wc.STATE.get("clips", [])):
        nr = clip["nummer"]
        master = wc.master_pfad(nr)
        if not master.exists():
            continue
        bild = analysiere_bild(wc, master, irl=irl)
        einst = {"untertitel": UNTERTITEL, "schaerfen": True, "saettigung": 1.2}   # 14.12.: Tutorials
        qb, qh = wc.masse_von(master)
        ersatz = False
        if (not bild["facecam"] and not irl and bild["gesicht_x"] is not None
                and (bild.get("gesicht_y") or 0) > 0.55 and bild.get("gesicht_h")):
            # 26.12. (Levin ja): Gaming, Gesicht unten, keine Facecam erkannt -> vorher immer
            # aussortiert. Jetzt Bereich ums Gesicht als Facecam oben, wenn groß und scharf genug.
            box = (bild["gesicht_x"], bild["gesicht_y"], bild["gesicht_b"], bild["gesicht_h"])
            px = box[3] * qh
            scharf = gesicht_schaerfe(wc, master, box)
            if px >= ERSATZ_FACECAM_MIN_PX and scharf >= ERSATZ_FACECAM_SCHARF:
                bild["facecam"] = box
                bild.pop("facecam2", None)
                ersatz = True
                log(f"  Clip {nr}: keine Facecam erkannt, Gesicht unten ({px:.0f} px, Schärfe {scharf:.0f}) "
                    f"-> Gesicht als Facecam oben, Spiel unten")
            else:
                log(f"  Clip {nr}: Gesicht unten, keine Facecam erkannt, Gesicht zu klein/unscharf "
                    f"({px:.0f} px, Schärfe {scharf:.0f}) -> wird aussortiert")
                clip["ohne_gesicht"] = True
                continue
        if bild["facecam"]:     # 01.12.: auch bei „irl“-Kanälen, wenn sie mit Facecam spielen
            mx, my, mw, mh = bild["facecam"]
            # Bereich um das Gesicht, im Seitenverhältnis des oberen Streifens
            h_oben = 1920 * FACECAM_ANTEIL
            # 28.11.: nicht mehr als 3-fach hochskalieren, sonst wird das Gesicht unscharf
            min_h = min(qh, h_oben / 3.0)
            h_px = min(qh, max(mh * qh * FACECAM_ZOOM, min_h))
            b_px = min(qb, h_px * 1080 / h_oben)
            h_px = b_px * h_oben / 1080
            b, h = b_px / qb, h_px / qh
            # 27.11.: Gesicht in die Mitte. Stößt der Ausschnitt an den Bildrand, wird er
            # kleiner (enger um das Gesicht), statt das Gesicht an den Rand zu schieben.
            platz = min(mx, 1 - mx) * 2            # so breit darf der Ausschnitt sein, damit mx Mitte bleibt
            platz_h = min(my, 1 - my) * 2
            faktor = min(1.0, platz / b if b else 1.0, platz_h / h if h else 1.0)
            if faktor >= 0.6 and h * faktor * qh >= min_h:   # nicht zu stark reinzoomen (sonst unscharf)
                b, h = b * faktor, h * faktor
            x = min(max(0.0, mx - b / 2), 1 - b)
            y = min(max(0.0, my - h / 2), 1 - h)
            breite_spiel = 1080 / (1920 - h_oben) * qh / qb   # Spiel: Mitte, volle Höhe
            breite_spiel = min(1.0, breite_spiel)
            einst["facecam"] = {
                "anteil": FACECAM_ANTEIL,
                "face": {"x": x, "y": y, "b": b, "h": h},
                "haupt": {"x": (1 - breite_spiel) / 2, "y": 0, "b": breite_spiel, "h": 1},
            }
            if bild.get("facecam2"):
                links, rechts = sorted([bild["facecam"], bild["facecam2"]], key=lambda b_: b_[0])
                # Levin 01.12.: „bitte nebeneinander“
                einst["facecam"]["face"] = ausschnitt(links, qb, qh, h_oben, 540)
                einst["facecam"]["face2"] = ausschnitt(rechts, qb, qh, h_oben, 540)
                log(f"  Clip {nr}: zwei Facecams -> beide oben nebeneinander, Spiel unten")
            elif not ersatz:
                log(f"  Clip {nr}: Facecam erkannt -> Facecam oben, Spiel unten")
        elif bild["gesicht_x"] is not None and not irl and (bild.get("gesicht_y") or 0) > 0.55:
            # 18.12. (Levin: „der neue Clip ist wieder nicht so gut“): Gaming-Kanal, keine
            # Facecam erkannt, Gesicht unten -> Ausschnitt hätte Spiel oben und Gesicht unten
            log(f"  Clip {nr}: Gesicht unten, keine Facecam erkannt -> wird aussortiert")
            clip["ohne_gesicht"] = True
            continue
        elif bild["gesicht_x"] is not None and (clip.get("views_twitch") or 0) < GESICHT_EGAL_AB and (bild.get("gesicht_anteil", 1.0) < KAMERA_GESICHT_MIN
                                                or bild.get("hell_anteil", 0.0) > KAMERA_HELL_MAX):
            # 22.12. (Levin ja zu Vorschlag 1): 13 von 13 Kai-IRL-Clips (21.+22.12.) haben die
            # Prüfer aussortiert - Kai kaum/nicht zu sehen, von hinten, überbelichtet. Vorher
            # reichte ein Gesicht in 30 % der Bilder, Helligkeit wurde nicht geprüft.
            log(f"  Clip {nr}: Kamera-Stream, Gesicht nur in {bild.get('gesicht_anteil', 0):.0%} der Bilder, "
                f"{bild.get('hell_anteil', 0):.0%} überbelichtet -> wird aussortiert")
            clip["ohne_gesicht"] = True
            continue
        elif bild["gesicht_x"] is not None:
            wert = bild["gesicht_x"]
            # fester Ausschnitt mittig aufs Gesicht
            H = 1920
            bw = qb * H / qh
            spiel = (bw - 1080) / 2
            if spiel > 1:
                cx = min(max(0.0, wert * bw - 540), bw - 1080)
                einst["versatz_x"] = max(-1.0, min(1.0, 1 - cx / spiel))
                try:
                    spur = sprecher_spur(wc, master)
                except Exception as fehler:
                    log(f"  Clip {nr}: Sprecher-Erkennung fehlgeschlagen ({fehler})")
                    spur = None
                if spur:
                    einst["sprecher_x"] = [(t0, min(max(0.0, x0 * bw - 540), bw - 1080)) for t0, x0 in spur]
                    log(f"  Clip {nr}: Sprecher-Wechsel bei " + ", ".join(f"{t0:.0f}s" for t0, _ in spur[1:]))
            log(f"  Clip {nr}: Kamera-Stream -> Ausschnitt aufs Gesicht")
        else:
            log(f"  Clip {nr}: kein Gesicht -> wird aussortiert")
            clip["ohne_gesicht"] = True     # Levin: Facecam oben, Spiel unten bei allen Clips
            continue
        try:
            wc.rendere_clip(nr, einst)
        except Exception as fehler:
            log(f"  Clip {nr}: Bearbeitung fehlgeschlagen ({fehler}) - Original bleibt")


# Test für mehr Watchtime (Levin, 22.11.2026): jeder Clip bekommt eine Variante
# aus Länge und Vorlauf (Sekunden vor dem Höhepunkt). Geschnitten wird aus dem
# fertigen 30-s-Clip, dessen Höhepunkt bei VORLAUF_SEKUNDEN liegt.
# 24.11.2026: TikTok-Zuschauerbindung (11 Clips): nach 1 s nur noch 60 %, nach 3 s 26 %.
# Deshalb kein langer Vorlauf mehr - der Höhepunkt kommt sofort.
# 26.12.: 30-s-Varianten durch 16-20 s ersetzt (vorher [(30, 0), (20, 0), (30, 0), (30, 0), (25, 1), (30, 0), (30, 0), (30, 1), (30, 0), (30, 0)]),
# weil YouTube-Shorts bis 21 s Ø 90 % angeschaut wurden, längere nur Ø 74 % (12 Shorts); 16 statt 15 s, damit
# nach dem Rausschneiden von Pausen nicht unter 12 s. Verlängerung bei laufender Pointe (LANG_PUNKTE) bleibt. Levin ja
VARIANTEN = [(20, 0), (18, 0), (20, 0), (16, 0), (20, 1), (18, 0), (20, 0), (18, 1), (20, 0), (16, 0)]
LANG_PUNKTE = 85    # ab so vielen Punkten darf ein Clip länger laufen, wenn es weitergeht
LANG_MAX = 30       # höchstens so lang (Sekunden)
LANG_PLUS = 8       # und höchstens so viel länger als die Variante


def stille_stellen(datei):
    """Pausen im Ton (Start, Ende) - dort kann man sauber schneiden."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(datei), "-af",
                        "silencedetect=noise=-32dB:d=0.25", "-f", "null", "-"],
                       capture_output=True, text=True)
    pausen, anfang = [], None
    for zeile in r.stderr.splitlines():
        if "silence_start:" in zeile:
            try:
                anfang = float(zeile.split("silence_start:")[1].split()[0])
            except ValueError:
                anfang = None
        elif "silence_end:" in zeile and anfang is not None:
            try:
                pausen.append((anfang, float(zeile.split("silence_end:")[1].split()[0])))
            except ValueError:
                pass
            anfang = None
    return pausen


def schnittpunkte(c, datei, laenge, vor, gesamt, lang_ok=False):
    """Start und Ende so legen, dass nie mitten im Wort oder Satz geschnitten wird.

    Start: Satzanfang (oder Sprechpause) kurz vor "Höhepunkt minus Vorlauf".
    Ende: Satzende (oder Pause) möglichst nah an der Wunschlänge.
    """
    woerter = [w for w in (c.get("woerter") or []) if len(w) == 3]
    pausen = stille_stellen(datei)
    hoch = float(c.get("hoehepunkt", VORLAUF_SEKUNDEN) or VORLAUF_SEKUNDEN)
    wunsch = max(0.0, hoch - vor)

    anfaenge, enden = [], []
    for i, (s, e, w) in enumerate(woerter):
        vorher = woerter[i - 1] if i else None
        if vorher is None or s - vorher[1] > 0.35 or vorher[2][-1:] in ".!?":
            anfaenge.append(s)
        danach = woerter[i + 1] if i + 1 < len(woerter) else None
        if danach is None or danach[0] - e > 0.35 or w[-1:] in ".!?":
            enden.append(e)
    anfaenge += [b for a, b in pausen]          # Ende einer Pause = hier geht es los
    enden += [a for a, b in pausen]             # Anfang einer Pause = hier ist Schluss

    # Start: spätester Satzanfang knapp vor dem Wunschpunkt
    # 25.11.: Fenster enger (vorher -0.8 s) - jede Zehntelsekunde Vorlauf kostet Zuschauer
    passend = [t for t in anfaenge if wunsch - 0.4 <= t <= wunsch + 0.4]
    if passend:
        start = max(passend)
    else:
        # nächster Wortanfang knapp nach dem Wunschpunkt (nie mitten im Wort, nie langer Vorlauf)
        danach = [s for s, e, w in woerter if wunsch <= s <= wunsch + 0.6]
        laufend = [s for s, e, w in woerter if s <= wunsch < e]
        start = danach[0] if danach else (laufend[0] if laufend else wunsch)
    start = max(0.0, start - 0.1)
    # 25.11.: Kein stiller Anfang. Kommt das erste Wort erst später, dorthin springen
    # (nach 1 s sind schon 40 % weg). Lauter Ton (Schrei, Knall) zählt auch als Anfang.
    erstes = [s for s, e, w in woerter if s >= start]
    still = [(a, b) for a, b in pausen if a <= start + 0.05 < b]
    if still:
        start = max(start, still[0][1] - 0.05)
    elif erstes and erstes[0] - start > 0.3 and erstes[0] <= wunsch + 1.5:
        start = erstes[0] - 0.08

    # Ende: Satzende nah an der Wunschlänge, nie über das Clipende hinaus
    ziel = min(start + laenge, gesamt)
    passend = [t for t in enden if ziel - 3.0 <= t <= ziel + 2.0 and t - start >= 6 and t <= gesamt]
    if passend:
        ende = min(passend, key=lambda t: abs(t - ziel)) + 0.25
    else:
        laufend = [e for s, e, w in woerter if s < ziel < e]
        ende = (laufend[0] + 0.25) if laufend else ziel
    ende = min(ende, gesamt)

    # Sehr guter Clip, bei dem es am Ende noch weitergeht (Levin, 24.11.: „außer es ist
    # ein guter Clip, wenn er länger geht“): bis zur nächsten echten Pause verlängern,
    # höchstens LANG_MAX Sekunden.
    if lang_ok:
        grenze = min(gesamt, start + LANG_MAX, ende + LANG_PLUS)
        lange_pausen = [a for a, b in pausen if b - a >= 0.7 and a > ende - 0.5]
        if lange_pausen and ende + 1.0 < lange_pausen[0] <= grenze:
            neu = lange_pausen[0] + 0.25
            if neu > ende + 3:
                laufend = [e for s, e, w in woerter if s < neu < e]
                ende = min(grenze, laufend[0] + 0.25) if laufend else neu
    return round(start, 2), round(ende, 2)


def lautstaerke(datei):
    """Lautstärke (RMS in dB) alle 0,1 s: [(zeit, db), ...]."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(datei), "-af",
                        "aresample=44100,asetnsamples=4410,astats=metadata=1:reset=1,"
                        "ametadata=print:key=lavfi.astats.Overall.RMS_level", "-f", "null", "-"],
                       capture_output=True, text=True)
    werte, t = [], None
    for zeile in r.stderr.splitlines():
        if "pts_time:" in zeile:
            try:
                t = float(zeile.split("pts_time:")[1].split()[0])
            except ValueError:
                t = None
        elif "RMS_level=" in zeile and t is not None:
            try:
                db = float(zeile.split("RMS_level=")[1])
            except ValueError:
                db = -90.0
            werte.append((t, max(db, -90.0)))
    return werte


def knall_start(c, datei, start, ende):
    """25.11. (Levin: „ganz dolle die Watchtime verbessern“): Die erste Sekunde entscheidet
    (nach 1 s sind 40 % weg). Ist die erste Sekunde leiser als der Rest des Clips und kommt
    kurz danach ein lauter Moment (Schrei, Lachen, Knall), startet der Clip dort."""
    werte = lautstaerke(datei)
    drin = [db for t, db in werte if start <= t < ende]
    if len(drin) < 30:
        return start
    mitte = sorted(drin)[len(drin) // 2]
    erste = [db for t, db in werte if start <= t < start + 1.0]
    if not erste or sum(erste) / len(erste) >= mitte:
        return start                      # Anfang ist schon laut genug
    laut = [t for t, db in werte if start + 0.3 < t <= start + 2.5 and db >= mitte + 4]
    if not laut or ende - laut[0] < 6:
        return start
    neu = laut[0] - 0.2
    woerter = [w for w in (c.get("woerter") or []) if len(w) == 3]
    for s_, e_, w in woerter:             # nie mitten im Wort anfangen
        if s_ <= neu < e_:
            neu = s_ - 0.05
            break
    return round(neu, 2) if neu - start >= 0.4 else start


HEIKEL = ("nigga", "nigger", "faggot", "retard", "pussy", "dick", "cock", "porn", "onlyfans",
          "only fans", "blowjob", "titties", "boobs", "horny", "kill yourself", "kys", "rape",
          "naked", "nudes", "cum ",
          # 28.12. (Levin ja): Prüfer sortierten „panties“ (Kai, 85 P.) u. ä. als anzüglich aus
          "panties", "sugar mama", "thong", "twerk", "strip club")


def heikel(text):
    """Grobe Prüfung auf Inhalte, für die TikTok Videos sperrt oder den Account bremst."""
    # 01.01.: nur ganze Wörter (vorher traf „rape“ auch „grape“, „cock“ auch „peacock“, „dick“ „Dickinson“)
    t = " " + text.lower().replace("-", "").replace(" '", "'") + " "
    return any(re.search(r"(?<![a-z])" + re.escape(w.strip()) + r"(?:s|es|z|ed|ing|o)?(?![a-z])", t) for w in HEIKEL)


def woerter_im_clip(c, teile):
    """Wortzeiten aus dem Twitch-Clip auf den fertigen Clip (ohne herausgeschnittene Pausen) umrechnen."""
    aus, versatz = [], 0.0
    for a, b in teile:
        for s_, e_, w in (x for x in (c.get("woerter") or []) if len(x) == 3):
            if e_ > a and s_ < b:   # 01.01.: Wörter über den Schnitt mitnehmen, keine negativen Zeiten
                aus.append([round(versatz + max(s_, a) - a, 2), round(versatz + min(e_, b) - a, 2), w])
        versatz += b - a
    return aus


def sauberes_ende(c, quelle, teile):
    woerter = [w for w in (c.get("woerter") or []) if len(w) == 3]
    a_letzt, b_letzt = teile[-1]
    drin = [w for w in woerter if teile[0][0] <= w[0] < b_letzt]
    if len(drin) < 3:
        return teile
    gesamt = sum(b - a for a, b in teile)
    werte = lautstaerke(quelle)
    alle = sorted(db for t_, db in werte if teile[0][0] <= t_ < b_letzt)
    if not alle:
        return teile
    laut = alle[int(len(alle) * 0.8)]
    def laut_zwischen(x, y):
        return any(x <= t_ < y and db >= laut for t_, db in werte)
    # einzelnes Nachwort nach >= 1,5 s Pause weglassen
    letztes, davor = drin[-1], drin[-2]
    if (letztes[0] - davor[1] >= 1.5 and not laut_zwischen(letztes[0], letztes[1] + 0.3)
            and davor[1] > a_letzt):
        neues = davor[1] + 0.35
        if gesamt - (b_letzt - neues) >= 12:
            log(f"  {c['datei']}: Nachwort „{letztes[2]}“ nach Pause weg")
            teile = teile[:-1] + [(a_letzt, neues)]
            b_letzt, drin = neues, drin[:-1]
    # stiller Auslauf: nach dem letzten Wort höchstens 0,35 s, außer es kommt noch Lachen/Schrei
    ende_wort = drin[-1][1]
    if ende_wort > a_letzt and b_letzt - ende_wort > 0.6 and not laut_zwischen(ende_wort + 0.2, b_letzt):
        neues = ende_wort + 0.35
        if sum(b - a for a, b in teile) - (b_letzt - neues) >= 12:
            teile = teile[:-1] + [(a_letzt, neues)]
    return teile


def satz_ende(c, quelle, teile, gesamt=None):
    """24.12. (Levin ja): Clip darf nicht mitten im Satz enden. 16 von ca. 51 Clips seit 21.12.
    endeten auf einem Wort ohne Satzende, die Prüfer sortierten sie aus bzw. gaben schlechte Noten.
    Kürzt auf das letzte echte Satzende davor, wenn der lauteste Moment (Reaktion/Pointe) davor
    liegt und mind. 12 s bleiben. Gibt die neuen Teile zurück oder None (= aussortieren)."""
    woerter = [w for w in (c.get("woerter") or []) if len(w) == 3 and str(w[2]).strip()]
    drin = [w for w in woerter if any(a <= w[0] < b for a, b in teile)]
    if len(drin) < 3:
        return teile                     # kein Transkript -> nicht prüfen
    b_letzt = teile[-1][1]

    def fertig(w):
        t = str(w[2]).strip().rstrip("\"')»”")
        return t[-1:] in ".!?" and not t.endswith("...")

    if fertig(drin[-1]) and drin[-1][1] <= b_letzt + 0.05:
        return teile
    werte = [(t_, db) for t_, db in lautstaerke(quelle) if teile[0][0] <= t_ < b_letzt]
    laut_t = max(werte, key=lambda x: x[1])[0] if werte else b_letzt
    for i in range(len(drin) - 2, -1, -1):
        w = drin[i]
        if not fertig(w):
            continue
        neues = min(w[1] + 0.35, max(w[1] + 0.1, drin[i + 1][0] - 0.05))
        if neues < laut_t + 1.0:
            break                        # Pointe/Reaktion käme erst danach -> nicht kürzen
        neu = [(a, min(b, neues)) for a, b in teile if a < neues]
        if sum(b - a for a, b in neu) < 12:
            break
        log(f"  {c['datei']}: endete mitten im Satz („{drin[-1][2]}“) -> endet "
            f"{b_letzt - neues:.1f} s früher nach „{w[2]}“")
        return neu
    # 28.12. (Levin ja): Kürzen geht nicht -> bis zum nächsten Satzende verlängern
    # (vorher: aussortieren, 30 Clips in 7 Tagen). Nur innerhalb des Grund-Clips, höchstens 32 s.
    return satz_verlaengern(c, teile, woerter, drin[-1], fertig, gesamt)


SATZ_MAX_SEK = 32.0      # 28.12.: Verlängerung bis zum Satzende höchstens bis 32 s Clip-Länge


def satz_verlaengern(c, teile, woerter, letztes, fertig, gesamt):
    """Verlängert das letzte Stück bis kurz nach dem nächsten Satzende. None, wenn das nicht geht."""
    davor = sum(b - a for a, b in teile[:-1])
    a_letzt, b_letzt = teile[-1]
    rest = [w for w in woerter if w[0] >= letztes[0]]
    for j, w in enumerate(rest):
        if not fertig(w):
            continue
        naechstes = rest[j + 1][0] if j + 1 < len(rest) else None
        neues = w[1] + 0.35 if naechstes is None else min(w[1] + 0.35, max(w[1] + 0.1, naechstes - 0.05))
        if gesamt:
            if w[1] > gesamt:
                return None              # Satzende liegt nicht mehr im Grund-Clip
            neues = min(neues, gesamt)
        if davor + neues - a_letzt > SATZ_MAX_SEK:
            return None
        if neues <= b_letzt:
            return teile
        log(f"  {c['datei']}: endete mitten im Satz („{letztes[2]}“) -> endet "
            f"{neues - b_letzt:.1f} s später nach „{w[2]}“")
        return teile[:-1] + [(a_letzt, neues)]
    return None


def teste_varianten(wc):
    for i, c in enumerate(wc.STATE["clips"]):
        laenge, vor = VARIANTEN[i % len(VARIANTEN)]
        quelle = wc.AUSGABEORDNER / c["datei"]
        if not quelle.is_file():
            continue
        try:
            gesamt = float(wc.dauer_von(quelle)) or CLIP_SEKUNDEN
        except Exception:
            gesamt = CLIP_SEKUNDEN
        top = bool(c.get("quelle"))
        start, ende = schnittpunkte(c, quelle, laenge, vor, gesamt,
                                    lang_ok=top or c.get("punkte", 0) >= LANG_PUNKTE)
        # 17.12. (Levin: „die Clips hören nicht gut auf, es ist meistens noch nicht zu Ende“):
        # Twitch-Top-Clips haben die Zuschauer selbst geschnitten - ihr Ende IST das natürliche
        # Ende. Passt der Rest bis dahin in 32 s, läuft der Clip bis zum Original-Ende.
        if top and gesamt - start <= 32.0:
            ende = gesamt
        try:
            neu = knall_start(c, quelle, start, ende)
            if neu > start:
                log(f"  {c['datei']}: leiser Anfang -> startet {neu - start:.1f} s später beim lauten Moment")
                start = neu
        except Exception as fehler:
            log(f"  Lautstärke-Prüfung übersprungen ({fehler})")
        # 11.12. (Shorts-Leitfäden: Ende soll direkt nach der Pointe kommen, damit der Clip
        # loopt statt auszulaufen): ruhigen Schluss abschneiden - Ende 1,2 s nach dem
        # letzten lauten Moment, aber nie kürzer als 12 s
        try:
            fenster = [(t_, db) for t_, db in lautstaerke(quelle) if start <= t_ < ende]
            if len(fenster) > 30:
                pegel = sorted(db for _, db in fenster)
                laut_ab = pegel[int(len(pegel) * 0.7)]
                letzte = max(t_ for t_, db in fenster if db >= laut_ab)
                neues_ende = letzte + (2.0 if top else 1.2)
                # 17.12.: nie abschneiden, solange danach noch geredet wird
                geredet = [w for w in (c.get("woerter") or []) if len(w) == 3 and neues_ende - 0.2 < w[0] < ende]
                if not geredet and ende - neues_ende >= 2.0 and neues_ende - start >= 12:
                    log(f"  {c['datei']}: ruhiger Schluss -> endet {ende - neues_ende:.1f} s früher")
                    ende = neues_ende
        except Exception as fehler:
            log(f"  Schluss-Prüfung übersprungen ({fehler})")
        # Sprechpausen über 0,5 s herausschneiden (Jump-Cuts) - Leerlauf kostet Zuschauer
        teile, pos = [], start
        for a, b in stille_stellen(quelle):
            a, b = a + 0.12, b - 0.12
            if b - a < 0.4 or b <= start or a >= ende:     # 25.11.: schon ab 0,4 s raus
                continue
            a, b = max(a, start), min(b, ende)
            if a - pos > 0.3:
                teile.append((pos, a))
            pos = b
        if ende - pos > 0.3:
            teile.append((pos, ende))
        if not teile:
            teile = [(start, ende)]
        # 21.12. (Levin: „es ist viel besser, mach das bei allen so“): Ende direkt nach dem
        # letzten Satz - kein stiller Auslauf, kein einzelnes Nachwort nach langer Pause
        # (z. B. „... Literally.“), solange es kein lauter Ausruf ist und 12 s bleiben.
        try:
            teile = sauberes_ende(c, quelle, teile)
        except Exception as fehler:
            log(f"  Ende-Feinschnitt übersprungen ({fehler})")
        dauer = sum(b - a for a, b in teile)
        if dauer < 12 and len(teile) > 1:
            # 28.11.: zu kurz geworden (z. B. 4,7 s) -> Pausen drinlassen
            teile, dauer = [(start, ende)], ende - start
        if dauer < 12 and gesamt - start >= 12:
            ende = min(gesamt, start + 14.0)   # Levin 01.12.: mindestens ~12 s
            teile, dauer = [(start, ende)], ende - start
        # 24.12. (Levin ja): nie mitten im Satz enden - kürzen oder aussortieren
        try:
            gekuerzt = satz_ende(c, quelle, teile, gesamt)
        except Exception as fehler:
            log(f"  Satzende-Prüfung übersprungen ({fehler})")
            gekuerzt = teile
        if gekuerzt is None and (c.get("views_twitch") or 0) >= SATZ_EGAL_AB:
            # 01.01.: Bei Top-Clips mit vielen Aufrufen hat ein Mensch das Ende gesetzt; Whisper setzt
            # bei Geschrei oft keine Satzzeichen. 14 Clips mit 10.000+ Aufrufen flogen so raus.
            log(f"  {c['datei']}: Satzende unklar, aber {c.get('views_twitch')} Aufrufe -> Original-Ende bleibt")
            gekuerzt = teile
        if gekuerzt is None:
            log(f"  {c['datei']}: endet mitten im Satz, kürzen geht nicht -> wird aussortiert")
            c["satz_offen"] = True
            continue
        if gekuerzt != teile:
            teile = gekuerzt
            ende = teile[-1][1]
            dauer = sum(b - a for a, b in teile)
        try:
            QB, QH = (int(x) for x in subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                 "-of", "csv=p=0", str(quelle)], capture_output=True, text=True).stdout.strip().split(",")[:2])
        except Exception:
            QB, QH = 1080, 1920
        ziel = quelle.with_name(f"{quelle.stem}_{laenge}s{vor}.mp4")
        kette = []
        for n, (a, b) in enumerate(teile):
            kette.append(f"[0:v]trim={a:.2f}:{b:.2f},setpts=PTS-STARTPTS[v{n}];"
                         f"[0:a]atrim={a:.2f}:{b:.2f},asetpts=PTS-STARTPTS,"
                         f"afade=t=in:d=0.03,afade=t=out:st={max(0, b - a - 0.05):.2f}:d=0.05[a{n}];")
        kette.append("".join(f"[v{n}][a{n}]" for n in range(len(teile)))
                     + f"concat=n={len(teile)}:v=1:a=1[vc][ac];")
        # 27.11. (Levin: „die Clips können noch deutlich besser“):
        # 1) kurzer Zoom (Punch-in, 10 %) auf den lautesten Moment - wie bei guten TikTok-Edits
        # 2) Lautstärke angleichen (loudnorm auf -14 LUFS, TikTok-/YouTube-Standard)
        zoom = ""
        try:
            werte, beste, versatz = lautstaerke(quelle), None, 0.0
            for a_, b_ in teile:
                for t_, db in werte:
                    if a_ <= t_ < b_ and (beste is None or db > beste[1]):
                        beste = (versatz + t_ - a_, db)
                versatz += b_ - a_
            if beste and 0.8 <= beste[0] <= dauer - 0.8:
                za, zb = max(0.0, beste[0] - 0.15), beste[0] + 0.75
                zoom = (f"scale=w='trunc(iw*(1+0.10*between(t,{za:.2f},{zb:.2f}))/2)*2':h=-2:eval=frame,"
                        f"crop={QB}:{QH}:(in_w-{QB})/2:(in_h-{QH})/2,")
        except Exception as fehler:
            log(f"  Zoom übersprungen ({fehler})")
        hook = ""
        # 11.12.: Twitch-Titel nicht mehr einbrennen - eigener Kontext-Text kommt später (veredeln.py)
        if HOOK_TWITCH and c.get("hook") and QH >= 1800:
            try:
                hook = hook_filter(c["hook"])
            except Exception as fehler:
                log(f"  Hook-Text übersprungen ({fehler})")
        kette.append(f"[vc]{zoom}{hook}null[v];[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")   # 01.01.: sonst 96 kHz
        befehl = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(quelle),
                  "-filter_complex", "".join(kette), "-map", "[v]", "-map", "[a]",
                  "-c:v", "libx264", "-preset", "veryfast",
                  "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(ziel)]
        if subprocess.run(befehl).returncode == 0 and ziel.exists() and ziel.stat().st_size > 50000:
            quelle.unlink()
            c["datei"] = ziel.name
            c["dauer"] = round(dauer, 1)
            c["variante"] = f"{laenge}s, {vor}s vor Höhepunkt"
            if ende - start > laenge + 3:
                c["verlaengert"] = True     # guter Clip, läuft länger als die Variante
            c["schnitt"] = f"{start:.1f}-{ende:.1f}, {len(teile) - 1} Pausen raus"
            # 21.12.: Wörter mit Zeiten im FERTIGEN Clip - damit wählt der Task den Cold Open
            c["woerter_clip"] = woerter_im_clip(c, teile)
            log(f"  {ziel.name}: Variante {c['variante']}, Schnitt {start:.1f}-{ende:.1f} s, "
                f"{len(teile) - 1} Pausen raus, {dauer:.1f} s")
        else:
            c["variante"] = f"{CLIP_SEKUNDEN}s, {VORLAUF_SEKUNDEN}s vor Höhepunkt"
            if ziel.exists():
                ziel.unlink()


def main(ausser=(), anzahl=None, vod=False):
    """Ein Durchgang mit einem Kanal. Gibt (kanal, anzahl_clips) zurück, sonst (None, 0)."""
    anzahl = anzahl or ANZAHL
    auftrag = None
    if AUFTRAG.exists():
        try:
            auftrag = json.loads(AUFTRAG.read_text(encoding="utf-8"))
        except Exception:
            auftrag = None
    liste = [auftrag["kanal"]] if auftrag and auftrag.get("kanal") else kanaele()
    if auftrag:
        log(f"Sonderauftrag: {auftrag}")
    if not liste:
        log("kanaele.txt ist leer – bitte mindestens einen Kanal eintragen.")
        return None, 0

    erledigt = json.loads(ERLEDIGT.read_text(encoding="utf-8")) if ERLEDIGT.exists() else []

    # jeden Tag mit einem anderen Kanal anfangen, damit alle drankommen
    tag = int(time.strftime("%j"))
    if not auftrag:
        liste = liste[tag % len(liste):] + liste[:tag % len(liste)]

    import webclipper as wc
    wc.CLIP_LAENGE = CLIP_SEKUNDEN
    wc.VORLAUF = VORLAUF_SEKUNDEN
    wc.MAX_LAENGE = MAX_MINUTEN * 60
    wc.IGNORIERE_START = 600        # Startbildschirm/Intro der Streams (erste 10 Min.) überspringen
    wc.UNTERTITEL_SPRACHE = "en"    # nur englischsprachige Streamer (Levin, 24.11.)
    wc.ARBEITSORDNER.mkdir(exist_ok=True)
    wc.AUSGABEORDNER.mkdir(exist_ok=True)
    wc.waehle_encoder()

    versuche = 0
    ziel, irl = None, False
    if TOPCLIPS and not vod and not (auftrag and (auftrag.get("suche") or auftrag.get("vod"))):
        # 17.12. (Levin: Ziel 100.000 Views): nicht mehr reihum nach Tag, sondern zuerst der
        # Kanal, dessen neue Top-Clips gerade am meisten gesehen werden (Summe der besten 5).
        # Vorher kam z. B. Speed dran, obwohl seine Twitch-Clips nur 30-95 Aufrufe hatten.
        gesammelt = []
        for zeile in liste:
            kanal = zeile.split()[0]
            if kanal in ausser:
                continue
            try:
                # 19.12. (Levin: „was machen andere besser“): große Clip-Kanäle posten Momente
                # innerhalb von Stunden. Deshalb zuerst die Top-Clips der letzten 24 Stunden,
                # danach die restlichen der Woche.
                # 23.12.: früher abgelehnte Top-Clips gar nicht erst laden und auch nicht bei
                # der Kanal-Reihenfolge („beste 5“) mitzählen (vorher nur erledigte), Levin ja
                abgelehnt = abgelehnte_laden()
                frisch = [k for k in top_clips(kanal, zeitraum="24hr")
                          if k["url"] not in erledigt and k["url"] not in abgelehnt]
                gesehen = {k["url"] for k in frisch}
                woche = [k for k in top_clips(kanal) if k["url"] not in erledigt
                         and k["url"] not in abgelehnt and k["url"] not in gesehen]
                if abgelehnt:
                    log(f"{kanal}: früher abgelehnte Top-Clips übersprungen (gemerkt: {len(abgelehnt)})")
                frisch = [dict(k, frisch=True) for k in frisch if k["views"] >= min_views(kanal)]
                woche = [k for k in woche if k["views"] >= min_views(kanal)]
                # 28.12. (Levin: „du kannst auch aus alten Streams Clips nehmen“): reicht die Woche
                # nicht, kommen die besten noch nicht benutzten Top-Clips der letzten 30 Tage dazu.
                # 29.12. (Levin: „dann nimm alte Streams“): ältere Top-Clips kommen IMMER dazu, nicht
                # nur zum Auffüllen, und zusätzlich die meistgesehenen Clips aller Zeiten (range=all).
                # Vorher nur 30 Tage und nur bei weniger als 8 neuen Clips; die neuen hatten über die
                # Feiertage nur 700-2.700 Aufrufe und keiner kam über Prüfer-Note 6,5.
                monat = []
                schon = gesehen | {k["url"] for k in woche}
                for bereich in ALT_ZEITRAEUME:
                    try:
                        liste_alt = top_clips(kanal, wie_viele=120, zeitraum=bereich)   # 28.12.: 40 → 120
                    except Exception as fehler:
                        log(f"{kanal}: ältere Top-Clips ({bereich}) nicht abrufbar ({fehler})")
                        continue
                    neu_alt = [dict(k, alt=True) for k in liste_alt
                               if k["url"] not in erledigt and k["url"] not in abgelehnt
                               and k["url"] not in schon and k["views"] >= min_views(kanal) * ALT_FAKTOR]
                    neu_alt = neu_alt[:ALT_MAX]
                    schon |= {k["url"] for k in neu_alt}
                    monat += neu_alt
                    log(f"{kanal}: {len(neu_alt)} ältere Top-Clips ({bereich}) dazu")
                # stärkste zuerst: frische (24 h) bleiben vorne, danach Woche und alte nach Aufrufen
                # 31.12. (Levin: „bau es um, dass wir auch solche Clips bekommen“): Clips, deren Twitch-Titel
                # nach einem Top-Muster klingt (Streich, Rache, Promi, Fail, Schreck, Challenge …), zählen
                # beim Sortieren doppelt und werden dadurch zuerst geladen und bewertet.
                kandidaten = frisch + sorted(woche + monat, key=lambda k: k["views"] * (MUSTER_FAKTOR if muster(k) else 1),
                                             reverse=True)
                log(f"{kanal}: {sum(1 for k in kandidaten if muster(k))} Kandidaten mit Top-Muster im Titel")
                log(f"{kanal}: {len(frisch)} frische Top-Clips (24 h) mit mind. {min_views(kanal)} Aufrufen")
            except Exception as fehler:
                log(f"{kanal}: Top-Clips nicht abrufbar ({fehler})")
                continue
            staerke = sum(k["views"] for k in kandidaten[:5])
            log(f"{kanal}: {len(kandidaten)} neue Top-Clips ({TOPCLIPS_ZEITRAUM}), "
                f"beste 5 zusammen {staerke} Aufrufe")
            gesammelt.append((staerke, zeile, kandidaten))
        gesammelt.sort(key=lambda x: x[0], reverse=True)
        for _, zeile, kandidaten in gesammelt:
            teile = zeile.split()
            kanal = teile[0]
            if len(kandidaten) < TOPCLIPS_MIN:
                continue
            # schwache Clips (unter 10 % des besten) gar nicht erst schneiden
            # frische Clips (24 h) bleiben immer drin, ältere nur ab 10 % des besten
            # 01.01.: Grenze nur aus den neuen Clips (vorher setzte ein Allzeit-Clip mit 400.000 Aufrufen die
            # Grenze auf 40.000 und alle Clips der Woche flogen raus); ältere haben ihre eigene Grenze (ALT_FAKTOR)
            neue = [k["views"] for k in kandidaten if not k.get("alt")] or [min_views(kanal)]
            grenze = max(min_views(kanal), max(neue) * 0.10)
            kandidaten = [k for k in kandidaten if k.get("frisch") or k.get("alt") or k["views"] >= grenze
                          or (muster(k) and k["views"] >= grenze / 2)]   # 31.12.: Muster-Clips schon ab 5 %
            if not kandidaten:
                log(f"{kanal}: keine Top-Clips mit mind. {min_views(kanal)} Aufrufen - nächster Kanal")
                continue
            irl = len(teile) > 1 and teile[1].lower() == "irl"
            clips = clips_aus_top_clips(wc, kanal, kandidaten, anzahl)
            if len(clips) >= TOPCLIPS_MIN:
                wc.STATE["clips"] = clips
                wc.STATE["titel"] = f"Top-Clips {kanal} ({TOPCLIPS_ZEITRAUM})"
                ziel = "topclips:" + kanal
                erledigt.extend(c["quelle"] for c in clips)
                break

    # 16.12.: Levin will nur neue Top-Clips, nie VOD-Clips. VOD nur noch bei Sonderauftrag
    # mit "suche" oder "vod" (ein VOD-Lauf dauerte 16.12. über 45 Minuten und war nutzlos).
    # 24.12. (Levin: „du kannst auch weiterhin die Tonspur runterladen und selbst gucken, wenn du
    # nichts über 65 Punkte findest“): VOD-Suche als Ersatz, wenn kein Top-Clip krass genug ist.
    nur_top = TOPCLIPS and not vod and not (auftrag and (auftrag.get("suche") or auftrag.get("vod")))
    if nur_top and not ziel:
        log("Keine neuen Top-Clips - kein VOD-Ersatz, Lauf endet")
    # Kandidaten der Reihe nach probieren: klappt ein Video nicht, nimm das nächste
    for zeile in ([] if (ziel or nur_top) else liste):
        teile = zeile.split()
        kanal = teile[0]
        try:
            if auftrag and auftrag.get("suche"):
                # "suche" kann eine Liste sein: erstes Wort mit Treffern gewinnt (z. B. ["hikaru", "chess"])
                woerter = auftrag["suche"] if isinstance(auftrag["suche"], list) else [auftrag["suche"]]
                urls = []
                for wort in woerter:
                    urls = neueste_videos(kanal, 40, wort)
                    log(f"{kanal}: {len(urls)} Video(s) mit „{wort}“ im Titel gefunden")
                    if urls:
                        break
            elif vod:
                urls = neueste_videos(kanal, 8, max_alter_tage=VOD_MAX_ALTER_TAGE)   # 28.12.: 3 → 8 Streams ansehen
                log(f"{kanal}: {len(urls)} neue Stream(s) der letzten {VOD_MAX_ALTER_TAGE} Tage für die Tonspur-Suche")
            else:
                urls = neueste_videos(kanal)
        except Exception as fehler:
            log(f"{kanal}: Videoliste nicht abrufbar ({fehler})")
            continue
        for url in urls:
            if url in erledigt and not (auftrag and auftrag.get("erneut")):
                continue    # "erneut": schon geschnittenes Video noch mal (nur für Probe-Clips)
            versuche += 1
            irl = len(teile) > 1 and teile[1].lower() == "irl"
            log(f"Neues Video: {url}")
            wc.LAUF["nummer"] += 1
            wc.arbeite(url, ANZAHL, True, False, wc.LAUF["nummer"])
            if wc.STATE.get("phase") == "fertig" and wc.STATE.get("clips"):
                ziel = url
                break
            log(f"Clipper ist nicht fertig geworden (Phase: {wc.STATE.get('phase')}).")
            for z in wc.STATE.get("log", [])[-2:]:
                log("   " + z)
            if versuche >= (VOD_VERSUCHE if vod else 4):
                break
        if ziel or versuche >= (VOD_VERSUCHE if vod else 4):
            break

    if not ziel:
        log("Kein Video hat geklappt – heute keine neuen Clips.")
        return None, 0

    log("Bearbeite Clips (Facecam, Untertitel) ...")
    bearbeite_clips(wc, irl)

    # Nur die besten Clips behalten (Bewertung des Clippers: Ton, Chat, Gesagtes)
    def wert(c):
        # kaum Gesprochenes (Musik, Startbildschirm, stilles Spielen) = schwacher Clip
        woerter = len((c.get("text") or "").split())
        if heikel(c.get("text") or ""):
            return -1          # sexuelle Inhalte/Beleidigungen: TikTok bestraft so etwas
        if c.get("ohne_gesicht"):
            return -1          # 25.11.: kein Gesicht gefunden - lieber weglassen als falsches Bild
        return c.get("punkte", 0) * (0.5 if woerter < 15 else 1.0)
    clips = sorted(wc.STATE["clips"], key=wert, reverse=True)
    weg = [c for c in clips if wert(c) < 0]
    if weg:
        log(f"  {len(weg)} Clip(s) mit heiklem Inhalt aussortiert")
    clips = [c for c in clips if wert(c) >= 0] + weg      # heikle ans Ende -> werden gelöscht
    behalten = min(BEHALTEN, len(clips) - len(weg))
    for c in clips[behalten:]:
        datei = wc.AUSGABEORDNER / c.get("datei", "")
        if datei.is_file():
            datei.unlink()
    wc.STATE["clips"] = clips[:behalten]

    # Eindeutige Namen: Datum_Kanal_Nummer.mp4 (sonst gibt es jeden Tag wieder clip_01 ...)
    vorne = time.strftime("%Y-%m-%d") + "_" + "".join(z for z in kanal.lstrip("@") if z.isalnum())
    # 01.12.: zweiter Lauf am selben Tag mit demselben Kanal -> gleiche Namen -> nicht hochgeladen.
    # Deshalb Nummern nach den schon vergebenen weiterzählen.
    try:
        import tiktok_links as _tl
        vergeben = json.loads(_tl.LINKS.read_text(encoding="utf-8")) if _tl.LINKS.exists() else {}
    except Exception:
        vergeben = {}
    schon = [int(k[len(vorne) + 1:len(vorne) + 3]) for k in vergeben
             if k.startswith(vorne + "_") and k[len(vorne) + 1:len(vorne) + 3].isdigit()]
    plus = max(schon) if schon else 0
    for c in wc.STATE["clips"]:
        c["nummer_name"] = int(c.get("nummer", 0)) + plus
        alt = wc.AUSGABEORDNER / c.get("datei", "")
        neu = wc.AUSGABEORDNER / f"{vorne}_{c['nummer_name']:02d}.mp4"
        if alt.is_file():
            alt.rename(neu)
            c["datei"] = neu.name
    wc.STATE["kanal"] = kanal.lstrip("@")
    teste_varianten(wc)
    # 17.12.: Regel 15-30 s (mind. 12 s, bis 32 s fürs natürliche Ende) erst NACH dem Schnitt
    # prüfen - am 17.12. kamen trotz Vorab-Prüfung Clips mit 1,4 s, 6,1 s und 60 s durch.
    gut, raus = [], []
    for c in wc.STATE["clips"]:
        datei = wc.AUSGABEORDNER / c.get("datei", "")
        try:
            d = float(wc.dauer_von(datei))
        except Exception:
            d = 0.0
        (gut if 12.0 <= d <= 32.5 and c.get("schnitt") else raus).append((c, d))
    for c, d in raus:
        if c.get("satz_offen"):
            log(f"  {c.get('datei')}: endet mitten im Satz - wird nicht hochgeladen")
        else:
            log(f"  {c.get('datei')}: {d:.1f} s - passt nicht (12-32 s), wird nicht hochgeladen")
        (wc.AUSGABEORDNER / c.get("datei", "")).unlink(missing_ok=True)
    wc.STATE["clips"] = [c for c, _ in gut]
    if not wc.STATE["clips"]:
        log("Kein Clip hat die richtige Länge - heute keine neuen Clips.")
        ERLEDIGT.write_text(json.dumps(erledigt[-1000:], indent=1), encoding="utf-8")
        return None, 0
    log("Beste Clips: " + ", ".join(f"{c.get('datei')} ({c.get('punkte', 0)} P.)"
                                      for c in wc.STATE["clips"]))

    wc.stand_sichern()          # Titel und Clips für Claude in arbeit/stand.json
    if ziel not in erledigt:
        erledigt.append(ziel)
    ERLEDIGT.write_text(json.dumps(erledigt[-1000:], indent=1), encoding="utf-8")
    log(f"{len(wc.STATE['clips'])} Clips fertig. Lade für TikTok hoch ...")

    import tiktok_links
    vorher = set(json.loads(tiktok_links.LINKS.read_text(encoding="utf-8"))) if tiktok_links.LINKS.exists() else set()
    tiktok_links.main()
    if auftrag and auftrag.get("vorschau"):
        # Vorschau: Clips NICHT in den Puffer, sondern nach clips/vorschau.json -
        # erst einplanen, wenn Levin sie gesehen und ja gesagt hat.
        links = json.loads(tiktok_links.LINKS.read_text(encoding="utf-8"))
        neu = {k: v for k, v in links.items() if k not in vorher}
        alt = json.loads(VORSCHAU.read_text(encoding="utf-8")) if VORSCHAU.exists() else {}
        alt.update(neu)
        VORSCHAU.write_text(json.dumps(alt, indent=1, ensure_ascii=False), encoding="utf-8")
        tiktok_links.LINKS.write_text(json.dumps({k: v for k, v in links.items() if k not in neu},
                                                 indent=1, ensure_ascii=False), encoding="utf-8")
        log(f"Vorschau: {len(neu)} Clips in clips/vorschau.json (nicht im Puffer).")
    log("Fertig. Claude plant die Clips am Abend ein.")
    return kanal.lstrip("@"), len(wc.STATE["clips"])


ZIEL_PRO_LAUF = 15
KRASS_VOD_GRENZE = 65     # 24.12. (Levin): darunter selbst in der Tonspur neuer Streams suchen
VOD_ANZAHL = 8            # Clips aus der Tonspur-Suche (ein VOD-Lauf dauert lange)
VOD_VERSUCHE = 2          # höchstens 2 Streams pro Lauf
VOD_MAX_ALTER_TAGE = 7    # 01.01.2027: 21 → 7 Tage (frische Momente; 28.12. war 3 → 21)


def mehrere_kanaele():
    """Erst der stärkste Kanal; bringt er weniger als ZIEL_PRO_LAUF Clips, mit dem nächsten
    auffüllen (höchstens 3 Kanäle). arbeit/stand.json enthält am Ende die Clips aller Kanäle."""
    benutzt, alle, titel = [], [], []
    for _ in range(3):
        rest = ZIEL_PRO_LAUF - len(alle)
        if rest <= 0:
            break
        kanal, n = main(ausser=tuple(benutzt), anzahl=None if not benutzt else max(rest, 5))
        if not kanal:
            break
        benutzt.append(kanal)
        try:
            import webclipper as wc
            stand = json.loads(wc.STAND_DATEI.read_text(encoding="utf-8"))
            for c in stand.get("clips", []):
                c.setdefault("kanal", kanal)
            alle += stand.get("clips", [])
            titel.append(stand.get("titel", kanal))
        except Exception as fehler:
            log(f"Stand nicht gelesen ({fehler})")
        if AUFTRAG.exists():
            break       # Sonderauftrag: nur ein Durchgang
        if len(alle) < ZIEL_PRO_LAUF:
            log(f"Erst {len(alle)} Clips - fülle mit dem nächsten Kanal auf")
    krass_max = max((c.get("krass", 0) or 0 for c in alle), default=0)
    if krass_max < KRASS_VOD_GRENZE and not AUFTRAG.exists():
        log(f"Kein Top-Clip mit mind. {KRASS_VOD_GRENZE} Krass-Punkten (bester: {krass_max}) "
            f"- suche selbst in der Tonspur der neuesten Streams")
        try:
            kanal, n = main(anzahl=VOD_ANZAHL, vod=True)
        except Exception as fehler:
            kanal, n = None, 0
            log(f"Tonspur-Suche abgebrochen ({fehler})")
        if kanal:
            benutzt.append(kanal + " (Tonspur)")
            try:
                import webclipper as wc
                stand = json.loads(wc.STAND_DATEI.read_text(encoding="utf-8"))
                for c in stand.get("clips", []):
                    c.setdefault("kanal", kanal)
                    c["quelle_art"] = "tonspur"
                alle += stand.get("clips", [])
                titel.append(stand.get("titel", kanal) + " (Tonspur)")
            except Exception as fehler:
                log(f"Stand nicht gelesen ({fehler})")
    if len(benutzt) > 1:
        import webclipper as wc
        stand = json.loads(wc.STAND_DATEI.read_text(encoding="utf-8"))
        stand["clips"], stand["titel"] = alle, " + ".join(titel)
        wc.STAND_DATEI.write_text(json.dumps(stand), encoding="utf-8")
        log(f"Lauf fertig: {len(alle)} Clips von {', '.join(benutzt)}")


if __name__ == "__main__":
    # nicht doppelt laufen (z. B. Autostart + "Neue Clips jetzt")
    if SPERRE.exists() and time.time() - SPERRE.stat().st_mtime < 3 * 3600:
        print("Die Automatik läuft schon.")
        sys.exit(0)
    SPERRE.parent.mkdir(exist_ok=True)
    SPERRE.write_text(time.strftime("%Y-%m-%d %H:%M"), encoding="utf-8")
    try:
        mehrere_kanaele()
    finally:
        SPERRE.unlink(missing_ok=True)
        AUFTRAG.unlink(missing_ok=True)     # Sonderauftrag gilt nur für einen Lauf
