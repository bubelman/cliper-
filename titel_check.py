"""Titel- und Beschreibungs-Check (Levin 23.12.2026: „gucke so gut wie es geht nach und mache es dann so gut wie es geht“).

Räumt Titel und Beschreibungen in clips/buffer_plan.json auf, bevor sie gepostet werden:
- falsche Anführungszeichen und Zeichen am Anfang/Ende weg (22.12.: „… #shorts“ mit Anführungszeichen am Ende)
- doppelte Leerzeichen, Emojis im Titel weg
- nur saubere Hashtags (Kleinbuchstaben, nur Buchstaben/Zahlen), keine doppelten, YouTube-Titel ohne Hashtags (28.12.), höchstens 5 in der Beschreibung
- Schreibfehler-Hashtags wie #shortsyoutube werden zu #shorts
Was sich nicht automatisch reparieren lässt, wird als Warnung ausgegeben (Kernsatz zu lang usw.).

Aufruf: python titel_check.py          -> prüft offene/manuelle Einträge und speichert die Reparaturen
        python titel_check.py --nur-pruefen
"""
import json
import re
import time
import sys
import unicodedata
from pathlib import Path

PLAN = Path("clips/buffer_plan.json")
KERN_MAX = 60          # Kernsatz (ohne Hashtags), Ziel eher 40
KERN_ZIEL = 40         # YouTube schneidet im Shorts-Feed bei ca. 40 Zeichen ab
TITEL_MAX = 100
MAX_TAGS_TITEL = 3
MAX_TAGS_TEXT = 5      # Instagram erlaubt seit Dez. 2025 höchstens 5
ERSETZE = {"#shortsyoutube": "#shorts", "#youtubeshorts": "#shorts", "#short": "#shorts",
           "#shortsvideo": "#shorts", "#shortsfeed": "#shorts"}
# 26.12.: Hashtags, die nichts bringen (Studien 2026: #fyp/#viral sagen dem Algorithmus nichts)
# oder Werbung für fremde Marken sind (z. B. Speeds Sponsor #drsquatch am 22.-24.12.)
NUTZLOS = {"#fyp", "#foryou", "#foryoupage", "#fy", "#viral", "#trending", "#explore", "#explorepage",
           "#drsquatch", "#ad", "#sponsored", "#funny", "#lol", "#xyzbca"}
RAND = " \t|-–—:;,"
ANF = "\"'“”„‚‘’«»`´"


def _ohne_emoji(s):
    return "".join(z for z in s if unicodedata.category(z) not in ("So", "Cs", "Co")
                   and not 0xFE00 <= ord(z) <= 0xFE0F and ord(z) != 0x200D)


def _tags(teil):
    aus = []
    for t in re.findall(r"#[^\s#]+", teil):
        t = "#" + re.sub(r"[^a-z0-9]", "", t[1:].lower())
        t = ERSETZE.get(t, t)
        if len(t) > 2 and t not in aus and t not in NUTZLOS:
            aus.append(t)
    return aus


def _rand_putzen(s):
    """Leerzeichen/Trennzeichen am Rand weg; Anführungszeichen nur, wenn sie kein Paar bilden."""
    for _ in range(4):
        s = s.strip(RAND)
        if s and s[-1] in ANF and sum(s.count(q) for q in ANF) % 2 == 1:
            s = s[:-1]
            continue
        if s and s[0] in ANF and sum(s.count(q) for q in ANF) % 2 == 1:
            s = s[1:]
            continue
        break
    return s


def _trenne(s):
    """Text vor dem ersten Hashtag und die Hashtags."""
    m = re.search(r"(^|\s)#\w", s)
    if not m:
        return s, []
    return s[:m.start()], _tags(s[m.start():])


# 26.12. (Vorbild große Clip-Kanäle): 1-2 Emojis am Titel-Ende sind erlaubt
EMOJIS_OK = ["😭", "💀", "🤣", "😂", "🔥", "👀", "😮", "🤯", "😳", "💰", "🎄", "♟️", "♟", "⚽", "🏀", "🏈", "🎮", "❤️", "💔", "🥶", "😱"]


def _end_emojis(s):
    """Erlaubte Emojis aus dem Titel holen (höchstens 2, in Reihenfolge)."""
    gefunden = []
    for e in sorted(EMOJIS_OK, key=len, reverse=True):
        if e in s and e not in gefunden and not any(e in g for g in gefunden):
            gefunden.append((s.index(e), e))
    gefunden = [e for _, e in sorted(x for x in gefunden if isinstance(x, tuple))]
    return gefunden[:2]


def putze_titel(titel, network):
    warn = []
    emo = _end_emojis(titel or "")
    t = _ohne_emoji(titel or "").replace("\u00a0", " ")
    kern, tags = _trenne(t)
    kern = _rand_putzen(re.sub(r"\s+", " ", kern))
    kern = kern.replace("...", "…")
    if network == "youtube":
        # 27.12. (Levin: „#shorts, das meine ich“): kein #shorts mehr im Titel. Studie 17.280 Shorts:
        # ohne Hashtags im Titel ca. doppelt so viele Views im Mittel; YouTube erkennt Shorts selbst.
        # 28.12. (Levin: „dann mach beides“): gar keine Hashtags mehr im YouTube-Titel; putze()
        # verschiebt sie in die Beschreibung. Vorher: [x for x in tags if x != "#shorts"][:2]
        tags = []
    else:
        tags = []          # Instagram/TikTok: Hashtags gehören in die Beschreibung
    kern_e = (kern + (" " + "".join(emo) if emo else "")).strip()
    neu = (kern_e + (" " + " ".join(tags) if tags else "")).strip()
    while len(neu) > TITEL_MAX and len(tags) > 1:
        tags.pop(-2 if tags[-1] == "#shorts" else -1)
        neu = (kern_e + " " + " ".join(tags)).strip()
    if len(kern) > KERN_MAX:
        warn.append(f"Kernsatz {len(kern)} Zeichen (max. {KERN_MAX}, Ziel {KERN_ZIEL})")
    if kern.endswith("?") and re.match(r"(?i)^(is|are|does|do|did|can|will|would|was|has)\b", kern):
        warn.append("Ja/Nein-Frage als Titel (schneidet eher schlechter ab)")
    return neu, warn


def putze_text(text, network=""):
    warn = []
    zeilen = [re.sub(r"[ \t]+", " ", z).strip() for z in (text or "").replace("\r", "").split("\n")]
    zeilen = [_rand_putzen(z) for z in zeilen if z.strip()]
    tags, rest = [], []
    for z in zeilen:
        kern, t = _trenne(z)
        for x in t:
            if x not in tags and not (network == "youtube" and x == "#shorts"):
                tags.append(x)
        if kern.strip():
            rest.append(kern.strip())
    if len(tags) > MAX_TAGS_TEXT:
        warn.append(f"{len(tags)} Hashtags, gekürzt auf {MAX_TAGS_TEXT}")
        tags = tags[:MAX_TAGS_TEXT]
    neu = "\n".join(rest + ([" ".join(tags)] if tags else []))
    return neu, warn


def putze(p):
    """Eintrag aus buffer_plan.json aufräumen. Gibt eine Liste von Warnungen zurück."""
    warn = []
    if p.get("title") and p.get("network") == "youtube":
        # 28.12.: Hashtags aus dem YouTube-Titel in die Beschreibung (letzte Zeile) übernehmen
        _, t_tags = _trenne(_ohne_emoji(p["title"]).replace("\u00a0", " "))
        t_tags = [x for x in t_tags if x != "#shorts"]
        if t_tags:
            _, d_tags = _trenne((p.get("text") or "").replace("\n", " "))
            fehlt = [x for x in t_tags if x not in d_tags]
            if fehlt:
                p["text"] = ((p.get("text") or "").rstrip() + " " + " ".join(fehlt)).strip()
    if p.get("title"):
        neu, w = putze_titel(p["title"], p.get("network", ""))
        if neu != p["title"]:
            p.setdefault("title_vorher", p["title"])
            p["title"] = neu
        warn += w
    if p.get("text"):
        neu, w = putze_text(p["text"], p.get("network", ""))
        if neu != p["text"]:
            p["text"] = neu
        warn += w
    for feld, maxi in (("oben", 60), ("mitte", 50), ("ende", 45)):
        if p.get(feld):
            p[feld] = _rand_putzen(re.sub(r"\s+", " ", _ohne_emoji(p[feld])))
            if len(p[feld]) > maxi:
                warn.append(f"{feld} {len(p[feld])} Zeichen (max. {maxi})")
    return warn


def main():
    nur = "--nur-pruefen" in sys.argv
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    liste = plan if isinstance(plan, list) else next(v for v in plan.values() if isinstance(v, list))
    geaendert = 0
    for p in liste:
        if p.get("status") not in ("offen", "manuell") or (p.get("due") or "")[:10] < time.strftime("%Y-%m-%d"):
            continue      # schon Gepostetes nicht mehr anfassen
        vorher = json.dumps(p, sort_keys=True, ensure_ascii=False)
        warn = putze(p)
        if json.dumps(p, sort_keys=True, ensure_ascii=False) != vorher:
            geaendert += 1
            print(f"repariert: {p.get('id')} -> {p.get('title', '')}")
        for w in warn:
            print(f"WARNUNG {p.get('id')}: {w}")
    if geaendert and not nur:
        PLAN.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{geaendert} Einträge repariert" + (" (nicht gespeichert)" if nur else ""))


if __name__ == "__main__":
    main()
