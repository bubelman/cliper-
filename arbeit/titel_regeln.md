# Titel, Beschreibung und Clip-Auswahl (Stand 17.12.2026)

Gilt für YouTube (12-Uhr-Clip), Instagram und TikTok. Alles auf Englisch.
Quellen: vidIQ „How to Write the Best Titles for YouTube Shorts“, clipspeed.ai „Viral Titles and Descriptions for Shorts 2026“.

## Titel
- Streamer-Name ganz vorne (das suchen die Leute) – die wichtigsten Wörter in den ersten 40 Zeichen, weil das Handy danach abschneidet.
- Konkret: Name + was passiert + Spiel, Gast oder Zahl.
- Neugier: zeigen, worum es geht, aber die Auflösung nicht verraten.
  Gut: „Kai Cenat asked Marvel's president ONE question…“ – Schlecht: „Kai Cenat funny moment“.
- Nur echte Fakten aus Transkript, Twitch-Titel und Standbildern. Kein Clickbait, das der Clip nicht einlöst.
- Nicht jedes Mal dasselbe Muster (abwechseln: Frage, unfertiger Satz, Zahl, Gegensatz).
- Keine Emojis, höchstens ein Wort in GROSSBUCHSTABEN.
- YouTube: Kernsatz 30–60 Zeichen, danach 2–3 Hashtags (Streamer-Hashtag + #shorts, ggf. Spiel/Gast), zusammen höchstens 100 Zeichen.
- Instagram/TikTok: Kernsatz höchstens 60 Zeichen.

## Beschreibung (Feld „text“)
1. Zeile: Titel ohne Hashtags (Name + Spiel/Gast als Suchbegriff).
2. Zeile: ein kurzer Satz Einordnung, was vorher passiert ist – nur Fakten aus dem Clip.
3. Zeile: die „ende“-Frage, damit Leute kommentieren.
4. Zeile: 3–5 Hashtags, nicht mehr. YouTube: Streamer, Spiel/Gast, #shorts. Instagram: Streamer, Spiel/Gast, #twitch, #reels. TikTok: Streamer, Spiel/Gast, #twitch.

## Clip-Auswahl: nur richtig gute Clips
Nicht nehmen (nächsten Kandidaten prüfen):
- Werbespots, Trailer, fertig geschnittene YouTube-Videos statt Stream-Moment.
- Ein anderer Streamer als Kai Cenat, IShowSpeed oder Jynxzi.
- Eingebrannte fremde Untertitel (auch Speeds lila Live-Untertitel).
- Filmszenen, fremde Musik, Anzügliches (z. B. Strip-Club in GTA).
- Spiel oben und Gesicht unten, oder oben ein Zufallsausschnitt.
Anfang: In Sekunde 1 muss schon etwas passieren (Reaktion, Spannung) – kein ruhiger Einstieg.
Ende: Letzte Wörter im Transkript bilden einen fertigen Satz, die Pointe ist drin. Endet der Clip mitten im Satz oder vor der Reaktion → nicht nehmen.

## Algorithmus (Recherche 17.12.2026)
Alle drei Plattformen zeigen jeden Clip erst einer kleinen Testgruppe. Nur wenn die schaut, kommt die nächste, größere Gruppe.
- YouTube Shorts: wichtigstes Signal „Viewed vs. Swiped Away“ (gut: 70–90 %), dann Ø angeschaut. Erste 1–2 Sekunden entscheiden.
- Instagram Reels: Watch Time, Sends (per DM verschickt) und Likes – Sends zählen für neue Leute am meisten, Originalität wird belohnt.
- TikTok: Komplett-angeschaut-Rate und Rewatches am stärksten, dann Shares und Saves.
Folgen für die Auswahl:
- Für jeden Clip fragen: Würde man den einem Freund schicken? (lustig, krass, unglaublich) – solche Clips zuerst.
- Gaming-Action und klare Reaktionen vor langen Gesprächen (unsere Zahlen: Talk-Clips halten schlechter).
- TikTok: eher kürzere Clips (15–22 s), damit mehr Leute bis zum Ende schauen und der Clip loopt.
- Ende direkt nach der Pointe/Reaktion, damit der Clip sauber loopt.

## Cold Open, Ende und Text oben (Levin 21.12.2026: „es ist viel besser, kannst du das bei allen so machen“)
Vorbild: YouTube-Clip 20.12. (Jynxzi „only rule for being happy“). Prüfer-Note vorher 5,5, mit Cold Open 6,5.
- **Cold Open:** Jeder Clip startet mit dem stärksten GANZEN Satz bzw. der Reaktion (Kernaussage, Ausruf, Lachen), danach läuft der Clip normal. Kein Satzfetzen. Für jeden Eintrag in buffer_plan.json das Feld `"coldopen": [von, bis]` setzen, in Sekunden im gelieferten Clip (wie „schnitt“). Zeiten aus `woerter_clip` in arbeit/stand.json bzw. älteren Ständen nehmen (Wortzeiten im fertigen Clip). Von 0,05 s vor dem ersten Wort bis 0,1 s nach dem letzten Wort, 1,5–4 s lang, Start frühestens bei 2 s. Bei Clips mit Überraschung lieber die Reaktion zeigen als die Auflösung verraten. Fehlt `woerter_clip` (Clips vor dem 21.12.), schneidet veredeln.py automatisch den ganzen Satz um den lautesten Moment.
- **Ende:** direkt nach dem letzten Satz bzw. der Reaktion. Kein stiller Auslauf, kein einzelnes Nachwort nach langer Pause. auto.py macht das seit 21.12. automatisch. Bei älteren Clips mit Feld `"schnitt"` nachkürzen (mindestens 12 s).
- **Text oben:** stellt die Frage, die der Cold Open aufwirft, ohne die Antwort zu verraten. Ein Doppelpunkt am Ende ist gut („Jynxzi's only rule for being happy:“). Nicht „The only person X compares himself to…“, wenn die Antwort offensichtlich ist.

## Promi-Momente: Plus-Punkt, nicht automatisch (Levin 21.12.2026: „ein Plus-Punkt, aber nicht automatisch“)
3 der 5 besten Shorts hatten einen bekannten Gast oder ein großes Spiel (Kai und Anthony Mackie 2.145, Kai und RDJ 1.511, Kai & Speed GTA-6-Crash 1.863). Deshalb:
- Ist im Clip ein bekannter Gast (Schauspieler, Sportler, Musiker, anderer großer Streamer) oder ein großes Spiel bzw. Ereignis (z. B. GTA 6) klar zu sehen oder zu hören, gibt das bei der Auswahl einen Plus-Punkt (bei Prüfer-Noten: +0,5 auf die Gesamtnote, nur für die Reihenfolge, höchstens bis 10).
- Das ist KEIN Automatismus: Ein Promi-Clip ohne echte Reaktion, ohne gutes Ende oder mit schlechtem Bild wird nicht genommen, nur weil ein Promi drin ist. Ein starker Clip ohne Promi schlägt einen schwachen Promi-Clip.
- Nur zählen, was man im Clip sieht oder hört (Transkript, twitch_titel, Standbilder). Keinen Promi erfinden oder vermuten.

## Prüfpunkt Reaktion (Levin 21.12.2026: „das ist auch gut“)
Die Prüfer im 12-Uhr-Task geben zusätzlich eine sechste Note: **Reaktion** = Gibt es in den ersten 2 Sekunden (inklusive Cold Open) eine sichtbare, echte Reaktion (Lachen, Schreien, Schock, große Geste, Gesichtsausdruck)? Grund: Die besten Shorts hatten alle sofort eine (Jynxzi Ketchup-Chips 2.612, Kai Mackie-Memes 2.145). Der ruhige Talk-Clip vom 20.12. kam nicht über 7. Beim Cold Open lieber die Reaktion zeigen als einen ruhigen Satz.

## Prüfpunkt „ohne Vorwissen verständlich“ strenger (Levin 22.12.2026: „mach bitte alles davon“)
Die Prüfer im 12-Uhr-Task geben diese Note schon. Ab jetzt zählt sie stärker. Grund: Die 2 Shorts mit dem niedrigsten „Hängen geblieben“ waren leise Momente, die man nur mit Vorwissen versteht: Kai PC-Klick (1.275 Views, 38,7 %) und Speed mit dem Schuh (1.233 Views, 40,1 %). Die besten 3 versteht man sofort: Jynxzi isst zum ersten Mal Ketchup (4.593 Views, 50,4 %), Kai zeigt Anthony Mackie seine Memes (2.170, 53,9 %), GTA-6-Crash (1.863, 47,3 %).
- Test: Kann man den Clip in einem Satz erklären, ohne den Streamer zu kennen („wer macht was mit welchem Ding“)? Wenn nicht: höchstens 6 Punkte für „verständlich“.
- Leise Momente (Schweigen, kleine Geste, Rührung ohne Worte) und Insider (Chat-Witze, Leute, die man kennen muss) zählen nicht als verständlich.
- Liegt „verständlich“ im Durchschnitt der 3 Prüfer unter 7, kann der Clip nicht über 9 kommen (dann zählt er höchstens als 9,0).
