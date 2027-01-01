# Titel, Beschreibung und Clip-Auswahl (Stand 23.12.2026)

Gilt für YouTube (12-Uhr-Clip), Instagram und TikTok. Alles auf Englisch.
**Seit 23.12.2026 gelten die Abschnitte „Titel“ und „Beschreibung“ unten vor älteren Angaben in den Aufgaben-Texten** (z. B. „text = 4 Zeilen“ oder „höchstens 60 Zeichen“ im Abend-Task).
Quellen: vidIQ „How to Write the Best Titles for YouTube Shorts“, clipspeed.ai „Viral Titles and Descriptions for Shorts 2026“.

## Titel (neu 23.12.2026, Levin: „gucke so gut wie es geht nach und mache es dann so gut wie es geht“)
Grundlage: eigene YouTube-Zahlen (Windsor, 23.12.) und Studien (vidIQ; overseeros.com: 32.203 Shorts, Titel-Formeln, und 18.436 Shorts, Titel-Länge).
Eigene Zahlen: am besten laufen überraschende, konkrete Fakten: „Jynxzi has never eaten ketchup in his entire life…“ 5.372, „Kai Cenat shows Anthony Mackie a pile of his own memes“ 2.172. Ruhige Stimmungs-Titel liefen schlecht: „IShowSpeed watches Ronaldo's goodbye video in silence…“ 52.

1. **Die ersten 40 Zeichen entscheiden.** YouTube schneidet Shorts-Titel im Handy-Feed bei ca. 40 Zeichen ab. Streamer-Name + das Überraschende müssen da rein. Kernsatz (ohne Hashtags) ideal 25–45 Zeichen, höchstens 60. Studie: Titel mit 21–40 Zeichen hatten den höchsten Median (53.110 Views gegenüber 11.158 bei 81–100 Zeichen); die Studie sagt aber selbst, dass das je nach Kanal unterschiedlich ist.
2. **Muster „Name + etwas Unerwartetes“.** Gute Signalwörter, nur wenn sie stimmen: never, first time, first ever, ONE, only, can't, almost, finally, lost, won. Beispiele: „Jynxzi has never eaten ketchup…“, „Speed vs Dele Alli came down to ONE goal…“.
3. **Echte Zahl nach vorne, wenn es eine gibt** (Geld, Tore, Tage, Platz, Aufrufe): „Speed: first guy to find him won $250K…“. Studie: Titel mit Zahl hatten im Schnitt 1,19-mal so viele Views wie andere Titel desselben Kanals (nur beobachtet, kein Beweis). Nie eine Zahl erfinden.
4. **Bekannter Gast oder großes Spiel in den Titel**, wenn er im Clip ist (Anthony Mackie, RDJ, Ronaldo, GTA 6).
5. **Nicht verwenden:** ruhige Stimmungs-Titel („in silence“, „emotional moment“, „vibes“), Ja/Nein-Fragen („Is this the best…?“ lagen leicht unter dem Schnitt), „funny moment“, Clickbait, das der Clip nicht einlöst.
6. Neugier statt Auflösung: zeigen, worum es geht, aber nicht verraten, wie es ausgeht. Ein „…“ am Ende ist ok, nicht bei jedem Clip.
7. Höchstens ein Wort in GROSSBUCHSTABEN, keine Emojis, keine Anführungszeichen ohne Gegenstück, keine doppelten Leerzeichen.
8. Muster abwechseln (Fakt, Zahl, Gegensatz, unfertiger Satz), nicht jeden Tag dasselbe.
9. **YouTube:** Kernsatz, dann genau 2–3 Hashtags: Streamer-Hashtag, ein Thema-Hashtag (Spiel/Gast), #shorts am Ende (Levin 15.12.: Name und # gehören in den Titel). Höchstens 100 Zeichen. **Instagram/TikTok:** Feld „title“ nur Kernsatz ohne Hashtags, höchstens 60 Zeichen.
10. Hashtags nur aus Kleinbuchstaben und Zahlen, echte Begriffe (#kaicenat, #ishowspeed, #jynxzi, #gta6, #fortnite, #ronaldo, #shorts). Keine Fantasie-Hashtags wie #shortsyoutube.

## Beschreibung (Feld „text“, neu 23.12.2026)
Studien: Bei Shorts klappt kaum jemand die Beschreibung auf; ein bis zwei Sätze mit dem Thema vorne und 3–5 Hashtags reichen. Instagram und TikTok lesen die Beschreibung als Suchtext: wichtige Suchbegriffe (Streamer-Name, Spiel, Gast) gehören in den ersten Satz. Instagram zeigt Reels mit mehr als 5 Hashtags schlechter.
- **YouTube:** Zeile 1: ein Satz mit Streamer-Name + was passiert + Spiel/Gast (Suchbegriffe, nur Fakten). Zeile 2: 3 Hashtags (Streamer, Thema, #shorts).
- **TikTok:** Zeile 1: ein Satz mit Streamer-Name + was passiert (Suchbegriffe). Zeile 2: die „ende“-Frage. Zeile 3: 3–4 Hashtags (Streamer, Thema, #twitch). Zusammen etwa 100–200 Zeichen.
- **Instagram:** Zeile 1: ein Satz mit Streamer-Name + was passiert (Suchbegriffe). Zeile 2: die „ende“-Frage. Zeile 3: höchstens 5 Hashtags (Streamer, Thema, #twitch, #reels).
- Nichts erfinden, was nicht im Clip zu sehen oder zu hören ist.

## Titel-Check (automatisch seit 23.12.2026)
titel_check.py räumt vor dem Veredeln und vor dem Posten jeden offenen Eintrag auf: falsche Anführungszeichen am Rand, doppelte Leerzeichen, Emojis im Titel, kaputte Hashtags (#shortsyoutube → #shorts), höchstens 3 Hashtags im YouTube-Titel und 5 in der Beschreibung, bei Instagram/TikTok keine Hashtags im Titel. Bitte trotzdem vor dem Commit selbst laufen lassen: `python titel_check.py`, und Warnungen (Kernsatz zu lang, Ja/Nein-Frage) beheben.

## Clip-Auswahl: nur richtig gute Clips
Nicht nehmen (nächsten Kandidaten prüfen):
- Werbespots, Trailer, fertig geschnittene YouTube-Videos statt Stream-Moment.
- Ein anderer Streamer als Kai Cenat, IShowSpeed oder Jynxzi.
- Eingebrannte fremde Untertitel (auch Speeds lila Live-Untertitel).
- Filmszenen, fremde Musik, Anzügliches (z. B. Strip-Club in GTA).
- Spiel oben und Gesicht unten, oder oben ein Zufallsausschnitt.
Anfang: In Sekunde 1 muss schon etwas passieren (Reaktion, Spannung) – kein ruhiger Einstieg.
Ende: Letzte Wörter im Transkript bilden einen fertigen Satz, die Pointe ist drin. Endet der Clip mitten im Satz oder vor der Reaktion → nicht nehmen.

## Algorithmus (neu 23.12.2026, Levin: „guck dir zu allen Plattformen an, wie man am besten in den Algorithmus reinkommt“)
Alle drei Plattformen zeigen jeden Clip zuerst einer kleinen Testgruppe. Nur wenn die schaut, kommt die nächste, größere Gruppe. Follower zählen dabei wenig.

**YouTube Shorts**
- Erster Test: bleibt jemand stehen oder wischt weiter („Viewed vs. Swiped away“, gut ab ca. 70 %). Danach: wie viel vom Clip geschaut wird, Wiederholungen (Loop), Shares, Kommentare.
- **Seit 1.10.2026 neu:** YouTube gibt Kanälen weniger Reichweite, die vor allem fremde Clips ohne eigene Zutat hochladen. Kleine technische Änderungen, Vorlagen-Bearbeitung in Masse und nur Zuschnitt zählen laut YouTube nicht als eigen. Was zählt: eigene Einordnung, Storyline, Kommentar. Deshalb: Text oben und Cold Open müssen wirklich DIESEN Moment erklären bzw. erzählen (warum ist das besonders, was war vorher), nie allgemein und nie bei jedem Clip gleich formuliert.

**TikTok**
- Stärkste Signale: Watch-Time, Komplett-angeschaut-Rate, Wiederholungen, Shares. Dann Kommentare, Speichern, Follows. Likes zählen weniger.
- Unter ca. 15 s zählt vor allem die Komplett-Rate, ab ca. 30 s mehr die gesamte Watch-Time. Für uns: TikTok bevorzugt 15–22 s, Ende direkt nach der Pointe, damit der Clip loopt.
- TikTok ist auch eine Suchmaschine: Name + Thema im ersten Satz der Beschreibung (siehe „Beschreibung“).
- Neues wird schnell belohnt: frische Momente (24 h) zuerst, wie schon im Clipper eingestellt.

**Instagram Reels**
- Von Adam Mosseri bestätigt: 1. Watch-Time/Komplett-Rate, 2. Likes pro Reichweite, 3. Sends (per DM verschickt) pro Reichweite. Sends sind für neue Leute das stärkste Signal.
- Konten, die vor allem fremde Inhalte ohne deutliche Bearbeitung posten, werden Nicht-Followern nicht mehr empfohlen; identische Reposts werden durch das Original ersetzt.
- Höchstens 5 Hashtags, Suchbegriffe im ersten Satz.
- Unsere 8 Reels mit 0–1 View waren meist Filmszenen (Kai/Marvel): Filmszenen und fremde Musik deshalb weiter immer aussortieren.

**Was wir daraus machen (gilt für alle)**
1. Erste Sekunde: Cold Open mit Reaktion oder stärkstem Satz (siehe unten). Nie ruhig anfangen.
2. Ende direkt nach Pointe/Reaktion, kein Auslaufen, damit der Clip loopt.
3. „Würde man den einem Freund schicken?“ ist die wichtigste Auswahlfrage (Shares/Sends).
4. Eigene Zutat bei JEDEM Clip: Text oben mit echter Einordnung dieses Moments + Endfrage. Ein Clip ohne Veredelung wird nie gepostet (buffer_posten.py hält ihn seit 23.12. automatisch zurück).
5. Kein Clip doppelt auf derselben Plattform, keine Wasserzeichen anderer Apps.
6. Frische Momente zuerst, regelmäßig posten (feste Uhrzeiten beibehalten).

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

## Speed-Clips mit wenig Twitch-Aufrufen: Minus-Punkt (Levin 26.12.2026: „mach alles“)
Die 3 Speed-Shorts hatten im Schnitt 1.171 Views und 44,7 % hängen geblieben (Schuh 1.233, $250K 1.322, Dele Alli 958; Twitch-Aufrufe 244 und 170), Jynxzi-Shorts im Schnitt 2.500 Views und 50,7 %. Deshalb:
- Hat ein IShowSpeed-Clip unter 300 Twitch-Aufrufen (views_twitch in arbeit/stand.json; fehlt der Wert, z. B. bei Tonspur-Clips, zählt er als unter 300), gibt es bei Prüfer-Noten −0,5 auf die Gesamtnote, nur für die Reihenfolge (nicht unter 0).
- Er wird also nur genommen, wenn kein gleich guter Kai- oder Jynxzi-Clip da ist. Ein klar besserer Speed-Clip schlägt weiter einen schwachen Kai/Jynxzi-Clip.
- Plus-Punkt (Promi) und Minus-Punkt (Speed unter 300) können zusammenkommen und heben sich dann auf.

## Prüfpunkt Reaktion (Levin 21.12.2026: „das ist auch gut“)
Die Prüfer im 12-Uhr-Task geben zusätzlich eine sechste Note: **Reaktion** = Gibt es in den ersten 2 Sekunden (inklusive Cold Open) eine sichtbare, echte Reaktion (Lachen, Schreien, Schock, große Geste, Gesichtsausdruck)? Grund: Die besten Shorts hatten alle sofort eine (Jynxzi Ketchup-Chips 2.612, Kai Mackie-Memes 2.145). Der ruhige Talk-Clip vom 20.12. kam nicht über 7. Beim Cold Open lieber die Reaktion zeigen als einen ruhigen Satz.

## Prüfpunkt „ohne Vorwissen verständlich“ strenger (Levin 22.12.2026: „mach bitte alles davon“)
Die Prüfer im 12-Uhr-Task geben diese Note schon. Ab jetzt zählt sie stärker. Grund: Die 2 Shorts mit dem niedrigsten „Hängen geblieben“ waren leise Momente, die man nur mit Vorwissen versteht: Kai PC-Klick (1.275 Views, 38,7 %) und Speed mit dem Schuh (1.233 Views, 40,1 %). Die besten 3 versteht man sofort: Jynxzi isst zum ersten Mal Ketchup (4.593 Views, 50,4 %), Kai zeigt Anthony Mackie seine Memes (2.170, 53,9 %), GTA-6-Crash (1.863, 47,3 %).
- Test: Kann man den Clip in einem Satz erklären, ohne den Streamer zu kennen („wer macht was mit welchem Ding“)? Wenn nicht: höchstens 6 Punkte für „verständlich“.
- Leise Momente (Schweigen, kleine Geste, Rührung ohne Worte) und Insider (Chat-Witze, Leute, die man kennen muss) zählen nicht als verständlich.
- Liegt „verständlich“ im Durchschnitt der 3 Prüfer unter 7, kann der Clip nicht über 9 kommen (dann zählt er höchstens als 9,0).

## Text in der Mitte und wechselnder Look (Levin 23.12.2026: A und B „das machen und nicht C“)
Grund: YouTube (seit 1.10.2026) und Instagram geben Clip-Konten ohne eigene Zutat weniger Reichweite; Vorlagen-Bearbeitung in Masse zählt nicht. Eigene Geschichte zählt.
- **Feld `mitte` (gilt für ALLE Einträge in buffer_plan.json, YouTube, Instagram und TikTok, auch wenn ein Aufgaben-Text das Feld nicht nennt):** ein zweiter kurzer englischer Text, höchstens 50 Zeichen, keine Emojis. Er erzählt die Geschichte weiter: was gerade passiert oder warum es besonders ist, z. B. „He's never tried ketchup in his life…“ oder „First guy to find him gets $250K“. Nur Fakten aus Transkript, twitch_titel und Standbildern, nichts erfinden. Er darf die Pointe NICHT verraten und nicht dasselbe sagen wie „oben“. veredeln.py zeigt ihn ca. 2,8 s lang in der Mitte des Clips im unteren Drittel.
- **Look:** veredeln.py wählt pro Clip automatisch einen von 6 Text-Stilen (weiß, gelb, hellblau mit Rand; weiß auf dunkler, schwarz auf heller, weiß auf roter Fläche) und eine von 4 Höhen für den oberen Text. Dafür ist nichts zu tun.
- Untertitel, Musik und Soundeffekte bleiben verboten. Der Text in der Mitte ist KEIN Untertitel: kein Mitschreiben des Gesagten, sondern eigene Einordnung.

## Länge für Wiederholung und Meinungs-Fragen am Ende (Levin 24.12.2026: „dann bau beides ein“)
Grund (Reichweiten-Auswertung 23.12.): Nur der Ketchup-Short wird im Schnitt mehr als einmal geschaut (108 % angeschaut) und nur er wächst nach 3 Tagen weiter (+3.057 Views). Alle Shorts haben 0 Shares und höchstens 1 Kommentar.
- **Länge YouTube (12-Uhr-Clip):** Ziel 15–20 s. Ist der Clip länger als 20 s, mit dem Feld `"schnitt": [start, ende]` auf 15–20 s kürzen: Anfang erst kurz vor der Handlung, Ende GENAU auf der Reaktion/Pointe (höchstens 0,3 s danach). Nie vor der Pointe enden, mindestens 12 s. Lässt sich ein Clip nicht sinnvoll unter 21 s kürzen (Geschichte braucht die Zeit), darf er länger bleiben. TikTok bleibt bei 15–22 s, Instagram ebenfalls 15–22 s bevorzugen.
- **Frage am Ende (`ende`):** Eine Frage, bei der man eine Meinung oder Seite wählen muss, damit Leute kommentieren. Gut: „Who was wrong here?“, „Would you have paid?“, „Real reaction or acting?“, „Rate this 1–10“, „Was he right?“, „Kai or Speed, who wins?“. Schlecht (zu allgemein, bisher 0 Kommentare): „What do you think?“, „Would you do this?“, „Who do you compare yourself to?“. Höchstens 45 Zeichen, nichts erfinden, passt genau zu diesem Moment.

## Krasse Momente statt random Momente (Levin 24.12.2026: „wir müssen mehr so wirklich krasse Sachen einfangen und nicht immer so random Sachen“)
- **Krass-Test für jeden Kandidaten (12-Uhr-Clip, Instagram, TikTok):** Den Moment in einem Satz beschreiben: „<Streamer> …“. Würde man das einem Freund mit „Alter, guck dir das an“ erzählen? Ja: etwas Unerwartetes oder Extremes passiert, z. B. Schock, Schrei, Riesen-Fail, unglaublicher Sieg, Chaos, bekannter Gast überrascht, viel Geld, Streit, ein Satz, über den alle reden. Nein: Smalltalk, Chat vorlesen, ruhiges Spielen, Warten, unklare Situation, Insider ohne Auflösung. **Nur Clips nehmen, die den Krass-Test bestehen.** Lieber einen Instagram-/TikTok-Termin frei lassen als einen random Clip posten. Beim 12-Uhr-Clip gilt weiter: Levin bekommt jeden Tag einen Clip (dann den krassesten der geprüften).
- Ruhig ist nicht automatisch schlecht: Ein überraschender Fakt kann krass sein, ohne dass jemand schreit (Ketchup-Clip, bester Short). Entscheidend ist, ob etwas Unerwartetes passiert.
- **Feld `krass` in arbeit/stand.json (seit 24.12.):** Der Clipper bewertet jeden Top-Clip 0–100 nach Lautstärke-Ausschlag (Schrei, Lachen, Schock), Reaktions-Wörtern im Transkript („no way“, „what the“, „oh my god“ …) und Signalen im Twitch-Titel. Die Punkte für die Auswahl sind jetzt halb Twitch-Aufrufe, halb krass. `krass` ist ein Hinweis zum Sortieren, kein Urteil: Kandidaten mit hohem `krass` und hohen views_twitch zuerst anschauen, aber immer selbst mit dem Krass-Test prüfen.
- Die Prüfer-Note „Teilen“ heißt genau das: Würde man ihn einem Freund schicken, weil etwas Krasses passiert?

## Tonspur-Suche in neuen Streams (Levin 24.12.2026: „du kannst auch weiterhin die Tonspur runterladen und selbst gucken, wenn du nix Gutes findest, so wenn du nix über 65 Punkte findest“)
- Hat nach den Top-Clip-Durchgängen kein Clip mindestens 65 Krass-Punkte (Feld `krass`), sucht der Clipper selbst: Er lädt die Tonspur der neuesten Streams (nur Streams der letzten 3 Tage, höchstens 2 Streams, bis zu 8 Clips) und schneidet die stärksten Momente. Diese Clips haben in arbeit/stand.json `"quelle_art": "tonspur"`.
- **Tonspur-Clips sind erlaubt** und dürfen für YouTube, Instagram und TikTok genommen werden, auch wenn ein Aufgaben-Text noch „nur Clips aus Top-Clip-Läufen“ sagt (diese Regel gilt seit 24.12. davor). Sie müssen genauso den Krass-Test, alle Layout-Regeln und alle anderen Regeln bestehen. Alte VODs (älter als 3 Tage) bleiben verboten.
- Bei der Auswahl gilt: Ein Top-Clip mit vielen Twitch-Aufrufen ist meist sicherer als ein Tonspur-Clip; Tonspur-Clips nur nehmen, wenn sie wirklich krass sind.

## Hashtags (neu 26.12.2026, Levin: „guck mal, was für # gut für den Algo sind“)
Studien 2026: TikTok-Posts mit Hashtags erreichten ca. 11 % mehr Leute als Posts desselben Kontos ohne (Buffer, 9,5 Mio. Posts). Hashtags verteilen nicht selbst, sie sagen dem Algorithmus und der Suche, worum es geht. #fyp, #foryou, #viral, #trending bringen laut den meisten Auswertungen nichts.
- **Mischung pro Clip (TikTok 4–5, Instagram höchstens 5):** 1) Streamer (#kaicenat, #ishowspeed, #jynxzi), 2) Spiel oder Thema (#gta6, #fortnite, #nfl, #chess, #eafc), 3) bekannter Gast, wenn im Clip (#anthonymackie, #ronaldo, #hikaru), 4) Nische (#twitchclips oder #streamer), 5) bei Instagram #reels.
- **Nie:** #fyp, #foryou, #viral, #trending, #funny, Marken- oder Sponsoren-Hashtags (z. B. #drsquatch), Fantasie-Hashtags. titel_check.py löscht diese seit 26.12. automatisch.
- Wörter im ersten Satz der Beschreibung zählen für die Suche mindestens so viel wie Hashtags: Streamer-Name, Spiel und Gast immer auch als normales Wort schreiben.

## Was erfolgreiche Clip-Kanäle besser machen (Recherche 26.12.2026, Levin: „bei erfolgreichen Clips gucken, was die besser gemacht haben als wir, und das einbauen“)
Angeschaut: YouTube-Suche „kai cenat“ und „jynxzi“, 22.–26.12.2026. Die stärksten Shorts:
- „Kai Cenat Reacts To The Viral Duke Dennis Santa Clip! 🤣“ (Snickerly) 7,1 Mio., 14 s
- „Kai Cenat DESTROYED Agent's Gingerbread House! 😭💀“ (ClipMadeHim) 5,5 Mio., 16 s
- „Victoria Justice Had Kai Cenat CONFUSED About Ray! 😂🥀“ (ClipMadeHim) 3,7 Mio., 15 s
- „Duke Dennis Violated Kai Cenat & Agent! 👀🤣“ (Snickerly) 2,8 Mio., 17 s
- „Kai Cenat Almost Burnt Down His Entire Room! 😭“ (Zylok) 1,7 Mio., 21 s
- „Jynxzi PANICS When HiVise Almost Leaks His Phone Number 😭“ 244.000 nach 1 Tag
- „Jynxzi Explains to GothamChess Why Clash Royale Is Harder Than Chess! 💀😭“ 183.000 nach 11 h
Schwächer: lange Clips (40–46 s: 85.000–540.000) und ruhige Titel.

**Was wir daraus übernehmen (gilt ab 26.12. für Titel auf allen Plattformen, vor älteren Titel-Regeln):**
1. **Titel als Satz in Title Case mit Ausrufezeichen:** „Kai Cenat DESTROYED Agent's Gingerbread House!“ statt „…“. Jedes Hauptwort groß, Ende mit „!“ (Fragen nur, wenn es wirklich eine Frage ist).
2. **Genau EIN Kraft-Wort in GROSSBUCHSTABEN:** z. B. DESTROYED, PANICS, CONFUSED, ROASTED, VIOLATED, EXPOSED, LOSES IT, CAN'T BELIEVE. Nur wenn es zum Clip passt.
3. **1–2 Emojis am Titel-Ende:** 😭 💀 🤣 😂 👀 🔥 (passend zur Stimmung; 😭💀 bei lustig/krass). titel_check.py lässt höchstens 2 erlaubte Emojis am Ende stehen. Im eingebrannten Text im Video weiter KEINE Emojis (Schrift kann sie nicht).
4. **Zweiter Name rein:** Wer macht etwas mit dem Streamer? „Duke Dennis Violated Kai Cenat & Agent!“, „… to GothamChess …“, „Victoria Justice Had Kai Cenat CONFUSED …“. Bekannte Leute aus dem Clip immer nennen.
5. **Handlung statt Zustand:** Vergangenheit oder Präsens mit starkem Verb (Destroyed, Finds Out, Almost Burnt Down, Panics, Explains). Kein „watches“, „talks about“, „in silence“.
6. **Kurz:** Fast alle Hits 14–21 s. Unsere 15–20-s-Regel passt.
7. **Schnell und saisonal:** Die Hits waren 1–5 Tage alt und griffen das Thema der Woche auf (Weihnachten, Secret Santa). Frische Clips zum aktuellen Thema bevorzugen.
8. **Beschreibung:** Titel-Satz + wenige Hashtags (Streamer, Gast, Thema) reicht, so machen es die großen Kanäle auch.

## Dumme Aktionen (Levin 27.12.2026: „wenn die was Dummes machen, das geht eigentlich auch immer gut“)
- **Eigene Kategorie im Krass-Test:** Der Streamer macht etwas Dummes – Fail, peinlicher Fehler, dumme Entscheidung, etwas aus Versehen kaputt gemacht, offensichtliche Sache nicht gecheckt, Patzer im Spiel (z. B. Dame weggestellt), sich selbst reingelegt. Solche Momente bestehen den Krass-Test und kommen bei der Auswahl nach vorne, wenn die Dummheit in 1–2 Sekunden klar zu sehen ist und eine echte Reaktion folgt (er merkt es, lacht, rastet aus, Chat/Freunde lachen ihn aus).
- Beispiele aus den Daten: „Jynxzi Blundered His Queen in Chess… and Still Won 😭“, „Kai Cenat Almost Burnt Down His Entire Room! 😭“ (1,7 Mio.).
- **Cold Open:** bei dummen Aktionen den Moment der Erkenntnis oder die Reaktion vorne zeigen, die Aktion selbst bleibt im Clip.
- **Titel:** die Dummheit konkret benennen, mit Kraft-Wort: „Kai Cenat ACCIDENTALLY …!“, „Speed FORGOT …!“, „Jynxzi BLUNDERED …!“. Nicht gemein oder beleidigend formulieren, nur beschreiben, was passiert ist.
- **Frage am Ende:** passt gut als Meinungs-Frage, z. B. „Dumbest move of the year?“, „Would you have noticed?“.
- Der Clipper (auto.py) erkennt seit 27.12. auch Wörter wie „accidentally“, „why did I“, „my bad“, „I forgot“ im Gesagten und „fail/dumb/blunder“ im Twitch-Titel und gibt dafür Krass-Punkte.

## Kein #shorts mehr (Levin 27.12.2026: „#shorts, das meine ich“)
- YouTube-Titel: Satz + höchstens 2 Hashtags (Streamer + Gast/Thema), **kein #shorts**. Beschreibung: ebenfalls ohne #shorts. YouTube erkennt Shorts selbst am Format. Grund: Auswertung von 17.280 Shorts – ohne Hashtags im Titel ca. doppelt so viele Views im Mittel (29.743 vs. 14.247 mit #Shorts), nur beobachtet. Gilt vor allen älteren Regeln, die „#shorts am Ende“ sagen. titel_check.py entfernt #shorts seit 27.12. automatisch.

## Shorts länger am Leben halten (Recherche 27.12.2026, Levin: „dass der Short nicht nach der Zeit stirbt, sondern immer weiter läuft“)
Was bekannt ist: Seit Ende 2025 bevorzugt YouTube neue Shorts stark; Shorts älter als ca. 28–30 Tage bekommen deutlich weniger Ausspielung (Beobachtung von Analysten, von YouTube nicht offiziell bestätigt). Ein Short läuft nur dann Wochen weiter, wenn er die erste Hürde (ca. 70 % angeschaut statt weggewischt) schafft und YouTube ihn klar einem Thema zuordnen kann; dann kann er 3–6 Wochen weiter Views bekommen. Danach kommen Views vor allem noch über die Suche. Eigene Daten: Nur der Ketchup-Short (106 % angeschaut = Wiederholung) wächst nach Tagen weiter.
**Was wir daraus machen:**
1. **Wiederholung ist der Schlüssel:** Ende genau auf der Reaktion, 15–20 s (siehe oben). Nur Shorts, die mehrmals geschaut werden, bekommen den zweiten Schub.
2. **Klare Themen-Zuordnung:** Im Titel UND im ersten Satz der Beschreibung immer dieselben Suchwörter nutzen, die Leute wirklich eintippen: voller Streamer-Name („Kai Cenat“, „IShowSpeed“, „Jynxzi“), Name des Gastes, Spiel oder Ereignis („GTA 6“, „Fortnite“, „Streamer University“). Keine Insider-Wörter, die niemand sucht.
3. **Zeitlos vor saisonal:** Weihnachts- oder Tagesthemen-Clips laufen nur kurz. Für Langlebigkeit lieber zeitlose Momente (dumme Aktionen, Reaktionen, Promi-Begegnungen, „first time“). Saisonale Clips nur, wenn sie wirklich krass sind, und dann sofort posten.
4. **Ähnliches Video verknüpfen:** In der Push-Nachricht des 12-Uhr-Clips zusätzlich eine Zeile „Verknüpftes Video: <Titel>“ mit dem passendsten älteren FastClips-Short (gleicher Streamer oder gleiches Thema, möglichst einer mit vielen Views, z. B. Ketchup). Levin wählt ihn beim Hochladen in der YouTube-App unter „Ähnliches Video“ aus. So schickt der neue Short Zuschauer zu einem alten weiter.
5. **Beschreibungs-Satz als Suchsatz:** z. B. „Kai Cenat destroys Agent's gingerbread house on stream during AMP Christmas.“ statt „He did it again.“

## Große Recherche 28.12.2026 (5 Agenten; gilt vor älteren Angaben)
**Eigene Zuschauer-Kurven (13 Shorts, Windsor):** Alle Shorts sind von 0 bis 4 s fast flach. Zwischen 4 und 8 s verlieren sie 22–54 %, das ist bei jedem Short die größte Lücke. Bei Clips mit Cold Open wischen viele genau dort weg, wo der Clip nach dem Teaser neu startet. Am besten laufen Ketchup und PS5 Pro (je ~18 s, offene Frage bis zum Ende; PS5 endet bei 104 % = Wiederholung). Am schlechtesten: Mackie (30 s) und Schuh. Alle Shorts sterben nach 2–3 Tagen.
**Umgesetzt im Code (veredeln.py):** COLD_MAX 3,5 → 2,2 s (auch geplante Cold Opens werden gekürzt). Der Text in der Mitte kommt jetzt bei 4,2 s direkt nach dem oberen Text, nicht mehr bei 45 %.
**Regeln ab jetzt:**
1. **Länge 15–19 s.** Nie über 22 s, außer die Pointe braucht es wirklich. Die beiden ~30-s-Clips haben die schlechtesten Werte.
2. **Cold Open höchstens 2 s:** nur die Reaktion (Schrei, Lachen, Schock), kein ganzer Satz. Danach soll der Clip schon mitten in der Handlung starten, nicht mit einem ruhigen Satz. Mindestens 1,0–1,8 s vor dem Höhepunkt einsteigen.
3. **Zweiter Schlag bei ca. 5 s:** Der schnitt soll so liegen, dass bei 4–8 s etwas Neues passiert (eine neue Info, eine Reaktion, eine Wendung). Ruhige Stellen von 3 bis 6 s wegschneiden.
4. **Ende:** 0,3–0,8 s nach der letzten Reaktion schneiden. Kein Auslaufen, kein Erzählen danach, kein Chat-Vorlesen. Ein letztes Bild, das zum ersten passt (Wiederholung), ist ein Plus.
5. **Texte müssen eine eigene Meinung oder Geschichte bringen, nicht nur beschreiben** (YouTube ab 1.10.2026, Instagram-Originalitätsregeln: Text zählt als eigene Zutat, wenn er „mehr tut, als die Szene zu beschreiben“). Also nicht „Jynxzi eats ketchup“, sondern „He's 25 and never tried ketchup?!“. oben = Neugier-Frage, mitte = Wendung oder Einordnung („This is his 3rd try today“), ende = Meinungsfrage. Kurz: 3–7 Wörter oben.
6. **Was am meisten Views bringt (Top-Kanäle, 5–29 Mio. Views, Nov/Dez 2026):** ein zweiter bekannter Name im Clip (Promi wie RDJ, Snoop, John Cena oder ein Stammgast wie Agent, Fanum, Rakai), große Event-Streams (Weihnachten, GTA 6), Freundes-Drama und Streiche, überraschende Fähigkeiten, dumme Aktionen. Schnell posten: höchstens 1–3 Tage nach dem Stream. Ranglisten wie „Funniest Moments“ und Zusammenschnitte laufen schlecht.
7. **Titel der Top-Kanäle:** „Kai Cenat CAUGHT Santa With the GIFTS! 😂🎅“, also Name + Kraft-Verb in GROSSBUCHSTABEN + genaues Ding oder Person + ! + 1–2 Emojis, bis ca. 60 Zeichen. (Ob die Hashtags ganz aus dem Titel in die Beschreibung wandern, entscheidet Levin.)
Quellen: TeamYouTube 1.10.2026 (Originalität), OverseerOS (2 Shorts/Tag: Median 2,58× Views gesamt, 1,29× pro Short; Shorts unter 1.000 Views wachsen später kaum), Virlo (unter 15 s bei kleinen Kanälen 1,66×), Instagram Original-Content-Guidelines, TikTok-Community-Richtlinien (keine fremden Wasserzeichen, kreative Bearbeitung nötig), Jenny Hoyos (1 s am Ende gekürzt → Bindung 83 → 88 %).

## Keine Hashtags im YouTube-Titel (Levin 28.12.2026: „dann mach beides“; gilt vor allen älteren Angaben, auch vor dem Aufgaben-Text)
YouTube-Titel = nur der Satz mit Emojis, KEINE Hashtags (auch nicht Streamer-Name als Hashtag). Alle Hashtags (Streamer, Gast/Thema, höchstens 5, kein #shorts) stehen in der letzten Zeile der Beschreibung. titel_check.py verschiebt Hashtags aus dem Titel automatisch in die Beschreibung. Grund: Die großen Clip-Kanäle (5–29 Mio. Views) haben fast nie Hashtags im Titel; Studie: Titel ohne Hashtags ca. doppelt so viele Views. Der Streamer-Name steht ja schon ausgeschrieben im Satz.

## Ältere Clips erlaubt (Levin 28.12.2026: „du kannst auch aus alten Streams Clips nehmen“; ersetzt „nur neue Twitch-Top-Clips, nie alte VOD-Clips“)
Grund: Über die Feiertage gibt es kaum neue Clips (Kai kein Stream seit 3 Tagen, Speed fast nur auf YouTube, bester Krass-Wert heute 48). Jetzt gilt:
- Gibt es pro Kanal weniger als 8 neue Top-Clips (7 Tage), kommen die besten noch nicht benutzten Top-Clips der letzten 30 Tage dazu (Feld „alt“: true). Sie brauchen 3-mal so viele Twitch-Aufrufe wie neue Clips, damit nur wirklich starke Momente reinkommen.
- Die Tonspur-Suche (wenn kein Clip mind. 65 Krass-Punkte hat) schaut jetzt in die letzten 8 Streams der letzten 21 Tage statt nur 3 Tage.
- Für den 12-Uhr-Clip zählt weiter: der krasseste Moment gewinnt, egal wie alt. Ältere Clips sind erlaubt, aber kein Thema, das schon vorbei ist und ohne Vorwissen keinen Sinn mehr ergibt (z. B. „morgen kommt …“). Ein Moment, den FastClips schon gepostet hat, nie doppelt.

## Alte Streams immer mitnehmen (Levin 29.12.2026: „dann nimm alte Streams“; gilt vor „Ältere Clips erlaubt“ vom 28.12.)
Grund: Die neuen Clips über die Feiertage hatten nur 700–2.700 Twitch-Aufrufe; am 29.12. kam kein Clip über Prüfer-Note 6,5.
- Der Clipper (auto.py) nimmt jetzt bei JEDEM Lauf zusätzlich die besten noch nicht benutzten Top-Clips der letzten 30 Tage UND die meistgesehenen Clips aller Zeiten (Twitch „all“), je höchstens 10 pro Kanal, mit mindestens 3-mal so vielen Aufrufen wie neue Clips (Feld „alt“: true). Vorher nur 30 Tage und nur, wenn es weniger als 8 neue Clips gab.
- Reihenfolge: frische Clips (24 h) zuerst, danach alle anderen nach Twitch-Aufrufen.
- Für den 12-Uhr-Clip zählen alte Clips genauso wie neue; „zeit jünger als 5 Tage“ im Aufgaben-Text gilt nur für den Zeitpunkt, an dem der Clip geschnitten wurde, nicht für das Alter des Streams. Weiter verboten: ein Moment, den FastClips schon gepostet hat, und Themen, die ohne Vorwissen keinen Sinn mehr ergeben.

## Was alle Top-Clips gemeinsam haben (Auswertung 31.12.2026: Twitch-Top-Clips der letzten 30 Tage von Kai, Speed und Jynxzi; dazu YouTube-Shorts mit 5–29 Mio. Views)
Beispiele: Kai „Robert Downey Jr accidentally ends Kai's stream“ (298K), „Kevin Feige pulls up“, „Kai asked Anthony Mackie his favorite meme“, „kai got scared“. Speed: „speed is traumatized“ (GTA-6-Ende, 49K), „speed mimicks a fan“, „street fight“, „guy cries to speed“, „crashes out on Cole Palmer“. Jynxzi: „Jynxzi's vape got caught“ (57K), „hikaru blundermura“, „PARDON???“, „chess rage clip“, „oops“, „thats my what???“.
**Die 5 Muster (fast jeder Top-Clip hat mindestens 2 davon):**
1. **Etwas geht schief:** ein Unfall, er wird erwischt, ein Patzer, ein Fail („accidentally“, „caught“, „blunder“, „oops“, „died“).
2. **Eine zweite Person macht den Moment:** ein Promi (RDJ, Mackie, Hikaru), ein Stammgast (Agent, Fanum, Jamal) oder ein Fan bzw. Fremder (Speed IRL). Allein vor der Kamera reden läuft selten.
3. **Eine starke Gefühls-Reaktion:** Schreck, Ausraster, Schock, ungläubiges „PARDON???“ oder „no way“. Man sieht sie im Gesicht.
4. **Ein großes Ereignis:** Marvel-Stream, GTA-6-Ende, Weihnachten. Dort häufen sich die Top-Clips.
5. **Ohne Vorwissen in 1 Sekunde verständlich:** Die Twitch-Titel der Zuschauer sind oft nur 1–3 Wörter. Der Moment erklärt sich selbst.
**Was nicht läuft:** ruhiges Erzählen, Meinungen, „Weisheiten“, Ranglisten, Momente, die man nur mit Hintergrundwissen versteht.
**Umgesetzt:** auto.py vergibt +12 Krass-Punkte, wenn ein Promi, Stammgast, Fan oder großes Ereignis im Titel oder im Gesagten vorkommt (PROMI_WOERTER). Neue Signalwörter in KRASS_TITEL (scared, died, crash, traumatized, pardon, ???, rage, cries, panic, exposed, roast …).
**Für die Auswahl des 12-Uhr-Clips:** Kandidaten mit Muster 1 + 2 + 3 zuerst. Ein Clip ohne Muster 1, 2 oder 3 ist kein 12-Uhr-Clip, auch wenn er viele Twitch-Aufrufe hat. Im Titel das Muster nennen: „Kai Cenat ACCIDENTALLY …“, „Jynxzi Gets CAUGHT …“, „Speed PANICS When a Fan …“.

## Die meistgesehenen Kai-Shorts aller Zeiten (YouTube, nach Aufrufen sortiert, gesehen 31.12.2026)
Top 25 haben 44–302 Mio. Views, z. B. „Kai Cenat Got PAYBACK The Helmet Game AGAIN! 😭💀“ (302 Mio., 40 s), „Kai Cenat Controls His Moving Bed With His Voice! 🔥😂“ (132 Mio., 20 s), „Kai Cenat Forgot Tota's From Brazil 😳🔥“ (130 Mio., 25 s), „Speed tried to get KaiCenat permanently banned🤣“ (122 Mio.), „Kai Cenat Leaks iShowSpeed's Number After He Leaked KSI's! 😱😂“ (111 Mio.), „Kai Cenat Gets Forced To Take Care Of A Baby On Stream 😂“ (109 Mio.), „Kai Cenat Put On Nike Tech For Ice Spice😂“ (67 Mio., 15 s), „Kai Cenat WOKE UP to Lil Uzi Vert 😭💀“ (65 Mio.).
**Was sie gemeinsam haben (zusätzlich zu den 5 Mustern oben):**
- **Streiche und Rache unter Freunden** sind die größte Gruppe: Speed trollt Kai, Kai rächt sich, Fanum erwischt Kai. Kai + Speed zusammen ist das stärkste Duo.
- **Überraschung durch einen Promi:** Ein Geschenk (Drake, Marshmello) oder ein Promi steht plötzlich da (Lil Uzi Vert).
- **Challenge oder etwas zum ersten Mal probieren** mit echter Reaktion (One Chip Challenge, KFC, Sprung wie Speed).
- **Eine verrückte Lage oder ein verrücktes Ding:** ein Baby auf dem Stream, ein Bett, das auf die Stimme hört, ein Iron-Man-Anzug.
- **Peinliche Momente:** etwas vergessen oder erwischt werden.
- Länge meist 15–40 s, Titel immer „Name + was passiert + Emojis“, fast nie Hashtags im Titel.
**Umgesetzt:** neue Signalwörter in KRASS_TITEL (prank, troll, payback, revenge, challenge, tries, gift, surprise, woke up, baby, leak, banned, catches, lacking, regret, forced).
**Ehrlich:** TikTok und Instagram zeigen ohne Anmeldung keine Suche nach Aufrufen, dort wurde nichts ausgewertet. Die meisten dieser YouTube-Shorts sind 1–3 Jahre alt; die Muster passen aber zu den Top-Clips der letzten 30 Tage.
**31.12. umgebaut (Levin: „bau es um, dass wir auch solche Clips bekommen“):** Der Clipper lädt jetzt zuerst die Twitch-Clips, deren Titel nach einem Top-Muster klingt (Funktion muster() in auto.py: Streich, Rache, Promi, Fail, Schreck, Challenge, erwischt …). Ihre Aufrufe zählen beim Sortieren doppelt (MUSTER_FAKTOR = 2), und sie bleiben schon ab 5 % statt 10 % der Aufrufe des besten Clips drin. Beim Bewerten gibt es danach zusätzlich +12 Krass-Punkte für Promi/Ereignis. Für den 12-Uhr-Clip: Kandidaten mit Muster zuerst prüfen.

## Gute TikTok/Instagram-Clips auch auf YouTube (Levin 31.12.2026: „ein Kai-Clip war auch gut auf TikTok, wieso kam der nicht auf YT?“)
Fehler bisher: Die Abend-Routine plant die besten Clips für TikTok/Instagram ein; die 12-Uhr-Aufgabe hat diese Clips danach nicht mehr geprüft (Beispiel: kaicenat 67 „Kai Cenat FINALLY Beats Malenia After 431 Deaths!“, TikTok 29.12., kam nie in die Prüfer-Runde).
Ab jetzt: Clips, die schon auf TikTok oder Instagram eingeplant oder gepostet sind, sind für den 12-Uhr-YouTube-Clip ausdrücklich ERLAUBT (gleiche Regeln wie alle anderen: nicht in youtube_gepostet.json, nicht aussortiert). Sie kommen zuerst in die Prüfer-Runde, wenn Levin sagt, dass sie auf TikTok/Instagram gut liefen, oder wenn Zahlen von dort vorliegen. Die Grenze „zeit jünger als 5 Tage“ gilt für sie mit 7 Tagen.

## Anzeigebild für jeden YouTube-Short (Levin 01.01.2027: „guck dir die Anzeigebilder an, wie ich das besser hinkriege“; PFLICHT für den 12-Uhr-Clip)
Bisher hat YouTube zufällige Standbilder genommen (manchmal die Frage vom Ende, halbe Gesichter). Seit 23.11.2026 kann jeder Kanal in der YouTube-Studio-App ein eigenes Anzeigebild hochladen (Short öffnen → Stift → Thumbnail → Hochladen). Es erscheint auf der Kanalseite, in der Suche und in Shorts-Reihen, nicht im Wisch-Feed.
So geht's: Nach dem Veredeln `python anzeigebild.py "<fertiger Clip>.mp4" "FastClips <Datum> <Streamer> Anzeigebild.jpg" "<1-3 WÖRTER>"` ausführen. Das Skript nimmt das Bild mit der stärksten Reaktion (lautester Moment) und setzt die Wörter groß, weiß mit schwarzer Kontur, über oder unter das Gesicht. Bild ansehen (Read): Gesicht gut zu sehen, Text verdeckt nicht die Augen, Reaktion sichtbar. Sonst mit einer anderen Sekunde als 4. Wert neu bauen.
Wörter: 1–3 Wörter, das Neugier-Stichwort, nicht der Titel wiederholt (z. B. „NEVER TRIED KETCHUP“, „RDJ ENDED IT“, „431 DEATHS“). Englisch, keine Emojis.
Das Bild zusammen mit dem Clip per SendUserFile schicken (caption „Anzeigebild für heute“). In der Push-Nachricht eine Zeile: „Anzeigebild: in der Studio-App beim Short auf den Stift → Thumbnail → Hochladen.“

## 10-Agenten-Prüfung 01.01.2027 (Levin: „guck alles Mögliche durch, wie man ihn verbessern kann“; gilt vor älteren Angaben)
**Im Code umgesetzt:** Grenze für Top-Clips nur aus neuen Clips (Allzeit-Clips verdrängten die Woche); kein Ton ≠ 55 Krass-Punkte; Download-Hänger bricht nicht mehr den Kanal ab; heikle Wörter nur als ganze Wörter; Wortzeiten über Schnitte korrekt; Top-Clips ab 5.000 Aufrufen nie mehr wegen „endet mitten im Satz“ raus, ab 20.000 nicht wegen „Gesicht unter 60 %“; Ton 48 kHz statt 96 kHz, weiches Ende (0,25 s); oberer Text über der Stirn bzw. unter dem Gesicht statt auf den Augen; Text in der Mitte bei y=1200 (vorher in der YouTube-Leiste); kein Punch-in-Zoom mehr (Trennlinie sprang); Cold Open macht Clips nie länger als 32 s; Buffer: immer neuester Stand, Titelbild auf TikTok/IG nach dem Cold Open.
**Texte (Audit aller Einträge 18.12.–01.01.):**
1. **Emojis abwechseln:** 😭 stand in 24 von 27 Titeln. Dasselbe Emoji höchstens in 2 von 5 Titeln hintereinander; nach Stimmung wählen: 😳 Schock, 💀 Fail/Blamage, 🤯 Glück/Unglaublich, 👀 Spannung, 😂 lustig, 🔥 Skill.
2. **Kein Spoiler:** Verben, die das Ergebnis verraten (BEATS, WINS, FINALLY, „Gets an ACE“, „Lands on Black“), nur bei Fail/Blamage. Bei Sieg/Glück lieber die Lage nennen („Jynxzi's FIRST Day Of Valorant Goes Crazy! 👀“, „Kai Cenat's 431st Try Against Malenia! 😳“).
3. **mitte:** nie „Watch…/Look…/Listen…“. mitte bringt eine Info, die man NICHT im Bild sieht (Vorgeschichte, Zahl, was auf dem Spiel steht) und verrät das Ende nicht.
4. **ende:** immer zwei benannte Seiten („Junko or Jynxzi: who's to blame?“, „Real reaction or acting?“, „Was Speed wrong here?“). Keine offenen W-Fragen („How tall…?“, „What would you do…?“), keine mit klarer Antwort. Dieselbe Frage-Schablone höchstens 1× in 7 Tagen.
5. **oben:** höchstens jeder 3. Text mit „...“; Neugier-Frage statt Beschreibung.
6. **Ein Clip = eine Geschichte:** Titel-Idee und ende-Frage auf YouTube, TikTok und Instagram gleich; nur Emojis und Hashtags dürfen sich unterscheiden.
7. Den Namen der zweiten Person nennen, wenn er bekannt ist (nicht nur als Hashtag). Die Regel vom 23.12. „keine Emojis, höchstens ein CAPS-Wort“ ist ERSETZT durch den Abschnitt „Erfolgreiche Clip-Kanäle“ (26.12.).
**Cold Open:** lieber die REAKTION 0,5–1 s vor dem lautesten Moment als das Ergebnis selbst (z. B. nicht das „ACE“-Banner oder den Endstand zeigen). Der Cold Open darf die Pointe nicht verraten.
**Was bei Speed und Jynxzi am meisten läuft (Top-Shorts all-time und Nov/Dez 2026):** Speed: Begegnung mit Promi oder Frau (Ronaldo 356 Mio., K-Pop-Star Minnie 11 Mio. in 5 Tagen), körperliche Challenge/Wettkampf, fremde Länder und Fremde, Peinliches (einschlafen, Ex). Jynxzi: R6-Skill- oder Troll-Payoff („Smartest Jynxzi Moment“ 45 Mio.), Reaktion auf jemanden, der besser ist oder ihn trollt, Schach mit Hikaru/Gotham, absurde Fan-/Chat-Sachen. Reine Dauer-Rage ohne Ereignis läuft kaum. Titel-Formeln dort: Zitat aus dem Clip („There is no way... AHHHHH 😭“), „Name + Verb + Überraschung“ („Realizes X Is Sitting Next To Him“), Superlativ („Smartest/Best … Of The Year“).
**Prüfer:** (a) Jede Prüfer-Runde speichert die Teilnoten im buffer_plan-Eintrag als Feld "pruefer_teil": {"anfang":…, "reaktion":…, "ende":…, "bild":…, "verstaendlich":…, "teilen":…} (Durchschnitt der 3 Prüfer), sonst kann man später nicht sehen, welche Note wirklich zählt. (b) Zusätzlicher Prüfpunkt „Wiederholung: passt das letzte Bild zum ersten, endet der Clip genau auf der Pointe?“ (die Shorts mit ≥98 % angeschaut laufen am besten). (c) Notenskala spreizen: 6 = normal, 8 = würde ich selbst teilen, 9+ nur wenn Reaktion ≥9 und Wiederholung ≥8. (d) Prüffrage: „Versteht ein Fremder den Witz aus Gesicht und einem Satz in 3 Sekunden?“
**12-Uhr-Aufgabe:** Clip-Läufe dauern bis zu 4 Stunden (Tonspur-Suche). Nach einem Neustart bis zu 120 Minuten warten statt 60.

## Zweite 10-Agenten-Prüfung 01.01.2027 (gilt vor älteren Angaben)
**Erste Sekunde ohne Ton:** Viele schauen stumm. oben höchstens 6 Wörter und 2 Zeilen, ab Bild 0 sichtbar. Der Cold Open soll auf einem scharfen Bild mit sichtbarer Reaktion beginnen (Augen offen, Gesicht zu sehen), nicht auf einem verwischten Übergang. Clips, bei denen unten nur Anzeigetafel/Menü läuft, sind schwächer: dann muss das Gesicht die Geschichte erzählen.
**Ende für Wiederholung:** Die Shorts mit >98 % angeschaut enden direkt hinter einem Wort: bis zur letzten halben Sekunde wird geredet/reagiert, dann hart Schluss (kein Auslaufen, kein abgeschnittener Laut). Bei der Planung von schnitt das Ende 0,04–0,12 s nach dem letzten Wortende setzen (woerter_clip), nie mitten im Wort. Länge 18–20 s ist bei unseren besten Shorts typisch.
**Suchwörter (YouTube-Autovervollständigung, Jan 2027):** Kai Cenat: funny moments, streamer university, and ishowspeed, gta 6, kevin hart druski, reacts, reggie, mafiathon 3, marvel marathon, rakai. IShowSpeed: world cup song, funny moments, gta 6, sleep stream, china, and kai cenat, ronaldo, rage, tour. Jynxzi: chess, chess hikaru, gothamchess, r6 clips, reacts to r6 clips, funny moments, clash royale, fan mail, caseoh, 1v1. Die erste Zeile der Beschreibung beginnt mit den passenden Suchwörtern und danach ein kurzer Satz, z. B. „Jynxzi chess vs Hikaru – Jynxzi loses it after the blunder.“
**Anzeigebild:** anzeigebild.py sucht jetzt selbst das Bild mit dem größten, schärfsten Gesicht unter den 5 lautesten Momenten und zoomt darauf; ohne Sekunden-Angabe aufrufen. Nur wenn das Bild schlecht ist (kein Gesicht, Text kollidiert), eine Sekunde als 4. Wert mitgeben.

## Nur frische Clips (Levin 01.01.2027: „mach das, was am besten ist“; ersetzt „Ältere Clips erlaubt“ vom 28./29.12.)
Agenten-Check: Bei 5 von 9 unserer Shorts hatten große Kanäle den Moment Wochen früher gepostet (Niko Bellic 205K vier Wochen vor uns, Dele Alli 60K, Roulette 36K). Bei frischen Momenten (Ghostface, KI-Weihnachtsbilder) waren wir unter den Ersten und lagen teils vorne. Große Kanäle posten innerhalb von 24 h.
Ab jetzt: nur Twitch-Top-Clips der letzten 24 h und 7 Tage (keine 30-Tage- oder Allzeit-Clips mehr); Tonspur-Suche nur in Streams der letzten 7 Tage. Für den 12-Uhr-Clip: Der Moment soll höchstens 1–3 Tage alt sein (Stream-Datum, nicht Download-Datum); frische Clips gehen vor, auch wenn ein älterer ein paar Punkte mehr hat.

## Für die Abend-Routine „Clips einplanen“ (19:24) und „Clipper-Verbesserungen“ (12:30) – Stand 01.01.2027, gilt vor dem Aufgaben-Text
- Länge: 15–19 s anstreben, nie über 22 s, außer die Pointe braucht es wirklich (der Aufgaben-Text sagt noch „15–30 s“ – veraltet).
- Jeder Eintrag bekommt auch „mitte“ (siehe Abschnitt „10-Agenten-Prüfung“: Info, die man nicht im Bild sieht, nie „Watch/Look/Listen“).
- Ein Clip = eine Geschichte: Titel-Idee und ende-Frage auf TikTok, Instagram und YouTube gleich; nur Emojis/Hashtags dürfen sich unterscheiden.
- ende-Fragen mit zwei benannten Seiten (die Beispiele im Aufgaben-Text wie „Would you have stopped for the cops?“ sind veraltet).
- Frische: Moment höchstens 1–3 Tage alt (Stream-Datum); ältere Clips nur, wenn sonst nichts Gutes da ist.
- 12:30: „nur neue Twitch-Top-Clips, kein VOD“ ist durch „Nur frische Clips“ (24 h / 7 Tage, Tonspur-Suche in Streams der letzten 7 Tage erlaubt) ersetzt. Beim Vergleich Prüfer-Note gegen Views auch „pruefer_teil“ (ab 02.01.) auswerten.
