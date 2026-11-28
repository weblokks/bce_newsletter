# BC Erfurt · Vereinsnews Style Guide

Version 2.1 · Stand 28.11.2026 · Verantwortlich: Alexander Hüller

## 0. Einzige Designvorlage

**Verbindliche Vorlage ist die Mitteilung „Feueralarm in der Halle am Südpark“ vom 13.11.2026** (`ausgaben/2026-11-feueralarm/` im Repo weblokks/bce_newsletter). Jede neue Mail wird mit `werkzeug/build.py` im Versandmodus `send` gebaut und sieht genauso aus. Andere Varianten (Nachtspiel, Web-Version, Gmail-Kopiervorlage mit Schriftzug, Titelbilder) werden nicht mehr verwendet.

**Seit Dezember 2026 gilt zusätzlich:** Jedes Thema beginnt mit einem pinken Themenbalken, alle Buttons sind schwarz. Vorbild dafür ist „Neues aus dem #bcerfurt“ vom 29.11.2026 (`ausgaben/2026-12-neues-aus-dem-bcerfurt/`). Ältere Ausgaben bleiben, wie sie verschickt wurden.

## 1. Absender und Kopfdaten

| Feld | Festlegung (wie Mail vom 13.11.2026) |
|---|---|
| Absender | „#bcerfurt \| Alex Hüller“ · alex@bcerfurt.de |
| An | Info-Adresse des Vereins |
| BCC | alle Empfänger |
| Betreff | max. 50 Zeichen, die wichtigste Info vorn, kein Ausrufezeichen |
| Versand | HTML-Datei in Chrome öffnen, alles markieren, kopieren, in Gmail einfügen |

## 2. Aufbau jeder Mail

1. Cyan-Streifen 6 px, darunter dunkler Kopf `#171717` mit Logo-PNG links (`assets/bce-logo-header.png`, 220 × 42 px) und Claim „Ehrlich. Sportlich. Cool.“ rechts.
2. Weiße Inhaltsfläche: Label (rot, Großbuchstaben) über H1, z. B. „Mitteilung des Vorstands“ / „Einladung zur Mitgliederversammlung“.
3. Anrede „Liebe Mitglieder, liebe Eltern,“ und Einleitung.
4. Jedes neue Thema beginnt mit einem Themenbalken (weiße Überschrift auf BCE Pink). Unterabschnitte innerhalb eines Themas mit H2. Trennlinien entfallen, der Balken trennt die Themen.
5. Boxen mit roter Kante links: Label + Zwischenüberschrift + Text, optional Button. Steht die Box direkt unter einem Themenbalken, entfällt die Zwischenüberschrift.
6. Abschluss: ein persönlicher Satz, „Sportliche Grüße“, **Alexander Hüller**, „1. Vorsitzender, für den Vorstand des BC Erfurt“.
7. Dunkler Fuß: Vereinsname, bcerfurt.de · Instagram · TikTok · vorstand@bcerfurt.de, Grund des Empfangs mit „Vereinsnews abbestellen“, Postanschrift, Impressum · Datenschutz.

Keine Titelbilder, kein „Im Browser ansehen“. Fotos nur, wenn sie inhaltlich nötig sind, dann aus `assets/` im Repo.

## 3. Farben

| Name | Hex | Einsatz |
|---|---|---|
| Court Schwarz | `#171717` | Kopf, Fuß, Überschriften, Buttons |
| BCE Pink | `#C5003E` | Themenbalken (Pantone 1935 C, Corporate Design) |
| BCE Rot | `#EA2127` | Akzentkanten, Nummern |
| Rot dunkel | `#C8161C` | Labels und Links auf Weiß |
| BCE Cyan | `#11AFCC` | nur Kopfstreifen |

Flächen: Außen `#EBEBEB`, Inhalt `#FFFFFF`, Box `#F6F6F6`, Text `#222222`, Nebentext `#525252`, Linie `#E0E0E0`.

## 4. Schrift

| Rolle | Stack | Größe / Zeile |
|---|---|---|
| H1 | `Impact, 'Arial Narrow Bold', 'Arial Narrow', 'Roboto Condensed', 'sans-serif-condensed', Arial, sans-serif` | 36 / 40, Großbuchstaben |
| Themenbalken | wie H1, weiß auf Pink, Innenabstand 12 / 16 px | 24 / 28 |
| H2 | wie H1 | 28 / 32 |
| Box-Überschrift | wie H1 (als H2 ausgezeichnet) | 22 / 26 |
| Fließtext | `Arial, Helvetica, sans-serif` | 16 / 24 |
| Boxtext | Arial | 15 / 23 |
| Hinweise | Arial | 14 / 21, 13 / 19 |
| Label | Arial fett, Sperrung 1,5 px, Großbuchstaben | 12 / 16 |

Hausschriften (SCHABO, Inter, Anton) nur in PDFs, nie in Mails.

## 5. Bausteine (aus der Vorlage)

| Baustein | Regel |
|---|---|
| Nummernliste | Nummer zweistellig in Rot (Impact 22 px), daneben fette Kernaussage und Erläuterung; für Regeln, Tagesordnung, Beschlusspunkte |
| Info-Box | Wann, Wo (mit Kartenlink), Stimme |
| Frist-Box | Label mit Datum („Bis Sonntag, 22. November“), Zwischenüberschrift, Auftrag |
| Zitat | Wortlaut (z. B. Satzungstext) kursiv in grauer Fläche mit roter Kante |
| Themenbalken | `topic(b, "…")` in `build.py`: volle Breite, BCE Pink, weiße H2; leitet jedes Thema ein |
| Button | Schwarz `#171717`, weiße Schrift, 13 px fett, Großbuchstaben, max. drei bis vier Wörter |

## 6. Dateien und Links

* PDFs, .ics und Bilder liegen in `assets/` im öffentlichen Repo und werden über `https://raw.githubusercontent.com/weblokks/bce_newsletter/main/assets/…` verlinkt. Dateien dort nie umbenennen oder löschen.
* PDF-Dokumente im Vereinsdesign baut `antrag_pdf.py` (A4, Kopf wie die Mail, Schriften Anton und Inter).
* Jeder Link führt auf `https://` oder `mailto:`. Links auf bcerfurt.de mit UTM-Parametern.

## 7. Text

* Ansprache Du/Ihr. **Keine Gedankenstriche**, keine freistehenden „-“ oder „–“. Zeiträume mit „bis“.
* Konkret statt Floskeln, höchstens ein Ausrufezeichen pro Mail.
* Amtsbezeichnungen wie in der Satzung. Satzungstexte und Beschlussvorschläge immer im Wortlaut.
* Einladungen zur Mitgliederversammlung: Textform, mindestens zwei Wochen vorher, mit Zeit, Ort und Tagesordnung (§ 10); Satzungsänderungen als eigener Tagesordnungspunkt mit Wortlaut.

## 8. Prüfung vor dem Versand

`python3 qa.py <datei>` (Links, Alt-Texte, Gedankenstriche, Größe, Handy, Bilder aus, Dark Mode), danach Testmail an dich selbst.
