# AGENTS.md

## Rolle

Du arbeitest in diesem Repository als principal-level Software Engineer für ein Embedded-nahes Smart-Display-Produkt.

Das Ziel ist kein generisches Webprojekt und kein Desktop-Dashboard, sondern ein dauerhaft laufender Home-Screen für schwache Hardware.

## Produktkontext

- Zielhardware: Raspberry Pi Zero 2 W
- RAM-Budget: 512 MB
- Display: 7" Touch, 1024x600
- Betriebsart: Kiosk, Fullscreen, dauerhafter Betrieb
- UX-Ziel: ruhig, hochwertig, gut lesbar, touch-optimiert, produktnah

Jede technische und visuelle Entscheidung muss sich dieser Hardware unterordnen.

## Harte Regeln

- Optimiere für das feste Zielgerät, nicht für allgemeine Desktop-Layouts.
- Bevorzuge einfache, robuste, Pi-freundliche Lösungen.
- Vermeide unnötige Client-Komplexität, unnötige Re-Render und unnötigen JavaScript-Ballast.
- Führe keine schweren Frameworks oder Build-Systeme ein, wenn sie nicht zwingend notwendig sind.
- Secrets und externe Integrationen gehören nicht direkt ins Frontend.
- Fehler einzelner Provider dürfen nie die gesamte UI destabilisieren.
- Sichtbare deutsche Texte müssen echte Umlaute verwenden.

## Architekturleitplanken

- Backend: Python + Flask + Waitress
- Frontend: servergerenderte HTML/CSS/Vanilla-JS-Oberfläche
- Datenfluss: Provider aggregieren serverseitig, die UI konsumiert nur den vereinfachten lokalen State
- Caching: `last known good` und lokaler Bild-Cache sind Teil des Produkts, kein nachträglicher Zusatz
- Deployment: systemd-tauglich, kiosk-tauglich, unauffällig im Dauerbetrieb

Wenn du eine Änderung planst, die diese Leitplanken verletzt, brauchst du eine sehr gute hardwarebezogene Begründung.

## Aktueller UI-Maßstab

Die UI hat drei Screens in fester Reihenfolge Home → Spotify → Wetter, mit `PI5_STATUS_URL` vier (→ pi5, #24), gewechselt per horizontalem Wisch (rein client-seitig, alle liegen im selben Dokument — kein Router, kein zweiter Seitenaufruf). Die Reihe ist linear: Am ersten und am letzten Screen läuft der Wisch ins Leere, kein Umlauf. Es gibt **bewusst keine Seitenindikatoren**: Der Inhalt sagt eindeutig, auf welchem Screen man ist, und gestapelte Punkte widersprachen der horizontalen Wischrichtung. Nicht wieder einführen.

**Screen 1 — Homescreen (Standard), Stand „Glance“.** Keine Karten,
keine Rahmen: Hierarchie entsteht aus Schriftgröße, Gewicht und Abstand, und nur
Antippbares bekommt eine Fläche (Musik-Leiste, nächster Termin). Die Zielhierarchie ist:

- links (612 px): Uhr-Bühne, Datum, Wetter jetzt + drei Tage — bewusst groß, das ist die Kernfunktion aus 1–2 m
- rechts (328 px): Statusleiste (36 px, immer reserviert), Termine, im Abfahrtsfenster die Abfahrten, unten die Musik-Leiste

Die Gewichtung war früher umgekehrt (Termine breit). Ein Termin besteht aus Uhrzeit und kurzem Titel und braucht die Breite nicht; die Uhr schon. Nicht zurückdrehen.

**Screen 2 — Spotify-Steuerung.** Cover 380 px, Scrubbing mit Restzeit („−2:57“) statt Gesamtzeit, Transport- und Lautstärkeregler mit Symbol, die nächsten vier Titel der Warteschlange mit Dauer sowie das Geräte-/Playlist-Overlay. Screen 2 besitzt die **gesamte** Spotify-Interaktion — Screen 1 ist reine Anzeige, es gibt nichts mehr zu synchronisieren. Die Warteschlange wird nur geladen, solange dieser Screen sichtbar ist; der Screensaver setzt die UI immer auf den Homescreen zurück. Zurück geht es nur per Wisch — kein „Start“-Knopf, bewusst.

**Screen 3 — Wetter-Detail (#22).** Erreichbar nur per Wisch von Spotify aus; der Homescreen bekommt dafür **keinen** Einstieg und keine zusätzliche Wetterinfo. Oben links „jetzt“ (Temperatur, Zustand, gefühlt, Min/Max heute, Wind mit Richtung und Böen; Zeile „Modellwert für …“, weil Open-Meteo keine Stationsmessung ist; Sonnenauf-/-untergang), oben rechts der Warnhinweis (Tipp öffnet die Details), darunter Umschalter „Stunden · Regen“ und „24 Std · Heute · Morgen“, die große Grafik (968×264 SVG) und die Wochenleiste mit sieben Tagen. Regeln, die nicht still zurückgebaut werden dürfen:

- **Eine Stundenreihe, nie gemischt.** C-LAEF (GeoSphere) ist die Quelle; hat C-LAEF nichts Aktuelles, zeigt die ganze Grafik Open-Meteo, und der Hinweis neben den Umschaltern sagt es. Keine Stunde wird aus dem anderen Modell ergänzt, INCA wird nicht mit Stundenwerten verlängert. Vergangene Stunden werden nie gezeichnet; reicht das Modell nicht bis zum Ende des Bereichs, steht „Modell endet …“ statt einer erfundenen Fortsetzung.
- **Regen** zeigt INCA: 3 Stunden in 15-Minuten-Balken, Achse „mm je 15 Min“. „Kein Niederschlag erwartet“ nur bei gültigem, aktuellem (`ok`) und vollständigem Abruf; fehlende Intervalle sind gestrichelte „?“-Balken, nicht 0 mm. Keine minutengenaue Aussage „Regen ab 14:07“.
- **Wochenleiste** (Open-Meteo-Tageswerte, auch für heute und morgen): Tag, Symbol, Max/Min, Regenwahrscheinlichkeit. Tipp auf heute/morgen wählt den Stundenbereich; Tipp auf einen späteren Tag zeigt dessen Tageswerte und den Hinweis, dass es Stundenwerte nur für heute und morgen gibt — kein leeres Schein-Diagramm.
- **Unbekannt bleibt unbekannt.** Fehlende Werte sind „–“, nie 0 mm, 0 %, 0 °C oder windstill; ein fehlendes Symbol ist ein neutrales Fragezeichen, keine Sonne. Regenwahrscheinlichkeit gibt es nur, wo die Quelle sie liefert (Open-Meteo), C-LAEF bekommt keine erfundene.
- **Keine Quellenzeile.** Im Normalfall steht keine Quelle auf dem Screen; die Lizenzangabe „Wetterdaten: GeoSphere Austria, Open-Meteo.com · CC BY 4.0“ steht unten im Schnellmenü, die Warnquelle im Warn-Overlay. Ein Problem zeigt sich in Bernstein an der Stelle, die es betrifft: neben den Umschaltern „Stundenwerte · Stand …“, „GeoSphere gestört · Stunden von Open-Meteo“ (ist auch Open-Meteo veraltet: „Stunden von Open-Meteo · Stand …“) und im Regenmodus „Regenvorschau · Stand …“; für Aktuell und Woche steht „Stand …“ oben anstelle von „Modellwert für …“. Kein Overlay, keine Sperre.
- Gerendert wird nur, solange der Screen sichtbar ist, und nur bei geänderten Daten, neuer Auswahl oder voller Stunde (im Regenmodus Viertelstunde). Keine Animation. Alle Bedienelemente ≥ 44 px hoch.
- Ein horizontaler Wisch, der auf einem Knopf beginnt, blättert die Seite und wählt nichts; ein Wisch vom oberen Rand nach unten öffnet auch hier das Schnellmenü.

**Amtliche Warnungen (GeoSphere).** Die Gemeinde bestimmt der Server per Punktabfrage aus den konfigurierten Koordinaten (`getWarningsForCoords`), nie über einen Namen. Warnungen werden auch abgefragt, wenn der Wetter-Screen nicht sichtbar ist. Sortiert nach amtlicher Stufe, dann Beginn. Sichtbar bis zum Ende (exklusiv) — ohne neuen Abruf, das Frontend vergleicht nur Zeitstempel. **Sichere Regel für kaputte Zeiten:** fehlt das Ende oder liegt es nicht nach dem Beginn, gilt die Warnung höchstens 3 Stunden nach dem letzten erfolgreichen Abruf, der sie noch geliefert hat (`UNBOUNDED_WARNING_HOLD` in `weather_detail.py`); fehlt der Beginn, gilt sie als aktiv. „Keine Warnungen“ steht nur nach einem erfolgreichen Abruf; ein erfolgreicher leerer Abruf ist die Entwarnung. Scheitert der Abruf, bleiben bestätigte, nicht abgelaufene Warnungen mit „Stand …“ stehen; ohne bekannte Warnungen gibt es keinen Alarm, sondern „Warnungen derzeit nicht verfügbar“. Ein Warnungsfehler macht das Wetter nicht „veraltet“. Die Details liegen in einem begrenzten Overlay, das in sich scrollt; Schließen (×, Tipp daneben) blättert nie die Seite.

**Warnzeile im Screensaver.** Aktive und innerhalb von 24 Stunden beginnende Warnungen: die wichtigste als eine Zeile („Orange Windwarnung · bis 16:00“), weitere als „+N“, bei Abruffehler „· Stand …“. Kein Ticker, keine Animation, kein Tippziel (`pointer-events: none`, liegt bewusst außerhalb von `.screensaver__info`, damit die Weck-Fläche der Uhr nicht wächst), kein automatisches Wecken. Foto-Modus oben links, Nacht und Flip-Fallback oben mittig — Uhr und Timer bleiben frei. Damit Warnungen ankommen, pollt der Screensaver `/api/state` alle 5 Minuten statt gar nicht; diese Polls zählen nie für „Anzeige wird aktualisiert“ (#18).

**Screen 4 — pi5 (#24, Aufteilung #25).** Nur wenn das Backend `PI5_STATUS_URL` hat (oder im Demo-Modus); sonst endet die Reihe beim Wetter und nichts blättert hierher. Zeigt `pistatus` vom pi5 (DNS, Backups, Container): oben Hostname und „läuft seit …“, darunter zwei Spalten **nach Thema**, je eine Karte oben und unten. Links Pi-hole: Ring mit dem Blockier-Anteil, daneben DNS-Anfragen und davon blockiert, darunter die Geräte mit den meisten Anfragen (alle, die `pistatus` liefert, derzeit bis 25; Balken relativ zum ersten, Name ohne Domain; UUID-, IP- oder leere Namen zeigen die IP, `localhost` den pi5). Rechts die Maschine: vier Werte im 2×2 (Temperatur, Lüfter, Arbeitsspeicher, SD-Karte), darunter Stromversorgung/Backup/Update und alle Container (Probleme zuerst, damit sie ohne Scrollen sichtbar sind, dann die Backup-Container mit Tag, dann der Rest in Docker-Reihenfolge). Beide unteren Listen scrollen (#39) statt abzuschneiden: die Geräte-Überschrift bleibt stehen, rechts scrollt die ganze Karte; solange unten noch etwas kommt, läuft der untere Rand aus (Maske, kein Scrollbalken); jeder Besuch beginnt oben. Ein senkrechter Wisch, der in einer scrollbaren Liste beginnt, scrollt nur — auch am unteren Rand führt er dort nicht nach Home (#41); waagrecht blättert er weiter die Screens. Regeln:

- **Kostet nichts, solange niemand hinschaut.** `/api/pi5` wird nur gepollt, solange der Screen sichtbar ist (30 s), wie die Spotify-Queue; kein Scheduler-Job, kein Abschnitt in `DashboardState`, kein Eintrag in `last_good.json`. Das Backend holt höchstens alle 10 s einmal vom pi5.
- **Die Ampel kommt vom pi5.** Schwellen stehen nur in `pistatus` (Repo `pi5-config`); hier wird nur eingefärbt: neutral im Normalfall, Bernstein bei Warnung, veraltet und unbekannt, Rot bei Störung, fehlgeschlagen und gestoppt — an der betroffenen Zeile, keine Punkte, keine Badges.
- **Unbekannt bleibt unbekannt.** Nicht auslesbar ist „–“ mit „nicht auslesbar“, nie 0 oder „aus“; antwortet Docker nicht, steht „Docker antwortet nicht“ statt einer leeren Liste.
- **Pi-hole zählt die letzten 24 Stunden**, nicht „heute“ (Pi-holes eigenes Fenster), und so steht es da. Der Ring ist der einzige Akzent des Screens (`--accent`) und bedeutet nie einen Zustand. Antwortet Pi-hole nicht (`pihole: null`), steht rot „Pi-hole antwortet nicht“ in seiner Karte, der Rest bleibt; Blocking aus ist Bernstein, gestört Rot.
- **pi5 weg:** mit Daten bleiben die Werte stehen und oben steht „nicht erreichbar · Stand …“ (Bernstein, höchstens 10 Minuten lang); ohne Daten nur „pi5 nicht erreichbar“, darunter „zuletzt …“. Antwortet der **lokale** Dienst nicht, wird nicht der pi5 beschuldigt: nur „Stand …“ bzw. „Status nicht verfügbar“, dieselbe 10-Minuten-Grenze.
- **Stromversorgung** (#29) übersetzt `throttled` (Bits von `vcgencmd get_throttled`) in Worte: „stabil“ · „Unterspannung“ / „gedrosselt · Hitze“ / „gedrosselt“ (jetzt, rot) · „Unterspannung seit Start“ / „gedrosselt seit Start“ (Bernstein; nur die „seit Boot“-Bits, die bis zum Reboot stehen bleiben) · „nicht auslesbar“. „Hitze“ nur, wenn nie Unterspannung war. Die Worte kommen aus den Bits, die Farbe wie überall aus `throttled_level` von `pistatus`.
- **Backup, Update und Travelog-Backup zeigen den Tag, keine Uhrzeit** (#29): „heute“ · „gestern“ · „30. Okt.“ · „30. Dez. 2025“, bei einem Problem mit Wort davor („fehlgeschlagen · heute“). Die Backup-Container von Travelog und recordstore schlafen zwischen den Läufen und „laufen“ deshalb immer; ihre Zeile zeigt statt „läuft“ den Tag der neuesten Sicherung (`travelog_backup` bzw. `recordstore_backup`), bei `unhealthy` „gestört · <Tag>“. Ohne das Feld (älteres `pistatus`) bleibt „läuft“. „Heute“ ist der Tag des pi5 (`now`), nicht der Uhr des Zero.
- „läuft seit …“ rechnet nur mit den Zeitstempeln des pi5 (`now − boot` plus die Zeit seit dem Abruf), nie mit der Uhr des Zero, die nach einem Stromausfall bis zum NTP-Abgleich falsch geht. Der Minuten-Tick schreibt nur diese Zeile, nicht den ganzen Screen.

**Screen 5 — Platten.** Nur mit `RECORDSTORE_URL` (oder im Demo-Modus), immer der letzte. Links das Cover des Vorschlags (440 px, bis es geladen ist eine Fläche in der Coverfarbe), rechts „Was lege ich auf?“, Künstler (40/600 wie der Spotify-Titel), Titel, „Jahr · N× aufgelegt“, die Knöpfe „Aufgelegt“ und „Anderer Vorschlag“ (56 px), darunter „Neu im Regal“ mit vier Covern über die ganze Spalte (der aktuelle Vorschlag umrandet) und „Alle 67 Platten ›“ (kam der Vorschlag aus dem Raster: „Zurück zu Seite N ›“). Die Zahl steht nur im Link; oben steht nur etwas, wenn der recordstore nicht erreichbar ist. Nach „Aufgelegt“ wird die Frage zu „Läuft · seit 20:14“ und der Knopf für 3 Minuten zu „Rückgängig“ (löscht genau diesen Eintrag im recordstore; ohne Eintrags-ID bleibt der Knopf so lange aus). Wer nach mehr als 30 Minuten wiederkommt (seit Vorschlag bzw. Auflegen), bekommt einen neuen Vorschlag; während eines Besuchs wechselt er nur auf Tipp. Fehler zeigt eine Notiz unter den Knöpfen, die keine eigene Zeile belegt. Das öffnet das Durchblättern: 6 × 3 Cover à 140 px statt Bühne und Seite, oben Anzahl · Seite, „A–Z“ (Discogs-Sortiername) | „Neueste“ als `.segmented` wie beim Wetter, „A…Z springen“ (bei „Neueste“ ausgegraut, nicht ausgeblendet, damit nichts springt; nur bei A–Z: 9 × 3 Buchstabentasten statt Raster, fehlende Buchstaben dunkel, `letter=` springt auf die Seite mit dem ersten Künstler, der umrandet wird), ‹ ›, „Fertig“. Der Server (`GET /api/records/browse?page=&order=`) sortiert und liefert genau eine Seite, der Zero hält nie die ganze Sammlung; im Raster blättert ein waagrechter Wisch die Seiten statt der Screens (Seitenzahl sofort, Raster gedimmt bis die Seite da ist), ein Tipp macht das Cover zum Vorschlag und schließt. Wer den Screen verlässt, kommt zum Vorschlag zurück. Farbe kommt nur aus dem Cover: ein Schein hinter der Bühne (nachts aus) und „Aufgelegt“ als einziger farbiger Knopf. `app.js` klemmt Helligkeit und Sättigung und wählt die Schrift nach Leuchtdichte (kein `color-mix`/`oklch`). „Aufgelegt“ und „Rückgängig“ schreiben nur den Zähler im recordstore, nie nach Discogs; Platten oder Exemplare löschen oder bearbeiten gibt es hier bewusst nicht — gelöscht wird nur das eigene Auflegen, innerhalb von drei Minuten und nur ein Eintrag, den der Hub selbst eben angelegt hat. Geladen wird nur, solange der Screen sichtbar ist; recordstore weg: mit Daten „nicht erreichbar · Stand …“ (Bernstein), ohne Daten „Plattensammlung nicht erreichbar“.

Wichtige aktuelle UI-Entscheidungen:

- **Ein Maßstab.** `app.css` kennt genau eine Auflösung: 1024×600. Keine Media-Queries, kein `clamp()`, keine `vw`. Jede Größe steht einmal im CSS. Wer das Panel wechselt, ändert dort Zahlen — nicht eine zweite Leiter.
- **Feste Bühnen.** Die Uhr-Bühne ist 300 px hoch (Flip, LCD, Puls) oder 376 px (Wortuhr, Analog). Darunter 40 px Datum, der Rest Wetter. Kein Face hinterlässt Leerraum, und das Wetter springt beim Face-Wechsel nicht.
- Die Wortuhren und die Analoguhr sind quadratisch und damit höhen-, nicht breitengebunden. Sie bekommen die höhere Bühne und dafür das **kompakte Wetter**: eine 56-px-„Jetzt“-Zeile und eine 40-px-Leiste mit drei Tages-Chips (Symbol, Name, Max/Min). Die Vorschau entfällt nicht mehr — sie kostet dort nichts.
- keine Überschriften („Termine“, „Wetter Zuhause“, „Startbildschirm“): Der Inhalt sagt, was er ist. Datum in Normalschrift „Donnerstag, 15. Oktober“, keine Versalien.
- **Keine Status-Badges, kein technisches Vokabular, kein pauschales „Offline“.** Veraltete Daten nennen ihr Alter an der Stelle, die veraltet ist: beim Wetter „Stand …“ (Bernstein) in der Zweitzeile, beim Kalender „Termine · …“ in der Statusleiste, bei Spotify „zuletzt …“ in der Musik-Leiste. Das Alter ist das `updated_at` des Snapshots, also die letzte gute Abfrage, in Kalendertagen der konfigurierten Zeitzone: „15:10“, „gestern 15:10“, „12. Okt. 15:10“, aus einem anderen Jahr „30. Dez. 2025 15:10“ (in der Statusleiste ersetzt das Jahr die Uhrzeit). Nur `stale`/`error` lösen das aus. Der Foto-Screensaver lässt veraltetes Wetter weg.
- **Leer heißt leer.** „Keine Termine“ steht nur, wenn der Kalender erfolgreich und leer abgefragt wurde. Sonst: „Kalender nicht eingerichtet“ (`disabled`, ruhig), „Termine werden geladen“ (`empty`; in den ersten 180 s nach dem Start wird ein Fehlschlag ohne gute Daten seit dem Start nicht angezeigt, sondern alle 30 s wiederholt), „Termine nicht verfügbar“ (Fehler ohne je gute Daten). Beim Wetter entsprechend „Wetter nicht eingerichtet“ / „Wetterdaten werden geladen.“ / „Wetter nicht verfügbar“.
- **Statusleiste (36 px): ein Hinweis plus Timer.** Der Timer-Chip steht immer und schrumpft nie. Daneben genau ein Hinweis: „Anzeige wird aktualisiert“, wenn der Browser den lokalen Dienst nicht mehr erreicht (#18: Request-Limit 10 s, Hinweis nach drei verpassten Polls, mindestens 30 s; verschwindet beim nächsten Erfolg), sonst das Alter der Termine. Der Hinweis kürzt mit Ellipse, nie der Chip.
- **Der nächste Termin ist hervorgehoben**: eigene Fläche, 24-px-Titel, rechts die relative Zeit — „jetzt“ während er läuft, „in N Min“ bis 60 Minuten davor, darüber nichts (die Uhrzeit steht ohnehin links). Nächster = erster nicht vergangener, nicht ganztägiger Termin über alle Tage. Vergangene Termine werden abgeblendet, pro Tag bleibt höchstens der jüngste stehen. Die relative Zeit wird im Minuten-Tick als Textknoten geschrieben; erst wenn ein Termin endet oder der nächste wechselt, rendert die Liste neu.
- Kalender zeigt **sieben Tage** (heute + 6, `CALENDAR_DAYS`, #42) — Abschnittslabels „Heute · Donnerstag“, „Morgen · …“, „Übermorgen · …“, ab dem vierten Tag mit Datum „Freitag · 11. Dez.“. Nichts wird gekürzt: die Liste scrollt wie die pi5-Listen (#39), ohne Scrollbalken, der untere Rand läuft aus, solange unten noch etwas kommt. Sie springt nach oben zurück 30 s nach der letzten Scroll-Bewegung (`AGENDA_RESET_MS`), beim Verlassen von Home und beim Screensaver — oben steht immer heute mit dem nächsten Termin. Ein senkrechter Wisch in der Liste ist ihr Scroll, waagrecht blättert er die Screens. Bewusst aufgegeben: Früher bekam jeder Tag mindestens eine Zeile; an einem vollen Tag liegt morgen jetzt unter der Kante, das Auslaufen zeigt es an.
- Termintitel sind **einzeilig mit Ellipse** — zweizeilige Titel verdoppeln die Zeilenhöhe und halbieren die Anzahl sichtbarer Termine.
- Pro Tag bleibt höchstens der letzte vergangene Termin abgeblendet stehen; ältere fallen weg, sie würden nur Kommendes unter die Kante schieben.
- **Die Musik-Leiste hat vier Formen**, gewählt in `renderSpotify` und per `data-music` auf `#cards-column` gemalt: `playing` 96 px (Cover 72 px, Titel, „Artist · Gerät“, Fortschrittsbalken), `idle` 60 px („Musik starten“, Spotify verbunden, nichts läuft), `error` 60 px („Spotify nicht erreichbar“, darunter „zuletzt …“, Snapshot `error` — auch ein fehlgeschlagener Erstabruf) und `hidden` 0 px (nicht verbunden — die Termine bekommen die Zeile). `stale` ist ein verpasster Refresh und ändert nichts. Alle drei Grid-Zeilen der rechten Spalte sind feste Längen — **bewusst nicht inhaltsabhängig**, weil `renderCalendar` sein Zeilenbudget aus `clientHeight` einer bereits geleerten Liste zieht und eine `fit-content`-Zeile dabei kollabiert.
- **Abfahrten (#27, #28).** An den konfigurierten Tagen (Standard Mo–Fr) steht unter den Terminen je Linie eine Zeile, solange ihr Fenster offen ist — global `TRANSIT_WINDOW` (Standard 06:00–10:00), pro Haltestelle überschreibbar (`@06:00-08:30`, für eine Linie, die nur in der Früh fährt). Außerhalb ihres Fensters ist die Zeile weg und für sie geht keine Anfrage raus; die Termine messen ihr Zeilenbudget neu. Inhalt der Zeile: Liniennummer, Haltestelle, die nächsten Abfahrten als Countdown („jetzt · 26′ · 49′“, ab 60 Minuten die Uhrzeit), höchstens 3, weniger wenn die Breite neben dem Haltestellennamen nicht reicht (nie unter 2). Das Backend prüft die Fenster selbst. Abgerufen wird nur, solange der Homescreen sichtbar ist; im Screensaver gibt es keine Abfahrten (bewusst abgewählt). Jede Haltestelle steht für sich: scheitert eine, bleiben ihre Zeiten mit „Stand …“ in Bernstein an Stelle des Haltestellennamens höchstens 10 Minuten, dann „nicht verfügbar“; die andere bleibt unberührt. „keine Abfahrt“ nur nach einem aktuellen, erfolgreichen Abruf. Feiertage werden nicht ausgenommen (die EFA liefert dann ihren Feiertagsfahrplan).
- Die ganze Leiste ist tippbar und öffnet Screen 2. Transport, Lautstärke, Gerätewahl und Zeiten liegen **ausschließlich** dort.
- **Nichts bewegt sich ohne Grund.** Keine blinkenden Doppelpunkte (LCD, Puls), keine Infinite-Animation außer dem Alarm. Flip-Animation und Analog-Sekundenzeiger laufen nur, solange das Face sichtbar ist. Flip-Ziffern tragen `box-shadow`, nicht `filter: drop-shadow` — ein Filter ist ein eigener Raster-Layer pro Ziffer.
- Die Hero-Uhr ist per Touch umschaltbar zwischen `flip` (Standard), `lcd`, `pulse`, `qlocktwo`, `qlocktwo-ooe` und `analog`. Start-Face kommt aus `app.watch_face` bzw. `APP_WATCH_FACE`, die Nutzerwahl persistiert im `localStorage` — kein Server-Roundtrip.
- Display-Größen (Flip-Ziffern, Puls, Temperatur, Spotify-Titel, Screensaver-Uhr) stehen in `"Inter Display", "Inter"`. Hat das Gerät kein Inter Display (fonts-inter < 4.0), fällt es auf Inter zurück — gleiche Metrik, etwas breitere Glyphen, kein Bruch.

**Navigation wie am Handy (#41): oben heißt Einstellungen, unten heißt Home.**
Senkrechte Wische zählen nur vom Rand; mitten im Screen tut ein Wisch nach oben
oder unten nichts.

- **Home-Balken** unten mittig (120×5 px, Trefferfläche 200×26 px, in der
  Body-Padding-Zone, überdeckt auf keinem Screen etwas): Tipp oder Wisch nach oben
  darauf führt von jedem Screen direkt nach Home — ein Überblenden, kein Durchgleiten
  der Screens dazwischen. Ebenso ein Wisch nach oben, der in den untersten 60 px
  beginnt (`HOME_EDGE_PX`). Auf Home ist der Balken ausgeblendet; Overlays, Picker
  und Screensaver liegen darüber (z-index), dafür gibt es keinen eigenen Zustand.
  Er ist kein Seitenindikator.
- **Schnellmenü (Sheet von oben).** Ein Wisch nach unten, der in den obersten 60 px
  beginnt (`SHEET_EDGE_PX`, am Panel bestätigt mit v0.27.0), öffnet es; Wisch nach
  oben auf dem Sheet, ×, oder Tipp daneben schließt es.

Ausnahmen für beide Rand-Wische: Ein Wisch in einer scrollbaren pi5-Liste ist deren
Scroll (#39), das Platten-Raster blättert selbst, das Warn-Overlay liegt außerhalb
der Bühne.

Das Schnellmenü enthält Uhr-Stil, Nachtmodus (Timer nur mit `APP_TIMERS_ENABLED`, #40), einen Chip, der
den Screensaver sofort startet (normaler Tipp, kein Halten — harmlos und per
Tipp auf die Uhr rückgängig), und die beiden Power-Aktionen. Power-Aktionen
nur mit 2-s-Halten, nie per Tipp; ohne `APP_ALLOW_SHUTDOWN=true` sind sie
deaktiviert und sagen warum.

**Timer — abgeschaltet (#40).** Ohne Lautsprecher hatte der Timer keine
Verwendung; er ist per `APP_TIMERS_ENABLED` (Standard `false`) aus, nicht
gelöscht. Aus heißt: kein Timer-Abschnitt im Schnellmenü (die übrigen drei
Spalten rücken zusammen), die Timer-Routen lehnen mit 404 ab, `/api/state`
liefert `timers: []` — auch über einen alten Timer im Cache, damit weder Chip
noch Screensaver-Zeile noch Alarm erscheinen. Mit `true` gilt alles Folgende
unverändert. Ein laufender Timer ist ein Chip in der Statusleiste der rechten
Spalte (überdeckt nie die Uhr) und eine Zeile im Screensaver — beides tabellarische Ziffern, 1-Hz-Tick nur solange ein Timer
lebt. Der Alarm ist Vollbild, pulsiert per Opacity (billig) und endet von selbst
nach 10 Minuten; er hat Vorrang vor dem Screensaver. Ohne Lautsprecher bleibt er
rein visuell — keinen Ton „vorbereiten“.

**Nacht.** Im Nachtfenster ändern sich nur Farben und die Deko-Gradienten,
nichts bewegt sich. Der Screensaver zeigt dann keine Fotos, sondern eine dunkle
Uhr auf Schwarz. Das ist das Maximum, das Software auf diesem Panel kann — das
Backlight hängt an der Display-Platine, nicht am Pi.

**Screensaver-Gesten.** Wisch nach links zeigt das nächste Foto, nach rechts
das vorige (Verlauf der letzten zehn Pfade im Frontend, der Server-Runde ist
das egal). Ein Tipp aufs Foto tut **nichts** — sonst würde jeder Wisch den
Screensaver beenden. Geweckt wird per Tipp auf die Uhr (Foto- und
Flip-Uhr, Trefferfläche 32 px größer als die Uhr, per Geometrie geprüft, weil
`.screensaver__info` `pointer-events: none` ist) oder per Doppeltipp irgendwo.
Nachts gibt es nichts zu blättern, dort weckt **jeder** Tipp. Alles löst beim
Aufsetzen aus, wie früher der einfache Tipp. Eine Taste weckt
sofort, ein klingelnder Timer beendet ihn von selbst. Nachts und ohne Fotos
blättert der Wisch nicht.

Diese Entscheidungen nicht versehentlich zurückbauen.

## Failure-Mode-Denken

Bei jeder Änderung an Wetter, Kalender, Spotify, Screensaver oder Kiosk-Flow prüfen:

- Was passiert offline?
- Was passiert bei ungültigen Tokens oder fehlerhaften Provider-Antworten?
- Bleibt `last known good` nutzbar?
- Bleibt die UI ruhig und lesbar?
- Entsteht ein leerer, kaputter oder technisch wirkender Zustand?

## Lokale Arbeitsweise

Nutze vor Abschluss möglichst diese Checks:

```bash
python3 -m compileall smart_display tests
python3 -m unittest discover -s tests
```

Für lokale UI-Prüfung:

- Demo-Server: `python3 -m smart_display.local_server`
- Zielansicht immer auch in `1024x600` prüfen: `python3 scripts/screenshot-states.py OUT_DIR`
  rendert alle Faces und Zustände (Leerlauf, Timer, Nacht, leer, offline,
  tagealt, Erstabruf fehlgeschlagen, lokale Störung, Screensaver, Sheet, Alarm,
  Wetter-Detail mit Regen/Morgen/fernem Tag/Warnungen/Teilausfall, Screensaver mit Warnung)
  gegen den Demo-Server — headless Chromium, nicht
  WebKit; der Gerätecheck bleibt.
- Touch-Gesten (Seitenwisch über alle fünf Screens, Blättern im Platten-Raster mit erfundenen Seiten, Wetter-Bedienung und Warn-Overlay, scrollende pi5-Listen, Schnellmenü vom oberen Rand, Home-Balken und unterer Rand, scrollende Agenda samt Rücksprung, Screensaver): `python3 scripts/check-gestures.py`
  gegen den Demo-Server, WebKit und Chromium; `--self-test` prüft, dass das Skript
  eine eingebaute Störung erkennt. Alle drei Flächen (Stage, Screensaver, Platten-Raster beim Durchblättern) teilen sich `createGestureTracker`
  in `app.js` — Engine-Handling (Pointer/Touch, Abbruch) nur dort ändern.
- State-Poll, Datenalter, Statusleiste, Leer-/Fehlertexte, Warnungs-Ablauf und Wetter-Zeitachsen: `python3 scripts/check-freshness.py`
  gegen den Demo-Server, WebKit und Chromium, Zeit über `page.clock`; `--self-test`
  liefert das `app.js` von v0.11.4 aus und verlangt, dass jeder positive Fall daran scheitert.

Wenn du Layout, Typografie, Zustandsdarstellung oder Informationsdichte änderst, validiere den Stand nicht nur logisch, sondern visuell.

## Code-Review-Maßstab

Wenn du dieses Projekt reviewst, priorisiere:

- echte Bugs
- Layoutprobleme auf 1024x600
- Touch- und Kiosk-Probleme
- Performance-Risiken auf dem Pi Zero 2 W
- fragile Zustandslogik
- schlechte Failure-Modes
- fehlende Tests bei kritischer Logik

Nicht priorisieren:

- rein subjektive Stilfragen ohne Produktrelevanz
- Desktop-zentrierte Optimierungen, die dem Zielgerät nichts bringen

## Bevor du größere UI-Änderungen machst

Prüfe immer:

1. Spart die Änderung wirklich Platz oder erhöht sie nur Komplexität?
2. Ist sie aus 1-2 Metern noch gut lesbar?
3. Ist sie mit Touch gut bedienbar?
4. Bleibt sie im leeren, stale oder error state sauber?
5. Ist sie auf dem Pi noch glaubwürdig leichtgewichtig?
