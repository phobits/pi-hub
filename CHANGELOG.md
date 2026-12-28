# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden hier dokumentiert.

Das Format orientiert sich an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
die Versionierung an [Semantic Versioning](https://semver.org/lang/de/).

Dieser Changelog wurde rückwirkend aus der Git-Historie und den Release-Tags
rekonstruiert (Stand v0.4.0). Ältere Einträge fassen daher zusammen, statt jeden
Commit einzeln aufzuführen.

## [Unreleased]

## [0.30.0] - 2026-12-28

### Geändert
- Screensaver: Mindestabstand zwischen zwei Auftritten desselben Fotos (#43).
  Bisher konnte ein Foto vom Ende eines Durchgangs am Anfang des nächsten gleich
  wieder kommen. Jetzt liegt immer mindestens ein Drittel des Albums dazwischen
  (bei 237 Fotos rund 20 Minuten).

## [0.29.0] - 2026-12-08

### Geändert
- Agenda: sieben Tage, scrollt statt zu kürzen (#42). Der Kalender holt heute und
  die sechs Tage danach (Wochenend-Termine sind ab Montag sichtbar); ab dem vierten
  Tag trägt die Überschrift das Datum („Freitag · 11. Dez.“). Nichts wird mehr nach
  einem geschätzten Zeilenbudget gekürzt — das verschenkte Platz und ließ mit
  Abfahrten ganze Tage weg. Die Liste scrollt wie die pi5-Listen, ohne
  Scrollbalken, der untere Rand läuft aus, solange noch etwas kommt. Sie springt
  30 s nach der letzten Bewegung, beim Verlassen von Home und beim Screensaver
  zurück nach oben.

### Entfernt
- Das Zeilenbudget `compute_row_budget` / `computeRowBudget` samt Tests.

## [0.28.0] - 2026-12-08

### Geändert
- Navigation wie am Handy (#41): oben heißt Einstellungen, unten heißt Home.
  Unten mittig sitzt ein Home-Balken statt des Griffs; Tipp oder Wisch nach oben
  darauf — oder ein Wisch nach oben aus den untersten 60 px — führt von jedem
  Screen direkt nach Home, ohne durch die Screens dazwischen zu gleiten. Auf Home
  ist er ausgeblendet. Das Schnellmenü kommt jetzt von oben (Wisch nach unten vom
  oberen Rand) und schließt mit einem Wisch nach oben. Ein Wisch nach oben mitten
  im Screen öffnet es nicht mehr.

## [0.27.0] - 2026-12-08

### Hinzugefügt
- Schnellmenü per Wisch nach unten vom oberen Rand (#41, Schritt 1): Ein Wisch
  nach unten, der in den obersten 60 px beginnt, öffnet das Schnellmenü. Damit
  wird am Panel geprüft, ob die Oberkante Berührungen zuverlässig meldet, bevor
  das Sheet nach oben wandert und unten ein Home-Balken entsteht. Wisch nach
  oben und Griff funktionieren unverändert.

## [0.26.0] - 2026-12-08

### Geändert
- Timer abgeschaltet (#40): Ohne Lautsprecher hatte er keine Verwendung. Er ist
  nicht gelöscht, sondern per `APP_TIMERS_ENABLED` (Standard `false`) aus: kein
  Timer-Abschnitt im Schnellmenü (Uhr, Nacht und Gerät rücken zusammen), die
  Timer-Routen lehnen ab, `/api/state` liefert keine Timer — auch keinen alten
  aus dem Cache. Mit `APP_TIMERS_ENABLED=true` ist alles wie vorher.

## [0.25.0] - 2026-12-08

### Geändert
- pi5-Screen (#39): Die Geräteliste und die Karte mit Stromversorgung, Backup,
  Update und Containern scrollen, statt abzuschneiden. Alle Container stehen
  da („+N weitere“ entfällt), Probleme weiter oben; links alle Geräte, die
  `pistatus` liefert (mit pi5-config jetzt bis 25 statt 6). Solange unten noch
  etwas kommt, läuft der untere Rand aus; jeder Besuch beginnt oben.
- Ein Wisch nach oben, der in einer scrollbaren pi5-Liste beginnt, scrollt nur
  und öffnet nicht das Schnellmenü; waagrecht blättert er weiter die Screens.

## [0.24.0] - 2026-12-01

### Hinzugefügt
- Platten-Screen: nach „Aufgelegt“ steht „Läuft · seit 20:14“, und der Knopf
  wird drei Minuten lang zu „Rückgängig“ (löscht genau diesen Eintrag im
  recordstore). Wer nach mehr als 30 Minuten wiederkommt, bekommt einen neuen
  Vorschlag.
- Kam der Vorschlag aus dem Raster, führt „Zurück zu Seite N ›“ dorthin; nach
  einem Buchstaben-Sprung ist der erste Künstler umrandet, unter „Neu im Regal“
  der aktuelle Vorschlag.

### Geändert
- Platten-Screen, Gestaltung: „Aufgelegt“ in der Farbe der Platte (Helligkeit
  geklemmt, Schrift nach Leuchtdichte), Künstler 40/600 wie der Spotify-Titel,
  Sortierung als Segment-Schalter wie beim Wetter, Kopfzeile bündig mit dem
  Raster, „A…Z springen“ bei „Neueste“ ausgegraut statt ausgeblendet, fehlende
  Buchstaben als dunkle Tasten, Haarlinie um Cover, „Alle 67 Platten ›“ statt
  der Zahl oben, keine Leerzeile mehr für Hinweise, nachts kein Farbschein.
- Das große Cover wird beim minütlichen Abruf nicht mehr neu aufgebaut, wenn
  die Platte gleich bleibt.
- `scripts/check-gestures.py` kennt den Platten-Screen: fünf Screens statt vier
  (der Fall war seit v0.22.0 rot), dazu Blättern im Raster per Wisch (ohne
  Screenwechsel), zwei schnelle Wische während eines Abrufs, Wisch über die
  Kopfzeile und Tipp auf ein Cover.

### Behoben
- „Anderer Vorschlag“ blieb bei einem Fehler stumm; jetzt mit Hinweis.
- Der Vorschlag wechselte nie von selbst, auch nicht nach dem Auflegen.
- Beim Blättern war bis zur Antwort nicht zu sehen, dass der Tipp ankam; beim
  Wechsel eines Vorschlags blieb die Cover-Fläche leer, bis das Bild da war.

## [0.23.0] - 2026-12-01

### Hinzugefügt
- Platten-Screen: „Alle Platten ›“ blättert durch die ganze Sammlung, 18 Cover
  je Seite, sortiert nach Künstler (Discogs-Sortiername, wie die Wand im
  recordstore) oder „Neueste“. Wischen oder ‹ › blättert, „A…Z springen“
  springt zu einem Buchstaben, ein Tipp macht die Platte zum Vorschlag. Der Server liefert je Seite nur diese 18 Platten, ohne
  Schatten, 3D oder Übergänge, damit der Zero nicht ins Stocken kommt.

## [0.22.0] - 2026-11-29

### Hinzugefügt
- Platten-Screen: mit `RECORDSTORE_URL` (recordstore auf dem pi5) ein Wisch
  nach dem letzten Screen. Groß ein Vorschlag „Was lege ich auf?“ (selten
  Aufgelegtes kommt öfter), „Aufgelegt“ zählt im recordstore mit (nie auf
  Discogs), „Anderer Vorschlag“, darunter die vier neuesten Platten zum
  Antippen. Geladen nur, solange der Screen sichtbar ist, höchstens einmal pro
  Minute; das große Cover verkleinert der Zero einmal auf 440 px und cacht es.

## [0.21.0] - 2026-11-29

### Geändert
- pi5-Screen: Die Container-Liste zeigt nach den Problemen zuerst die
  Backup-Container mit dem Tag ihrer Sicherung, dann den Rest in
  Docker-Reihenfolge. Der pi5 hat sechs Container, die Karte zeigt höchstens
  vier Zeilen. Bisher fiel ein gesunder Backup-Container mit seinem Tag
  leicht unter „+N weitere“.

### Intern
- `scripts/screenshot-states.py`: Der Störungsfall enthält auch die
  recordstore-Container.
- Versionslinks am Ende des Changelogs reichen wieder bis zur aktuellen
  Version (standen seit v0.11.4).

## [0.20.0] - 2026-11-29

### Geändert
- pi5-Screen: Auch die Zeile des recordstore-Backup-Containers zeigt den Tag
  der neuesten Sicherung (`recordstore_backup` aus `pistatus`, pi5-config)
  statt „läuft“, bei `unhealthy` „gestört · <Tag>“ — wie beim Travelog-Backup
  (#29). Welcher Container welchen Stempel bekommt, steht an einer Stelle
  (`PI5_BACKUP_STAMPS` in `app.js`). Ohne das Feld (älteres `pistatus`) bleibt
  „läuft“.

## [0.19.1] - 2026-11-12

### Behoben
- Bildschirmschoner ([#30](https://github.com/phobits/pi-hub/issues/30)): Das
  Lightroom-Album wird vollständig geladen, nicht nur die ersten 100 Fotos. Die
  Album-API liefert höchstens 100 Einträge pro Antwort und verweist mit
  `links.next` auf den Rest. Bisher wurde nur die erste Seite gelesen, neue Fotos
  verdrängten deshalb alte aus dem Cache. Schlägt eine Folgeseite fehl, bleibt
  der Cache wie bei jedem anderen Abruffehler unverändert. Ein Teil-Album
  räumt nichts ab.

## [0.19.0] - 2026-11-02

### Geändert
- pi5-Screen ([#29](https://github.com/phobits/pi-hub/issues/29)): Backup und
  Update zeigen den Tag statt einer nackten Uhrzeit — „heute“ · „gestern“ ·
  „30. Okt.“, bei einem Problem mit Wort davor („fehlgeschlagen · heute“).
  „Heute“ ist der Tag des pi5 (`pi5NowMs`), nie die Uhr des Zero; der Anker
  wandert bei veralteten Antworten nicht mehr mit (betraf auch „läuft seit …“).
- Die Zeile des Travelog-Backup-Containers zeigt den Tag der neuesten
  Sicherung (`travelog_backup` aus `pistatus`) statt „läuft“, bei `unhealthy`
  „gestört · <Tag>“. Ohne das Feld (älteres `pistatus`) bleibt „läuft“.
- Stromversorgung in Worten statt „ok“: „stabil“, „Unterspannung“,
  „gedrosselt · Hitze“, „gedrosselt“, „… seit Start“; die Farbe kommt weiter
  aus `throttled_level` (`pistatus` meldet nur-seit-Boot jetzt als `warn`).
- `scripts/screenshot-states.py`: das Szenario `pi5-trouble` hat einen
  gestörten Travelog-Backup-Container.

## [0.18.0] - 2026-11-02

### Geändert
- Abfahrten mit eigenem Fenster pro Linie ([#28](https://github.com/phobits/pi-hub/issues/28)):
  ein `TRANSIT_STOPS`-Eintrag kann ein Fenster `@HH:MM-HH:MM` tragen, sonst
  gilt `TRANSIT_WINDOW`. Außerhalb ihres Fensters ist die Zeile weg, für sie
  geht keine Anfrage raus, und die Termine messen ihr Zeilenbudget neu. Ein
  kaputtes `@`-Fenster verwirft nur diesen Eintrag. Auf dem Pi: die 46 ganztags
  (05:00–23:59), die 70 nur 06:00–08:30 — an der Schiffswerft hält sie nur in
  der Früh. Öffnet ein Fenster, fragt die Seite sofort und bei einer noch
  veralteten Antwort einmal nach 5 s erneut.
- `scripts/screenshot-states.py` öffnet die Fenster pro Haltestelle und hat
  das Szenario `transit-one-row` (70 außerhalb ihres Fensters).

## [0.17.0] - 2026-11-02

### Hinzugefügt

- Abfahrten am Homescreen ([#27](https://github.com/phobits/pi-hub/issues/27)):
  An Werktagen zwischen 06:00 und 10:00 stehen unter den Terminen die
  nächsten Abfahrten einzelner Linien der Linz AG, z. B. „70 Schiffswerft
  jetzt · 26′ · 49′“ (ab 60 Minuten die Uhrzeit, höchstens drei, zwei wenn
  der Platz nicht reicht). Die Daten kommen aus der EFA der Linz AG über
  `/api/transit`, nur im Fenster und nur, solange der Homescreen sichtbar ist;
  außerhalb geht keine Anfrage raus. Jede Haltestelle steht für sich:
  scheitert eine, bleiben ihre Zeiten höchstens 10 Minuten mit „Stand …“
  stehen, dann „nicht verfügbar“. Konfiguration über `TRANSIT_STOPS`,
  `TRANSIT_WINDOW`, `TRANSIT_DAYS`, `TRANSIT_DEPARTURES`; ohne
  `TRANSIT_STOPS` ist die Funktion aus.
- `scripts/screenshot-states.py` hat Szenarien für die Abfahrten (normal,
  ohne Musik-Leiste, Wortuhr, veraltet, Fehler).

## [0.16.0] - 2026-11-01

### Hinzugefügt

- pi5-Screen mit Pi-hole ([#25](https://github.com/phobits/pi-hub/issues/25)):
  DNS-Anfragen und davon blockiert der letzten 24 Stunden, der Anteil als
  Ring (einziger Farbakzent des Screens), Blocking an/aus und die sechs
  Geräte mit den meisten Anfragen samt Balken. Die Werte liefert `pistatus`
  auf dem pi5 über `docker exec pihole pihole api`; auf dem Zero liegt kein
  Passwort. Antwortet Pi-hole nicht, steht das rot in seiner Karte, der Rest
  des Screens bleibt.

### Geändert

- Der pi5-Screen ist nach Thema in zwei Spalten mit Karten gegliedert: links
  Pi-hole und Geräte, rechts die vier Werte der Maschine sowie Dienste und
  Container. Die untere Hälfte ist nicht mehr leer.
- Container: höchstens vier Zeilen. „+N weitere“ nimmt die schlimmste Farbe
  der versteckten Zeilen an.
- Arbeitsspeicher und SD-Karte zeigen die Gesamtgröße ab 10 GB ohne
  Nachkommastelle („11,7 / 16 GB“).
- `scripts/screenshot-states.py` kann mit `--only PREFIX` einzelne Szenarien
  rendern und hat neue pi5-Zustände.

### Sicherheit

- Port 8787 auf dem pi5 antwortet nur noch dem pi-hub (`192.168.178.22`) und
  localhost, weil die Antwort jetzt Pi-holes Geräteliste enthält (Repo
  `pi5-config`).

## [0.15.0] - 2026-11-01

### Hinzugefügt

- Vierter Screen „pi5“ ([#24](https://github.com/phobits/pi-hub/issues/24)):
  Ein Wisch weiter nach dem Wetter zeigt er den Zustand des Pi 5, der DNS
  und Backups trägt. Zu sehen sind Temperatur, Lüfter, Arbeitsspeicher,
  SD-Karte, Stromversorgung, letztes Backup und Update sowie die Container,
  Probleme zuerst. Die Daten kommen von `pistatus --json` auf dem pi5
  (Repo `pi5-config`, Port 8787, ein Lauf von etwa 0,1 s pro Abfrage, kein
  dauerhafter Dienst). Abgefragt wird nur, solange der Screen sichtbar ist
  (`/api/pi5`, alle 30 s). Es gibt keinen Scheduler-Job, keinen Abschnitt
  in `/api/state` und keinen Eintrag in `last_good.json`. Die Ampel kommt
  vom pi5: Neutral ist der Normalfall, Bernstein zeigt Warnung, veraltet
  oder unbekannt, Rot zeigt eine Störung. Fällt der pi5 aus, bleiben die
  Werte höchstens 10 Minuten mit „Stand …“ stehen. Fällt der lokale Dienst
  aus, wird nicht der pi5 beschuldigt. Der Screen existiert nur mit
  `PI5_STATUS_URL` (oder im Demo-Modus).
- `scripts/check-gestures.py` und `scripts/screenshot-states.py` decken den
  vierten Screen ab.
- `CLAUDE.md`: Auf den Macs laufen die Checks aus `.venv`, weil dem
  System-Python `caldav`/`icalendar` fehlen.

## [0.14.1] - 2026-10-28

### Hinzugefügt

- Wächter für ein eingefrorenes Panel
  ([#23](https://github.com/phobits/pi-hub/issues/23)): Am 28.10. hing die
  GPU, das Panel zeigte 90 Minuten lang 14:03, und alle Units blieben
  `active`. `app.js` wartet vor jedem geplanten State-Poll auf einen
  gezeichneten Frame und markiert den Poll dann mit `X-Kiosk-Frame: 1`.
  Bleibt die Markierung 15 Minuten aus und läuft der Kiosk, startet das
  Backend ihn neu. Kommt 10 Minuten später immer noch keine, startet es den
  Pi neu, höchstens einmal in 6 Stunden. Ein gestoppter Kiosk (`inactive`)
  bleibt unangetastet. `/health` meldet `kiosk.phase` und
  `kiosk.frame_age_seconds`. Aktiv nur mit `APP_ALLOW_SHUTDOWN=true`. Die
  sudoers-Regel erlaubt dafür zusätzlich
  `systemctl restart --no-block smart-display-kiosk.service`; sie erreicht
  das Gerät nur über `install-pi.sh`.

## [0.14.0] - 2026-10-26

### Hinzugefügt

- `scripts/measure_pi.py` misst pro Prozess auch ausgelagerten Speicher
  (`VmSwap`) und Alter; `--compare <frühere.json>` meldet das Wachstum von
  RSS + Swap je Prozess, nur bei gleicher PID und Startzeit (Leck-Check,
  [#10](https://github.com/phobits/pi-hub/issues/10)). Der Hinweis zu
  `MemoryMax` in der Kiosk-Unit nennt RSS + Swap als Maß (nur Kommentar).

### Geändert

- Wetterscreen ohne Quellenzeile: Im Normalfall steht keine Quelle mehr dort,
  die 28 px gehen an die Grafik (264 statt 236 px hoch). Ein Problem zeigt ein
  bernsteinfarbener Hinweis neben den Umschaltern („Stundenwerte · Stand …“,
  „GeoSphere gestört · Stunden von Open-Meteo“, im Regenmodus
  „Regenvorschau · Stand …“); veraltete Aktuell- und Wochenwerte zeigen wie
  bisher „Stand …“ oben ([#22](https://github.com/phobits/pi-hub/issues/22)).
- Die Lizenzangabe „Wetterdaten: GeoSphere Austria, Open-Meteo.com · CC BY 4.0“
  steht jetzt im Schnellmenü unter „Uhr“.
- `check-freshness.py` lässt die Testuhr in 5-s-Schritten laufen statt in
  Minutensprüngen, die Abfragen per 10-s-Timeout abbrachen; der
  Screensaver-Fall verlangt wieder mindestens 20 der 24 Abfragen.

## [0.13.1] - 2026-10-26

### Geändert

- Warnnamen („Orange Windwarnung“) baut nur noch der Server
  (`weather_codes.warning_title`) und schickt sie als `title` mit; das
  Frontend hat keine eigene Tabelle mehr. Stufen-Bezeichnung und -Adjektiv
  stehen in einer Tabelle ([#22](https://github.com/phobits/pi-hub/issues/22)).
- Ein Zeitstempel-Parser (`weather_detail.parse_utc`) statt zwei, eine
  Wochentagstabelle (`weather_codes.WEEKDAY_SHORT`) statt zwei.
- Der Warnungsabruf liest die bisherige Gemeinde nur noch einmal aus dem
  Store statt alle 5 Minuten den ganzen Zustand zu kopieren.

## [0.13.0] - 2026-10-26

### Hinzugefügt

- Dritter Screen „Wetter“ hinter Spotify (Home → Spotify → Wetter, kein
  Umlauf, kein Einstieg vom Homescreen): aktuelle Werte mit Wind und Böen,
  Grafik für 24 Stunden / heute / morgen mit Temperatur und stündlichem
  Niederschlag, Regenvorschau für 3 Stunden in 15-Minuten-Balken, sieben Tage
  zum Antippen ([#22](https://github.com/phobits/pi-hub/issues/22)).
- Neue Quellen, jede mit eigenem Status, Alter und letztem guten Stand:
  GeoSphere C-LAEF (Stundenwerte), INCA (Nowcast) und die amtlichen Warnungen
  per Punktabfrage; Open-Meteo liefert zusätzlich sieben Tage und ersetzt bei
  einem GeoSphere-Ausfall die ganze Stundenreihe, nie einzelne Stunden. 429
  und 5xx weichen zurück, `Retry-After` wird beachtet.
- Amtliche Warnungen: Hinweis oben im Wetter-Screen, Details in einem
  scrollenden Overlay; im Screensaver eine ruhige Zeile mit der wichtigsten
  aktiven oder binnen 24 Stunden beginnenden Warnung („+N“ für weitere). Eine
  Warnung verschwindet pünktlich zu ihrem Ende, ohne neuen Abruf.
- Konfiguration: `WEATHER_GEOSPHERE_ENABLED`, `WEATHER_WARNINGS_ENABLED`,
  `REFRESH_WEATHER_HOURLY_SECONDS`, `REFRESH_WEATHER_NOWCAST_SECONDS`,
  `REFRESH_WEATHER_WARNINGS_SECONDS`.
- `check-gestures.py` und `check-freshness.py` prüfen die drei Screens, die
  Wetter-Bedienung, das Warn-Overlay, den Ablauf von Warnungen und die
  Zeitachsen; `screenshot-states.py` rendert 26 neue Wetter- und
  Warnzustände.

### Geändert

- Der Screensaver fragt den Zustand alle 5 Minuten ab statt gar nicht, damit
  Warnungen ankommen. Diese Abfragen zählen nie für „Anzeige wird
  aktualisiert“.
- Wochentage im Wetter-Screen in der Duden-Form („Mi.“), wie auf dem
  Homescreen.

## [0.12.2] - 2026-10-25

### Behoben

- Spotify: Ein 2xx, dessen Body kein Objekt ist (z. B. `null`), verließ
  `refresh()` mit einer Exception, und die Kachel blieb still auf `ok`. Jetzt
  ist das ein Fehler ([#19](https://github.com/phobits/pi-hub/issues/19)).
- Als dauerhaft abgelehnt gilt ein Spotify-Token nur noch bei OAuth-Code
  `invalid_grant`/`invalid_client`. Ein 400 von einem Proxy oder Captive Portal
  bekommt die Boot-Schonfrist. Die Meldung ist deutsch („Spotify-Anmeldung
  abgelaufen.“) statt des rohen JSON, und ein 401 heißt überall gleich.
- Nach einem dauerhaften Fehler startet ein späterer vorübergehender Fehler den
  30-s-Schnellversuch nicht wieder ([#19](https://github.com/phobits/pi-hub/issues/19)).

### Dokumentation

- Prüfbericht `docs/pruefbericht-grundlagen.md` mit Schwellen, Ergebnissen je
  G-ID, Messartefakten und offenen Punkten (G-04).

## [0.12.1] - 2026-10-25

### Behoben

- Eine Spotify-Antwort mit Fehlerstatus und leerem Body (z. B. 503) galt als
  „Keine aktive Wiedergabe“ — der Ausfall blieb stumm. Jetzt ist sie ein Fehler
  mit der deutschen Meldung; ein 3xx ohne Body ebenso, der bisher ebenfalls als
  „Keine aktive Wiedergabe“ galt ([#19](https://github.com/phobits/pi-hub/issues/19)).
- Fehler, die kein erneuter Versuch heilt — fehlende CalDAV-Abhängigkeit, vom
  Token-Endpoint abgelehnter Spotify-Refresh-Token —, warten die
  Boot-Schonfrist nicht mehr ab und verstecken sich nicht hinter
  zwischengespeicherten Daten: sie stehen sofort als Fehler da
  ([#19](https://github.com/phobits/pi-hub/issues/19)).

## [0.12.0] - 2026-10-25

### Hinzugefügt

- Erreicht der Browser den lokalen Dienst nicht mehr, steht nach drei verpassten
  Abfragen (mindestens 30 s) „Anzeige wird aktualisiert“ in der Statusleiste; gute
  Daten bleiben stehen, der Hinweis verschwindet beim nächsten Erfolg. Jede
  State-Abfrage bricht nach 10 s ab, es läuft immer nur eine. Screensaver-Pause
  und NTP-Sprünge lösen keinen Fehlalarm aus
  ([#18](https://github.com/phobits/pi-hub/issues/18)).
- `scripts/check-freshness.py`: prüft Verbindungshinweis, Datenalter und
  Leerzustände in WebKit und Chromium mit `page.clock`; `--self-test` verlangt,
  dass das `app.js` von v0.11.4 an jedem positiven Fall scheitert
  ([#18](https://github.com/phobits/pi-hub/issues/18),
  [#20](https://github.com/phobits/pi-hub/issues/20)).

### Geändert

- Das Datenalter nennt den Tag: „Stand 15:10“, „Stand gestern 15:10“, „Stand
  12. Okt. 15:10“, aus einem anderen Jahr mit Jahreszahl, in Kalendertagen der
  konfigurierten Zeitzone. Jede Quelle meldet sich an ihrer Stelle — Wetter in
  seiner Zeile, Termine als „Termine · …“ in der Statusleiste, Spotify als
  „Spotify nicht erreichbar / zuletzt …“ —, statt eines pauschalen „Offline“. Der
  Foto-Screensaver lässt veraltetes Wetter weg. Mitternacht zählt in der
  konfigurierten Zeitzone ([#20](https://github.com/phobits/pi-hub/issues/20)).
- Statusleiste: der Timer-Chip steht immer, daneben genau ein Hinweis
  (lokaler Verbindungshinweis vor Kalenderalter), der mit Ellipse kürzt
  ([#20](https://github.com/phobits/pi-hub/issues/20)).

### Behoben

- „Keine Termine“ steht nur noch bei einem erfolgreich leeren Kalender. Nicht
  eingerichtete Quellen melden `disabled` („Kalender nicht eingerichtet“), ein
  Fehler ohne je gute Daten wird zu `error` („Termine nicht verfügbar“, „Wetter
  nicht verfügbar“, Musikleiste „nicht erreichbar“ statt still verschwunden).
  In den ersten 180 s nach dem Start bleibt ein Fehlschlag ohne Erfolg seit dem
  Start unsichtbar und wird alle 30 s wiederholt — ein Pi, der vor seinem WLAN
  hochkommt, zeigt keinen Fehler. `last_good.json` aus v0.11 lädt weiter, ohne
  einen früheren Erfolg zu erfinden ([#19](https://github.com/phobits/pi-hub/issues/19)).
- Eine lange Statusleisten-Notiz schob den Timer-Chip aus der Spalte
  ([#20](https://github.com/phobits/pi-hub/issues/20)).

## [0.11.4] - 2026-10-25

### Behoben

- Nach `systemctl stop smart-display` und `systemctl start smart-display` kommt
  der Kiosk wieder. `Requires=` reichte Stop und Restart des Backends zum Kiosk
  durch, einen Start aber nicht — das Panel blieb dunkel. Der Kiosk ist jetzt
  `WantedBy=smart-display.service`; jeder Start des Backends, auch der
  automatische nach einem Absturz, startet ihn mit. Wirkt über `install-pi.sh`
  (`systemctl enable`), nicht über `deploy-pi.sh`
  ([#17](https://github.com/phobits/pi-hub/issues/17)).

### Hinzugefügt

- `scripts/pi/check-unit-restarts.sh`: prüft auf dem Pi, dass der Kiosk
  Restart, Stop + Start und Absturz des Backends übersteht, mit Selbsttest
  ([#17](https://github.com/phobits/pi-hub/issues/17)).
- `docs/produktanalyse.md` und `docs/produktbacklog.md`: Produktanalyse und
  priorisierter Backlog.

## [0.11.3] - 2026-10-25

### Behoben

- Der Kiosk sperrt sich nicht mehr aus, wenn das Display kurz die
  HDMI-Hotplug-Leitung fallen lässt. Unter vollem KMS meldete der Kernel den
  Ausgang dann als `disconnected`, und cog scheiterte bei jedem Start mit
  „Failed to initialize DRM“ — am 2026-10-25 nach einem Deploy 9 Minuten lang,
  obwohl das Display angeschlossen war. `install-pi.sh` setzt jetzt
  `video=HDMI-A-1:1024x600@60D` in `cmdline.txt` (Sicherung daneben), weil
  `hdmi_force_hotplug` in `config.txt` unter KMS nicht wirkt; abweichender
  Wert oder abschalten über `SMART_DISPLAY_HDMI_VIDEO`
  ([#16](https://github.com/phobits/pi-hub/issues/16)).

## [0.11.2] - 2026-10-25

### Behoben

- In Lightroom bearbeitete Fotos werden auf dem Pi aktualisiert. Die
  Rendition-URL ändert sich beim Bearbeiten nicht, deshalb blieb bisher jedes
  Foto für immer in der Fassung, in der es zuerst geladen wurde. Jetzt wird pro
  Foto ein Fingerabdruck der Entwicklungseinstellungen (`payload.develop`)
  mitgeführt. Ändert er sich, wird das Foto unter neuem Dateinamen neu geladen;
  bis dahin bleibt die alte Fassung in der Rotation. Liefert Lightroom noch die
  alten Bytes, wird mit Backoff erneut versucht. Bestehende Fotos übernehmen
  den Fingerabdruck ohne Download
  ([#15](https://github.com/phobits/pi-hub/issues/15)).

### Hinzugefügt

- `scripts/sync-album.sh`: zieht das Lightroom-Album sofort komplett auf den
  Pi (neue, bearbeitete und entfernte Fotos), statt ein Foto pro 30 Minuten.
  Stoppt dafür Kiosk und Backend gemeinsam und startet beide auch bei einem
  Fehler wieder; `--dry-run` zeigt nur an
  ([#15](https://github.com/phobits/pi-hub/issues/15)).

## [0.11.1] - 2026-10-25

### Geändert

- Seitenwisch und Bildschirmschoner teilen sich eine Gestenerkennung
  (`createGestureTracker`) statt zweier Kopien. Dabei behoben: Ein Touch-Ende
  wird über die Kennung des verfolgten Fingers gefunden, und eine Geste, deren
  Ende-Ereignis nie ankam, sperrt die andere Ereignisart nach 1,5 s nicht mehr
  aus. Ein zweiter Finger bricht die Geste jetzt auch auf dem Pointer-Pfad ab,
  und eine beim Schließen des Bildschirmschoners noch laufende Geste wird
  verworfen ([#14](https://github.com/phobits/pi-hub/issues/14)).
- README gekürzt, durchgehend englisch, ohne gerätespezifische Adressen.

### Hinzugefügt

- `scripts/check-gestures.py`: prüft die Touch-Gesten in WebKit und Chromium
  gegen den Demo-Server, mit Selbsttest
  ([#14](https://github.com/phobits/pi-hub/issues/14)).

## [0.11.0] - 2026-10-25

### Hinzugefügt

- Bildschirmschoner: Ein Wisch nach links zeigt das nächste Foto, nach rechts
  das vorige; die letzten zehn Fotos bleiben dafür gemerkt
  ([#13](https://github.com/phobits/pi-hub/issues/13)).

### Geändert

- Bildschirmschoner: Ein Tipp aufs Foto beendet ihn nicht mehr. Aufgeweckt
  wird per Tipp auf die Uhr oder per Doppeltipp, im Nachtmodus wie bisher per
  Tipp irgendwo; die Uhr ohne Fotos sagt jetzt
  „Uhr antippen zum Aufwecken“. Eine Taste und ein klingelnder Timer beenden
  ihn weiterhin sofort ([#13](https://github.com/phobits/pi-hub/issues/13)).

### Behoben

- Bildschirmschoner: Der Tipp, der das Panel weckt, löst nicht mehr zusätzlich
  das Element darunter aus (etwa einen Wechsel des Uhr-Stils).

## [0.10.0] - 2026-10-24

### Hinzugefügt

- Schnellmenü: In der Spalte „Gerät“ startet der Chip „Bildschirmschoner“ den
  Screensaver sofort, ohne auf die Leerlaufzeit zu warten. Ein Tipp aufs Panel
  weckt ihn wie gewohnt, ein klingelnder Timer hat weiter Vorrang
  ([#12](https://github.com/phobits/pi-hub/issues/12)).

## [0.9.2] - 2026-10-24

### Behoben

- Lightroom-Screensaver: Das Titelbild eines geteilten Albums wurde zusätzlich
  zu den Album-Fotos als eigenes Bild gespeichert und lief damit doppelt so oft
  in der Rotation. Sobald die Share-Seite eine Album-API nennt, zählt nur noch
  deren Liste.
- Lightroom-Screensaver: Fiel die Album-API aus (Timeout, 5xx, zu große oder
  leere Antwort), blieb nur das Titelbild übrig und alle anderen gecachten
  Album-Fotos wurden gelöscht — danach lud das Gerät ein Foto pro
  Refresh-Intervall nach, bei 30 Minuten also stundenlang. Jetzt bleibt der
  Cache stehen und die Kachel geht auf `stale`.

## [0.9.1] - 2026-10-24

### Behoben

- Lokale Screensaver-Fotos werden wie die Lightroom-Bilder auf 1024×600
  normalisiert (Kopie unter `data/screensaver/local/`, das Original bleibt
  unangetastet) — ein Handyfoto in voller Auflösung kostete WPE sonst rund
  96 MB pro Überblend-Slot. Dateinamen mit `#` oder `%` funktionieren, macOS-
  `._*`-Dateien und andere Dotfiles zählen nicht mehr als Fotos, `foto.jpg` und
  `foto.png` bekommen getrennte IDs, und eine unter gleichem Namen ersetzte
  Datei wird erkannt. Die Rotation ist threadsicher. Decodiert wird im
  Provider-Thread mit Zeitbudget, ein Request decodiert höchstens ein neues
  Foto; fertige Kopien überleben Neustarts, werden atomar geschrieben und
  bleiben nach dem Ersetzen fünf Minuten abrufbar. Nicht-JPEGs über 12 Mpx
  werden übersprungen, ein neu hinzukommendes Foto mischt die laufende Runde
  nicht neu. (#5)
- Screensaver-Status: Ein leeres Lightroom-Album mit lokalen Fotos meldet `ok`
  statt `empty`; Demo-Bilder machen aus einem Abruffehler einer frischen
  Installation kein `stale` mehr. (#5)
- zram auf Raspberry Pi OS 13 (Trixie): `install-pi.sh` konfiguriert das
  mitgelieferte `rpi-swap` auf 128 MB reines zram ohne Swap-Datei auf der
  SD-Karte, statt `zram-tools` daneben zu installieren, das an jedem Boot
  scheiterte. (#6)
- CHANGELOG-Vergleichslinks ab 0.6.0 ergänzt, fehlender Tag `v0.8.0`
  nachgetragen. (#7)

## [0.9.0] - 2026-10-24

### Geändert — Homescreen v2 „Glance“

- **Homescreen neu gebaut.** Keine Karten, keine Rahmen, keine Überschriften;
  Hierarchie aus Größe, Gewicht und Abstand. Links 612 px Uhr-Bühne (300 px,
  Wortuhr/Analog 376 px), Datum „Donnerstag, 15. Oktober“, Wetter jetzt + drei
  Tage. Rechts 328 px: Statusleiste, Termine, Musik-Leiste. Konzept und
  Mockups unter `docs/konzept/homescreen-v2.md`.
- **Nächster Termin hervorgehoben** mit relativer Zeit („jetzt“, „in 48 Min“
  bis 60 Minuten); vergangene Termine abgeblendet, pro Tag bleibt höchstens
  der jüngste. Der hervorgehobene Termin zählt im Zeilenbudget doppelt
  (`compute_row_budget(section_extra_rows=…)`).
- **Zustand als Zeitstempel statt Badge**: „Stand HH:MM“ beim Wetter, „Offline ·
  Stand HH:MM“ in der Statusleiste, „Spotify · Nicht erreichbar · zuletzt HH:MM“
  in der Musik-Leiste. Die Status-Pills („Cache“, „Fehler“, „Leer“) sind weg.
- **Musik-Leiste statt Kachel**: 96 px bei Wiedergabe, 60 px im Leerlauf,
  ausgeblendet solange Spotify nicht verbunden ist. Der Timer-Chip sitzt in der
  Statusleiste statt über der Uhr.
- **Spotify-Screen**: Restzeit statt Gesamtzeit, 15-px-Zeiten, Lautstärke mit
  Symbol und Wert am Regler, Warteschlange mit Dauer (`duration_ms` im
  Queue-Payload), keine Kopfzeile. Sheet in vier Spalten (Timer · Uhr · Nacht ·
  Gerät).
- **`app.css` neu geschrieben** für genau eine Auflösung: keine Media-Queries,
  kein `clamp()`, keine `vw`. 2793 → ~2300 Zeilen, jede Größe einmal. LCD- und
  Puls-Doppelpunkt blinken nicht mehr (kein 24/7-Repaint), Flip-Ziffern tragen
  `box-shadow` statt `filter: drop-shadow`.
- Display-Größen in `Inter Display` mit Fallback auf `Inter`.
- `scripts/screenshot-states.py`: Playwright-Rendering aller Faces und Zustände
  gegen den Demo-Server (Entwicklungshilfe, kein Ship-Gate).

### Behoben

- Review-Befunde aus #4: Watchdog-Ping prüft den konfigurierten Host statt
  immer `127.0.0.1`; Ping-Kadenz `WATCHDOG_USEC/3` statt `/2`, damit ein
  verpasster Health-Probe keinen Neustart auslöst; „Timer nicht gefunden“
  liefert auf allen Timer-Routen 404 und das Frontend prüft den Status statt
  den Text; `StateStore` serialisiert pro Mutation nur noch einmal;
  `parseHhmm` spiegelt `night.parse_hhmm` exakt; `postAction`/`postJson`
  teilen sich eine Hilfsfunktion; `TimerService` liest Store und Uhr nicht
  mehr doppelt.

### Hinzugefügt

- Dauerhafte lokale Screensaver-Fotos aus `data/screensaver-local/` werden
  gemeinsam mit dem Lightroom-Cache angezeigt. Lightroom-Abgleiche und
  Deployments lassen diese nutzereigenen Dateien unangetastet.
- Die Screensaver-Auswahl mischt alle verfügbaren Fotos rundenweise. Jedes Bild
  erscheint genau einmal, bevor neu gemischt wird; direkte Wiederholungen sind
  auch am Übergang zwischen zwei Runden ausgeschlossen.
- **Schnellmenü** (Wisch nach oben oder Tipp auf den Griff am unteren Rand):
  Timer-Presets, Uhr-Stil, Nachtmodus, Neu starten/Ausschalten mit 2-s-Halten.
  Der Griff ist kein Seitenindikator — er markiert eine Fläche, die sich hochziehen
  lässt. (#2, #3)
- **Timer** (#3): bis zu drei Countdowns, persistiert in `last_good.json`
  (`DashboardState.timers`, additiv ohne Schema-Bump), Chip oben rechts im
  Hero, Restzeit im Screensaver, Vollbild-Alarm mit „Stopp“ und „+1 Min“.
  Rein visuell — das Panel hat keinen Lautsprecher. Ein nicht bestätigter
  Alarm verschwindet nach 10 Minuten. Endpunkte unter `/api/timers`.
- **Nachtfenster** (#2): `APP_NIGHT_FROM`/`APP_NIGHT_TO` (Standard 22:30–06:00)
  schalten eine gedimmte Palette und einen Screensaver ohne Fotos (dunkle Uhr auf
  Schwarz). Manuelles An/Aus im Schnellmenü, persistiert im `localStorage`.
- **Uhr über den Screensaver-Fotos** (#2): Zeit, Datum, Temperatur unten links
  als Textknoten, ein Update pro Minute.
- **Ausschalten/Neustart per Touch** (#2): `POST /api/system/{shutdown,reboot}`
  hinter `APP_ALLOW_SHUTDOWN=true` (Standard aus, der Demo-Server kann keinen
  Rechner herunterfahren) und einer sudoers-Regel für genau zwei Kommandos.
  Optional `dtoverlay=gpio-shutdown` (`SMART_DISPLAY_GPIO_SHUTDOWN=true`), damit
  Pin 5 gegen GND den gehaltenen Pi wieder weckt.
- **Dauerbetrieb** (#1): `smart-display.service` ist `Type=notify` mit
  `WatchdogSec=90`; `READY=1` erst nach dem Bind, `WATCHDOG=1` nur nach einem
  erfolgreichen lokalen `GET /health`. journald-Deckel (32 MB), Hardware-Watchdog
  (`RuntimeWatchdogSec=15`, `dtparam=watchdog=on`), zram-Swap 128 MB,
  `OOMScoreAdjust` (Backend −500, Kiosk +500). Alles über `install-pi.sh`.
- **Uhr-Hinweis** (#1): solange `systemd-timesyncd` nicht synchronisiert hat,
  steht „Uhr wird gestellt …“ unter dem Datum (`system.time_synced`).
- `scripts/measure_pi.py` (#1): Messbaseline auf dem Gerät — RAM, RSS je
  Prozess, CPU-Mittel, SD-Schreibvolumen, `/api/state`-Latenz, Restarts.
- `scripts/pi/test-panel-blank.sh` (#2): Hardware-Test, ob das Panel bei
  DPMS-Off dunkel wird.

### Geändert

- `/api/state` liefert unveränderte Polls per ETag als `304 Not Modified` ohne
  JSON-Body. Das spart dem WPE-Browser auf dem Pi JSON-Parsing und
  Re-Render, solange sich nichts geändert hat.
- `deploy-pi.sh` lässt gerätseitige Credential-Backups (`.env.*`,
  `.kiosk.env*`) bei `--delete` stehen.
- `StateStore` schreibt `last_good.json` nur noch bei inhaltlicher Änderung
  (ohne `progress_ms`, `generated_at`, `updated_at`), sonst höchstens alle
  300 s, plus `flush()` beim Beenden (SIGTERM läuft jetzt über `atexit`).
  Vorher: ein Write pro Spotify-Refresh, ~2.900 am Tag. (#1)
- `install-pi.sh` hat einen achten Schritt (journald, Watchdog, zram, sudoers).

## [0.8.0] - 2026-07-19

### Geändert

- Die QLOCKTWO-Faces tauschen die Wettervorschau gegen Rastergröße: 300 → 355 px,
  Buchstaben 22 → 26 px, es bleibt der aktuelle Wert. Das Raster ist quadratisch
  und damit höhen-, nicht breitengebunden — die Chip-Reihe war die einzige Höhe,
  die zu holen war. Eine Wortuhr wird gelesen, nicht wie Zeiger überflogen; dort
  ist Größe unmittelbar Lesbarkeit.
- Die Analoguhr wächst aus demselben Grund von 245 auf 287 px.
- Die Spotify-Kachel im Leerlauf ist 180 statt 96 px hoch, mit dem Play-Glyph
  neben statt über dem Label und zentriertem Inhalt. Sie ist ein beschrifteter
  Knopf, kein leeres Feld — die flache Variante stammte noch aus der Zeit, als
  dort „Keine aktive Wiedergabe“ stand. Nebeneffekt: Die Termine-Karte bekommt
  nicht länger Fläche zugewiesen, die sie bei wenigen Terminen nicht füllen kann.
- `scripts/deploy-pi.sh` startet die systemd-Units nur noch, wenn der rsync
  tatsächlich etwas übertragen hat, und kennt `--force-restart`. Doku, Tests und
  `*.md` sind vom Sync ausgeschlossen, ein reiner Doku-Ship lässt das Panel also
  an. Exit-Code `3` bedeutet: Pi nicht erreichbar, nichts deployed.
- `.kiosk.env` steht jetzt in `.gitignore`. Die Datei lebt nur auf dem Gerät,
  aber eine Kopie im Repo würde `git add -A` mitnehmen.

Alle sechs Watch-Faces auf 1024×600 gegen Clipping geprüft: 30 px Restluft bei
der Analoguhr als knappstem Fall, bis 185 px bei `pulse`.

## [0.7.0] - 2026-07-19

### Geändert

- Die UI ist auf **Inter** umgestellt (`fonts-inter`, neu in `install-pi.sh`),
  mit Noto Sans Display als Fallback. Grund war kein Geschmack: Noto Sans Display
  liefert nur Regular und Bold, also rendert jedes `font-weight` zwischen 500 und
  700 als Fett. Die UI wirkte deshalb durchgehend klotzig, und „weniger fett" war
  schlicht nicht einstellbar.
- Gewichte gestaffelt: 700 nur noch bei Uhr und Temperatur, 600 für Überschriften
  und mittelgroße Labels, 500 für kleinen Sekundärtext, 400 für Fließtext.
  Überschriften haben jetzt ein explizites Gewicht — sie sind `<h1>`/`<h2>` und
  liefen vorher auf den Browser-Default *bold*, ohne dass eine Deklaration im
  Stylesheet darauf hingedeutet hätte.
- Negatives Tracking nur noch oberhalb ~40 px. Bei 14–16 px zieht es auf diesem
  Panel die Punzen zu.
- Uhrzeiten, Temperatur, Vorschauwerte und die Lautstärkeanzeige laufen auf
  Tabellenziffern, damit sich ändernde Werte das Layout nicht verschieben.
- Termine sind luftiger: Zeilenabstand 6→10 px, Padding 9→13 px, Titel 16→18 px,
  Uhrzeit 14→16 px. Das kostet auf 1024×600 einen Tag — bewusst, weil
  Lesbarkeit aus 1–2 m auf diesem Panel die knappere Ressource ist.

### Behoben

- Bei Gleichstand kürzte `compute_row_budget` den **ersten** Abschnitt. Da
  Abschnitte chronologisch kommen und bei einem Termin pro Tag alle gleich groß
  sind, fiel damit ausgerechnet *heute* weg, während übermorgen stehen blieb.
  Gekürzt wird jetzt von hinten.
- `<button>` erbt die Dokumentschrift nicht, sondern fällt auf die UA-Schrift
  zurück — auf dem Pi eine Familie mit nur Regular und Bold. Sämtliche
  Picker-Buttons wären damit weiter fett gelaufen. Einmal global gesetzt statt
  pro Button-Regel kompensiert.
- Die Zeitspalte der Termine war mit 92 px zu schmal: `09:00–10:30` misst bei
  16px/600 mit Tabellenziffern ~99 px und malte über den Spaltenrand hinaus in
  den Abstand zum Titel. Jetzt 104 px.
- `test_section_can_be_trimmed_to_zero_and_drops_label` kürzte nie etwas auf
  null — die Fixture ergab immer `[1,1,1]` und die Assertions waren zu locker,
  um das zu bemerken. Der Pfad ist jetzt tatsächlich abgedeckt.

## [0.6.0] - 2026-07-19

### Geändert

- Homescreen-Aufteilung gedreht: links **2/3** (Uhr, Datum, Wetter), rechts
  **1/3** (Termine, Spotify). Vorher 38/62 zugunsten der Termine. Ein Termin
  besteht aus Uhrzeit und kurzem Titel und brauchte die 613 px nie; die Uhr ist
  die Kernfunktion aus 1–2 m. Die Hero-Innenfläche wächst von 323 px auf 605 px.
- Uhr und Wetter entsprechend vergrößert (Flip-Ziffern 72→132 px breit,
  Temperatur 44→64 px, Vorschau-Chips größer). Die Clamp-Maxima greifen bei
  genau 1024 px, wie im bestehenden Idiom.
- Die Spotify-Kachel auf dem Homescreen ist jetzt reine Anzeige: vollflächiges
  Artwork mit Scrim, Titel, Interpret und ein Fortschrittsbalken. Die gesamte
  Kachel ist tippbar und öffnet den Spotify-Screen — auch im Leerlauf, wo sie
  „Musik starten“ zeigt. Bei laufender Session 250 px hoch, im Leerlauf 96 px.
- Termintitel sind einzeilig mit Ellipse. Zweizeilig hätte das Zeilenbudget in
  der schmalen Spalte auf 4 gedrückt, wodurch die „größten Abschnitt zuerst
  kürzen“-Regel **heute** komplett verworfen hätte.
- Zustand der rechten Spalte läuft über vererbte Custom Properties statt über
  konkurrierende Zustands-/Größenselektoren.

### Entfernt

- Transport-Controls, Lautstärkeregler, Geräte-Badge, Status-Badge und die
  Zeitangaben von der Homescreen-Spotify-Kachel. Alles davon liegt auf Screen 2.
  Das Geräte-/Playlist-Overlay wird dadurch über Screen 2 → „Musik wählen“
  erreicht. Fehler bleiben auf dem Homescreen sichtbar: Die Artist-Zeile fällt
  auf die Fehlermeldung des Snapshots zurück.

### Behoben

- Das Zeilenbudget des Kalenders war in genau dem Layout wirkungslos, für das es
  geschrieben wurde: `fit-content(48%)` machte die Kalenderzeile inhaltsabhängig,
  die vor der Messung geleerte Liste kollabierte, und der Null-Höhen-Fallback
  rendert alle Termine in eine überlaufende Box. Beide Grid-Zeilen sind jetzt
  inhaltsunabhängig, zusätzlich wird vor dem Leeren gemessen.
- `rowUnit` ignorierte den Flex-Gap der Liste (`offsetHeight` enthält ihn nicht),
  wodurch das Budget bei mehreren Zeilen überzeichnete. Vorher vom
  `fit-content`-Fehler verdeckt.
- Die QLOCKTWO-Faces liefen ~11 px über und wurden von `overflow: hidden`
  beschnitten. Ihr Raster ist quadratisch und damit höhengebunden — der neue
  300-px-Deckel behebt das.
- Eine Wischgeste, die auf dem bereits aktiven Screen endete, unterdrückte den
  synthetischen Klick nicht. Mit der großen Spotify-Kachel hätte ein solcher
  Fehlwisch navigiert.
- `.spotify-artwork` wurde in der Kiosk-Media-Query nie wirksam, weil die
  Zustandsregel höher spezifisch war. Mit den alten Regeln entfallen. Die
  Kachelhöhe läuft jetzt über ein `--tile-h-idle`/`--tile-h-active`-Paar, das ein
  Breakpoint nicht mehr halb definieren kann — Media-Queries erhöhen die
  Spezifität nicht, weshalb dieselbe Falle sonst sofort wieder zuschnappt.

## [0.5.1] - 2026-07-19

### Behoben

- Zurückwischen vom Spotify-Screen funktionierte auf dem Gerät nicht. Die
  Geste ist jetzt gegen Engine-Unterschiede gehärtet, statt Pointer-Events
  in Blink-Semantik vorauszusetzen:
  - Bricht die Engine die Geste ab (`pointercancel`/`touchcancel`, weil sie
    den Touch für eigenes Scrollen oder eine Navigationsgeste übernimmt),
    wird der Wisch trotzdem ausgeführt, sofern er die Schwelle schon
    überschritten hatte. Vorher wurde er ersatzlos verworfen.
  - Touch-Events als zweiter Pfad, falls Pointer-Events für Touch
    unvollständig sind. Die Geste wird an die zuerst feuernde Familie
    gebunden, kann also nicht doppelt ausgelöst werden.
  - `SWIPE_MAX_MS` von 800 ms auf 1500 ms. Ein überlegter Wisch am
    Wandpanel ist langsamer als ein Handy-Flick.

## [0.5.0] - 2026-07-19

### Entfernt

- Die Seitenindikatoren. Sie waren vertikal gestapelt, obwohl horizontal
  geblättert wird, und zeigten nichts, was der Inhalt nicht ohnehin sagt.
  Mit ihnen fällt `--shell-gutter` weg — eine Kopplung an zwei unabhängig
  justierbare Grid-Splits, die zweimal in Folge repariert werden musste.

### Geändert

- Der Wisch startet jetzt überall, auch über Buttons und Karten: Ein
  horizontaler Zug blättert, ein Tipp löst weiterhin das getroffene Element
  aus. Ausgenommen bleiben die Regler, die die horizontale Achse selbst
  brauchen. Vorher blockierte jeder `button` die Geste — deshalb stand im
  README wörtlich „swipe on a non-interactive part".
- `setPointerCapture` auf der Stage entfällt. Pointer-Events blubbern ohnehin
  hoch, und ein Capture auf dem Vorfahren leitet die Compat-Maus-Events um,
  was Taps auf den jetzt wischbaren Buttons verschluckt hätte.

## [0.4.1] - 2026-07-19

### Behoben

- Die Seitenpunkte saßen auf beiden Screens auf einer Kartenkante statt in der
  Spaltenrinne. Ursache: Home (`0.76fr/1.24fr`) und Spotify-Screen
  (`0.78fr/1.22fr`) haben unterschiedliche Aufteilungen, die Punkte hängen aber
  absolut positioniert am gemeinsamen `.screen-stage` — ein einzelner Wert kann
  nicht für beide stimmen. `--shell-gutter` wird jetzt über
  `[data-active-screen]` pro Screen gesetzt (Home 38,1 %, Spotify 39,1 %);
  gemessen sitzen beide exakt mittig in der 12px-Rinne.

## [0.4.0] - 2026-07-18

### Hinzugefügt

- Zweiter Screen: vollflächige Spotify-Steuerung, erreichbar per Wisch oder
  Seitenpunkt. Großes Artwork, Scrubbing, Transport- und Lautstärkeregler
  (synchron mit dem Homescreen) sowie die nächsten vier Titel der Warteschlange.
  Beide Screens liegen im selben Dokument — kein Router, kein zweiter Seitenaufruf.
- `POST /api/spotify/seek` und `GET /api/spotify/queue`, beide loopback-geschützt.
  Die Warteschlange wird nur geladen, solange der Spotify-Screen sichtbar ist, und
  fällt bei Upstream-Fehlern auf das letzte gute Ergebnis zurück — begrenzt durch
  `_QUEUE_STALE_MAX_AGE_SECONDS`, damit keine stundenalten Titel als aktuell gelten.
- Podcast-Unterstützung: `refresh()` sendet `additional_types=episode`. Ohne diesen
  Parameter liefert Spotify `item: null` für Episoden — laufende Podcasts wurden
  dadurch als „Keine aktive Wiedergabe" angezeigt.

### Geändert

- Der Screensaver setzt die UI immer auf den Homescreen zurück.
- `/api/state` wird pro Sektion dedupliziert, statt über den gesamten State — ein
  Spotify-Update baut Wetter und Kalender nicht mehr neu auf.
- `last_good.json` wird kompakt statt eingerückt geschrieben (weniger SD-Karten-Writes).
- Chromium-Kiosk startet mit zusätzlichen Flags gegen Hintergrund-Netzwerkverkehr,
  Erstlauf-Dialoge und Benachrichtigungen.

### Behoben

- Kalender: Das Zeilenbudget wurde nach einem Spotify-Layoutwechsel nicht neu
  gemessen, wodurch Termine hinter ausgeblendeten Scrollbalken verschwanden.
- Kalender ließ sich nicht mehr per Touch scrollen (`touch-action: none` auf dem
  Screen-Container statt `pan-y`).
- Waitress läuft wieder mit vier Threads: Beim Öffnen der Geräteauswahl laufen zwei
  Spotify-Requests parallel, die sich denselben Host-Lock teilen — mit zwei Threads
  blockierten sie den `/api/state`-Poll und die Screensaver-Routen.
- Eine leere zwischengespeicherte Warteschlange zeigte die Statuszeile
  „zuletzt erfolgreich geladen" als Listeninhalt.
- Der Fortschrittsbalken sprang bei jedem Pause-Tap um bis zu ein Poll-Intervall
  zurück; die optimistische Aktualisierung übernimmt jetzt die interpolierte Position.
- Ein Seek wird verworfen, wenn der Titel während des Ziehens wechselt; Skips setzen
  den Seek-Hold zurück.
- Die Klick-Unterdrückung nach einem Wisch schluckte bis zu 500 ms lang echte Taps —
  jetzt einmalig mit 150 ms Rückfallgrenze.
- Fortschrittsanzeige und analoger Sekundenzeiger laufen nur noch auf dem sichtbaren
  Screen.
- Der Seek-Regler übernimmt die Regeln des Lautstärkereglers und damit die
  1024×600-Größen, die ihm fehlten.
- Die Seitenpunkte folgen der Spaltenaufteilung über `--shell-gutter`, statt einem
  fest verdrahteten Prozentwert, der nur zum Kiosk-Breakpoint passte.
- Genau ein `<main>` pro Dokument; die Screen-Container sind einfache `div`s.

## [0.3.1] - 2026-06-02

### Behoben

- Connect-Lautstärke wird schon bei `input` übernommen, nicht erst bei `change` —
  auf dem Touchpanel kam sonst oft gar kein `change` an.

## [0.3.0] - 2026-06-02

### Hinzugefügt

- Wiedergabe lässt sich aus dem Auswahl-Overlay heraus direkt auf einem
  Connect-Lautsprecher starten. Benötigt den Scope `playlist-read-private` —
  bei älteren Refresh-Tokens `scripts/spotify-auth.py` erneut ausführen.

## [0.2.2] - 2026-06-02

### Behoben

- Lautstärkeregler zentriert und bei Smartphone-Ausgabe deaktiviert, weil Spotify
  dort keine Fernsteuerung der Lautstärke erlaubt.

## [0.2.1] - 2026-06-02

### Geändert

- Rechte Spalte neu gewichtet: Termine kürzer, Spotify größer, sobald eine
  steuerbare Session läuft.

## [0.2.0] - 2026-06-02

### Hinzugefügt

- `scripts/spotify-auth.py` als OAuth-Helfer zum Erzeugen des Refresh-Tokens.
- Gehärtetes Pi-Setup: robusterer `install-pi.sh`-Bootstrap und Kiosk-Start.

### Geändert

- UI-Optimierung für 1024×600: kompaktere Kalenderzeilen, überarbeitetes
  Spotify-Layout, angepasste Typografie.
- Der Frontend-Poll ist vom Spotify-Refresh entkoppelt — `/api/state` ist
  prozessintern und damit billig, der Upstream-Refresh bleibt langsam.

## [0.1.0] - 2026-04-08

Erste Version. Nie getaggt; entstanden zwischen dem 2026-04-08 und 2026-04-15.

### Hinzugefügt

- Smart Display für Raspberry Pi Zero 2 W an einem 1024×600-Touchpanel im
  Kioskmodus: einzelner Flask-Prozess, serverseitig gerendertes HTML und
  Vanilla-JS ohne Build-Schritt.
- Provider für Wetter (Open-Meteo), Kalender (CalDAV/ICS), Spotify und
  Lightroom-Screensaver, jeder als eigener `ScheduledJob` mit eigenem Intervall.
- `StateStore` als einzige schreibbare Zustandsquelle, mit `last_good.json` und
  Schema-Versionierung samt Quarantäne bei Mismatch.
- Sechs Hero-Uhren: `flip`, `lcd`, `pulse`, `qlocktwo`, `qlocktwo-ooe` (oberöster-
  reichischer Dialekt) und `analog`. Auswahl persistiert im `localStorage`.
- Screensaver mit Crossfade, Pause-Gruppen im Scheduler und TTL-Watchdog, damit ein
  abgestürztes Frontend das Polling nicht dauerhaft anhält.
- Sicherheitsgrenzen: POSTs nur von Loopback, Waitress fest auf `127.0.0.1`, lauter
  Abbruch bei abweichendem Bind.
- `install-pi.sh` plus systemd-Units für Backend und Chromium-Kiosk.

[Unreleased]: https://github.com/phobits/pi-hub/compare/v0.24.0...HEAD
[0.24.0]: https://github.com/phobits/pi-hub/compare/v0.23.0...v0.24.0
[0.23.0]: https://github.com/phobits/pi-hub/compare/v0.22.0...v0.23.0
[0.22.0]: https://github.com/phobits/pi-hub/compare/v0.21.0...v0.22.0
[0.21.0]: https://github.com/phobits/pi-hub/compare/v0.20.0...v0.21.0
[0.20.0]: https://github.com/phobits/pi-hub/compare/v0.19.1...v0.20.0
[0.19.1]: https://github.com/phobits/pi-hub/compare/v0.19.0...v0.19.1
[0.19.0]: https://github.com/phobits/pi-hub/compare/v0.18.0...v0.19.0
[0.18.0]: https://github.com/phobits/pi-hub/compare/v0.17.0...v0.18.0
[0.17.0]: https://github.com/phobits/pi-hub/compare/v0.16.0...v0.17.0
[0.16.0]: https://github.com/phobits/pi-hub/compare/v0.15.0...v0.16.0
[0.15.0]: https://github.com/phobits/pi-hub/compare/v0.14.1...v0.15.0
[0.14.1]: https://github.com/phobits/pi-hub/compare/v0.14.0...v0.14.1
[0.14.0]: https://github.com/phobits/pi-hub/compare/v0.13.1...v0.14.0
[0.13.1]: https://github.com/phobits/pi-hub/compare/v0.13.0...v0.13.1
[0.13.0]: https://github.com/phobits/pi-hub/compare/v0.12.2...v0.13.0
[0.12.2]: https://github.com/phobits/pi-hub/compare/v0.12.1...v0.12.2
[0.12.1]: https://github.com/phobits/pi-hub/compare/v0.12.0...v0.12.1
[0.12.0]: https://github.com/phobits/pi-hub/compare/v0.11.4...v0.12.0
[0.11.4]: https://github.com/phobits/pi-hub/compare/v0.11.3...v0.11.4
[0.11.3]: https://github.com/phobits/pi-hub/compare/v0.11.2...v0.11.3
[0.11.2]: https://github.com/phobits/pi-hub/compare/v0.11.1...v0.11.2
[0.11.1]: https://github.com/phobits/pi-hub/compare/v0.11.0...v0.11.1
[0.11.0]: https://github.com/phobits/pi-hub/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/phobits/pi-hub/compare/v0.9.2...v0.10.0
[0.9.2]: https://github.com/phobits/pi-hub/compare/v0.9.1...v0.9.2
[0.9.1]: https://github.com/phobits/pi-hub/compare/v0.9.0...v0.9.1
[0.9.0]: https://github.com/phobits/pi-hub/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/phobits/pi-hub/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/phobits/pi-hub/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/phobits/pi-hub/compare/v0.5.1...v0.6.0
[0.5.1]: https://github.com/phobits/pi-hub/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/phobits/pi-hub/compare/v0.4.1...v0.5.0
[0.4.1]: https://github.com/phobits/pi-hub/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/phobits/pi-hub/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/phobits/pi-hub/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/phobits/pi-hub/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/phobits/pi-hub/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/phobits/pi-hub/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/phobits/pi-hub/releases/tag/v0.2.0
[0.1.0]: https://github.com/phobits/pi-hub/commits/v0.2.0
