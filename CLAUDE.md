# CLAUDE.md · BCE Vereinsnews

Dieses Repo enthält die E-Mail-Newsletter des **Basketball Club Erfurt e.V.** (BCE, #bcerfurt). Verantwortlich ist Alex Hüller, 1. Vorsitzender. Claude baut jede neue Mail hier mit `werkzeug/build.py`, prüft sie mit `werkzeug/qa.py` und pusht sie nach `ausgaben/`. Alex fügt die fertige HTML-Datei per Copy & Paste in Gmail ein und verschickt sie.

Sprache im Chat mit Alex und in allen Texten: **Deutsch**.

## Repo-Aufbau

| Ordner / Datei | Inhalt |
|---|---|
| `assets/` | Bilder, .ics und sonstige Dateien, die die Mails öffentlich laden (`https://raw.githubusercontent.com/weblokks/bce_newsletter/main/assets/<datei>`). **Nie umbenennen oder löschen**, verschickte Mails verweisen darauf. Das Repo muss öffentlich bleiben. |
| `ausgaben/<JJJJ-MM-thema>/` | Fertige Versanddatei je Ausgabe, genau so, wie sie verschickt wurde. |
| `werkzeug/build.py` | Generator für alle Ausgaben (Inhalte, Bausteine, Design-Tokens). |
| `werkzeug/qa.py` | Prüfung: Links, Alt-Texte, Gedankenstriche, Größe, Renderings (Desktop, Handy 375 px, Bilder aus, Dark Mode, Überlänge). |
| `werkzeug/antrag_pdf.py` | Erzeugt PDF-Dokumente (z. B. Anträge) im Vereinsdesign. |
| `BCE_Newsletter_Styleguide.md` | Verbindlicher Style Guide. Bei Widersprüchen gilt der Style Guide. |

## Neue Ausgabe bauen

1. In `werkzeug/build.py` einen Eintrag in `ISSUES` anlegen:
   ```python
   "kurzname": dict(
       slug="JJJJ-MM-thema",
       file="BCE_JJJJ-MM_Titel",
       campaign="JJJJ-MM-thema",
       subject="…",          # max. ca. 50 Zeichen, wichtigste Info vorn
       preheader="…",        # 60 bis 100 Zeichen, ergänzt den Betreff
       assets=("bce-logo-header.png", …),
   ),
   ```
2. Eine Funktion `content_kurzname(b, t)` schreiben und in `CONTENT` eintragen. Vorlage für Aufbau und Bausteine ist `content_feueralarm` (Mitteilung) bzw. `content_dezember` (Neues aus dem #bcerfurt).
3. Bauen und prüfen (aus `werkzeug/`):
   ```bash
   python3 build.py ../ausgaben/_build kurzname
   python3 qa.py ../ausgaben/_build/versand/<file>.html
   ```
   `qa.py` darf keine Fehlerzeilen ausgeben (die Treffer `[if mso]`/`[endif]` sind normal). `scrollWidth` muss bei 375 px Breite 375 sein.
4. Neue Bilder vorher nach `assets/` legen (JPG, Anzeige 484 px breit in Boxen, Datei in doppelter Breite, unter 200 KB).
5. Versanddatei nach `ausgaben/<slug>/` kopieren, `ausgaben/_build/` und `werkzeug/qa/` nicht committen, dann committen und pushen.
6. Alex im Chat kurz sagen: Betreff, Dateipfad, was er vor dem Versand prüfen muss.

Vor jeder Änderung an `build.py` sicherstellen, dass ältere Ausgaben unverändert bleiben: `python3 build.py ../ausgaben/_build feueralarm` muss byte-gleich mit `ausgaben/2026-11-feueralarm/…html` sein (`cmp`).

## Design (einzige Vorlage)

Verbindlich ist die Mitteilung **„Feueralarm in der Halle am Südpark“ vom 13.11.2026** (`ausgaben/2026-11-feueralarm/`). Nur Versandmodus `send`, Theme `B` (Hallenlicht).

* Cyan-Streifen, dunkler Kopf `#171717` mit Logo-PNG aus `assets/` und Claim „Ehrlich. Sportlich. Cool.“
* Weiße Fläche: rotes Label über H1, Anrede „Liebe Mitglieder, liebe Eltern,“, Boxen mit roter Kante links (Label, Zwischenüberschrift, Text, optional ein Button).
* Seit Dezember 2026: Jedes Thema beginnt mit einem pinken Themenbalken `topic(b, "…")` (`#C5003E`), alle Buttons sind schwarz (`#171717`, Standard in `build.py`). Ältere Ausgaben tragen in `ISSUES` `button="#EA2127"`, damit sie byte-gleich bleiben. Vorlage: `content_dezember`.
* Nummernlisten mit zweistelligen roten Nummern für Regeln, Tagesordnung, Aufgaben.
* Abschluss: ein persönlicher Satz, „Sportliche Grüße“, **Alexander Hüller**, „1. Vorsitzender, für den Vorstand des BC Erfurt“.
* Dunkler Fuß mit Links, Abmeldelink, Postanschrift, Impressum, Datenschutz.
* Keine Titelbilder, kein „Im Browser ansehen“, keine Web-Version, keine Webfonts in Mails.
* Alles inline, Tabellenlayout, 600 px. Keine Media Queries (Gmail entfernt `<style>` beim Einfügen).

## Textregeln

* Ansprache **Du/Ihr**, herzlich, konkret, keine Floskeln. Höchstens ein Ausrufezeichen pro Mail.
* **Keine Gedankenstriche**: keine freistehenden „-“, „–“ oder „—“ als Satzzeichen. Zeiträume mit „bis“ („10:00 bis 12:00 Uhr“). Das gilt auch für Antworten an Alex.
* Datum mit Wochentag ausschreiben („Samstag, 5. Dezember 2026“). Wochentag immer per Python prüfen.
* Geschützte Leerzeichen setzt `build.py` automatisch (Datum, PLZ, §, €, %, „E‑Mail“).
* Amtsbezeichnungen wie in der Satzung. Satzungstexte und Beschlussvorschläge immer **wörtlich** übernehmen und nach dem Bauen gegen die Quelle prüfen.
* Keine Fakten erfinden. Was nicht aus Alex' Angaben, der Satzung, bcerfurt.de oder den Vereinskanälen belegt ist, weglassen oder nachfragen.
* Fotos von Kindern und Jugendlichen nur mit Einwilligung; fremde Fotos nur mit Bildnachweis und nach Rückfrage.

## Versand (macht Alex)

* Absender „#bcerfurt | Alex Hüller“ <alex@bcerfurt.de>, An: Info-Adresse des Vereins, alle Empfänger in **BCC**.
* Versanddatei in Chrome öffnen, Cmd+A, Cmd+C, in Gmail einfügen, Testmail an sich selbst.
* Dateien wie PDFs lädt Alex teils ins CMS hoch (`https://cms.p-ww8cu3.project.space/assets/<id>`). Vor dem Verlinken abrufen und Inhalt prüfen.

## Vereinsdaten

| | |
|---|---|
| Verein | Basketball Club Erfurt e.V., Leipziger Straße 71, 99085 Erfurt, gegründet 2011 |
| Kontakt | vorstand@bcerfurt.de, info@bcerfurt.de, bcerfurt.de |
| Kanäle | instagram.com/bcerfurt, tiktok.com/@bcerfurt |
| Halle Südpark | Sporthalle am Südpark, Johann-Sebastian-Bach-Straße 7, 99096 Erfurt |
| LSB | Landessportbund Thüringen, Werner-Seelenbinder-Straße 1, 99096 Erfurt (Seminarraum 129) |

Vorstand (Stand nach der Mitgliederversammlung am 05.12.2026, dort 1. und 2. Vorsitz und Sportbeauftragter wiedergewählt; die Satzungsänderung zum Kinderschutz in § 2 gilt mit Eintragung ins Vereinsregister): 1. Vorsitzender Alexander Hüller, 2. Vorsitzender Marc Reimschüssel, Kassenwartin Theresia Piszczan, Schriftführer David Bretschneider, Sportbeauftragter Aaron Rommeley, Schiedsrichterbeauftragter Maximilian Paul Reymann. Rechnungsprüfer: Tanja Schäffner, Marko Fliege. Gewählt wird im Wechsel für je zwei Jahre (2025: Kassenwart, Schriftführer, Schiedsrichterbeauftragter, Rechnungsprüfer; 2026: 1. und 2. Vorsitz, Sportbeauftragter).

Satzung (Stand 2021), wichtig für Einladungen:
* § 5: Vorstand aus sechs Ämtern, Amtszeit zwei Jahre.
* § 7, § 10 Nr. 4: Wirtschaftsausschuss (Kassenwart und zwei Beisitzer), alle zwei Jahre zu wählen.
* § 10: Einladung zur Mitgliederversammlung in Textform, **mindestens zwei Wochen vorher**, mit Zeit, Ort und Tagesordnung. Vertretung per schriftlicher Vollmacht möglich.
* § 11: einfache Mehrheit; für Mitglieder unter 18 stimmt der gesetzliche Vertreter; Satzungsänderung 2/3 der anwesenden Mitglieder.
* § 15: zwei Rechnungsprüfer. § 16: Satzungsänderungen beantragt der Vorstand oder 1/3 der Mitglieder.

## Werkzeuge einrichten

```bash
pip install playwright pillow --break-system-packages   # falls nötig, Chromium ist meist vorhanden
# Schriften für antrag_pdf.py (einmalig, Ordner werkzeug/fonts nicht committen):
mkdir -p werkzeug/fonts && cd werkzeug/fonts
npm pack @fontsource/anton@5.3.0 @fontsource/inter@5.3.0
for f in *.tgz; do tar xzf "$f" && mv package "${f%.tgz}"; done
```

Instagram-Bilder (z. B. aus „Meet the Vorstand“-Reels) lassen sich nicht direkt herunterladen. Bewährt hat sich: Beitrag in Claude in Chrome öffnen, Bild als Blob in voller Höhe anzeigen, mit `zoom` und `save_to_disk` aufnehmen, mit Pillow zuschneiden (Untertitel aus Videos wegschneiden) und als JPG nach `assets/` legen.

## Commits

Kurze deutsche Commit-Nachricht nach dem Muster „Vereinsnews Dezember 2026: Neujahrszock, Mitgliederversammlung, Meet the Vorstand“. Nur Dateien unter `assets/`, `ausgaben/`, `werkzeug/` und die Doku committen, keine Build- oder QA-Ordner.
