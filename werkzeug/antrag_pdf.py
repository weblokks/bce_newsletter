#!/usr/bin/env python3
"""Erzeugt den Antrag auf Satzungsaenderung als PDF im Newsletter-Design (Hallenlicht)."""
import base64, pathlib, asyncio
from playwright.async_api import async_playwright
HERE = pathlib.Path(__file__).parent
F = HERE / "fonts"   # einmalig: cd werkzeug/fonts && npm pack @fontsource/anton@5.3.0 @fontsource/inter@5.3.0 && fuer jede .tgz entpacken (siehe CLAUDE.md)
def font(path): return base64.b64encode(path.read_bytes()).decode()
anton = font(F / "fontsource-anton-5.3.0/files/anton-latin-400-normal.woff2")
inter4 = font(F / "fontsource-inter-5.3.0/files/inter-latin-400-normal.woff2")
inter6 = font(F / "fontsource-inter-5.3.0/files/inter-latin-600-normal.woff2")
inter7 = font(F / "fontsource-inter-5.3.0/files/inter-latin-700-normal.woff2")
logo = (HERE / "bce-logo.svg").read_text()

HTML = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<title>Antrag auf Satzungsänderung: Kinderschutz und Safe Sport Code</title>
<style>
@font-face {{ font-family: Anton; src: url(data:font/woff2;base64,{anton}) format('woff2'); }}
@font-face {{ font-family: Inter; font-weight: 400; src: url(data:font/woff2;base64,{inter4}) format('woff2'); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url(data:font/woff2;base64,{inter6}) format('woff2'); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url(data:font/woff2;base64,{inter7}) format('woff2'); }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
body {{ font-family: Inter, Arial, sans-serif; color: #222222; font-size: 8.9pt; line-height: 1.43; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.stripe {{ height: 2mm; background: #11AFCC; }}
header {{ background: #171717; padding: 5.5mm 18mm; display: flex; align-items: center; justify-content: space-between; }}
header svg {{ width: 58mm; height: auto; display: block; }}
.claim {{ color: #A3A3A3; font-size: 7pt; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; text-align: right; line-height: 1.35; }}
main {{ padding: 6mm 18mm 12mm 18mm; }}
.label {{ font-size: 7.5pt; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; color: #C8161C; margin: 0 0 2mm; }}
h1 {{ font-family: Anton, Impact, sans-serif; font-weight: 400; text-transform: uppercase; font-size: 22pt; line-height: 1.1; margin: 0; color: #171717; letter-spacing: .3px; }}
h2 {{ font-family: Anton, Impact, sans-serif; font-weight: 400; text-transform: uppercase; font-size: 14pt; line-height: 1.2; margin: 5.5mm 0 2mm; color: #171717; letter-spacing: .3px; }}
.sub {{ color: #525252; margin: 2mm 0 0; }}
.box {{ display: flex; margin-top: 4.5mm; }}
.box .bar {{ width: 1.2mm; background: #EA2127; flex: none; }}
.box .in {{ background: #F6F6F6; padding: 3mm 5mm; flex: 1; }}
table.meta {{ border-collapse: collapse; width: 100%; }}
table.meta td {{ padding: 1.2mm 0; vertical-align: top; }}
table.meta tr + tr td {{ border-top: 1px solid #E0E0E0; }}
table.meta td.k {{ width: 44mm; color: #525252; }}
p {{ margin: 0 0 2mm; }}
ol {{ margin: 0; padding-left: 6mm; }}
ol li {{ margin: 0 0 1.6mm; padding-left: 1mm; }}
ol li::marker {{ font-weight: 700; }}
.quote {{ display: flex; margin: 2.5mm 0 1mm; }}
.quote .bar {{ width: 1.2mm; background: #EA2127; flex: none; }}
.quote .in {{ background: #F6F6F6; padding: 3mm 4.5mm; font-style: italic; color: #171717; flex: 1; }}
ul {{ margin: 0; padding-left: 5mm; }}
ul li {{ margin: 0 0 1.5mm; }}
ul li::marker {{ color: #EA2127; }}
.sign {{ display: flex; gap: 12mm; margin-top: 9mm; }}
.sign div {{ flex: 1; border-top: 1px solid #222222; padding-top: 1.5mm; font-size: 8pt; color: #525252; }}
footer {{ position: fixed; bottom: 0; left: 0; right: 0; background: #171717; color: #BDBDBD; font-size: 7pt; padding: 3.5mm 18mm; display: flex; justify-content: space-between; }}
footer b {{ color: #FFFFFF; font-family: Anton, Impact, sans-serif; font-weight: 400; letter-spacing: .4px; text-transform: uppercase; font-size: 8.5pt; }}
</style></head><body>
<div class="stripe"></div>
<header>{logo}<div class="claim">Ehrlich.<br>Sportlich.<br>Cool.</div></header>
<main>
<p class="label">Mitgliederversammlung am 05.12.2026</p>
<h1>Antrag auf Satzungsänderung: Kinderschutz und Safe Sport Code</h1>
<p class="sub">Basketball Club Erfurt e.V. · Mitgliederversammlung am 05.12.2026</p>

<div class="box"><div class="bar"></div><div class="in"><table class="meta">
<tr><td class="k">Antragsteller</td><td>Gesamter Vorstand des BCE (§ 16 der Satzung)</td></tr>
<tr><td class="k">Gegenstand</td><td>Ergänzung von § 2 (Zielsetzung) um einen Absatz</td></tr>
<tr><td class="k">Erforderliche Mehrheit</td><td>2/3 der anwesenden Mitglieder (§ 11 Nr. 2)</td></tr>
</table></div></div>

<h2>Beschlussvorschlag</h2>
<p>Die Mitgliederversammlung möge beschließen:</p>
<ol>
<li>§ 2 der Satzung (Zielsetzung) wird nach dem letzten Satz („Der Verein bezieht aktiv Stellung gegen jede verbale und nonverbale Form von Gewalt, Diskriminierung, Rassismus, Fremdenfeindlichkeit und Sexismus.“) um folgenden Absatz ergänzt:
<div class="quote"><div class="bar"></div><div class="in">„Der Verein und alle seine Mitglieder sind sich der hohen Verantwortung in der Arbeit mit Kindern und Jugendlichen bewusst und setzen sich aktiv für den Kinderschutz ein, verurteilen jede Form von Gewalt und sorgen mit einer wirksamen Präventionsarbeit und einer Kultur der Aufmerksamkeit für den Schutz von Kindern und Jugendlichen. Der Verein bekennt sich zum Safe Sport Code für den organisierten Sport des Deutschen Olympischen Sportbundes und zu dessen Ziel, alle Sportbeteiligten vor interpersonaler Gewalt in all ihren Erscheinungsformen zu schützen.“</div></div></li>
<li>Alle übrigen Bestimmungen bleiben unverändert. Die Änderung tritt mit Eintragung in das Vereinsregister in Kraft.</li>
<li>Der Vorstand wird ermächtigt, redaktionelle Änderungen vorzunehmen, die Registergericht oder Finanzamt aus formalen Gründen verlangen.</li>
</ol>

<h2>Begründung</h2>
<p>Der BCE trainiert Kinder und Jugendliche in zahlreichen Nachwuchsteams. Die Satzung nennt Gewalt und Diskriminierung bisher allgemein, den Kinderschutz aber nicht ausdrücklich.</p>
<ul>
<li><b>Grundlage für das Schutzkonzept:</b> Der Grundsatz gibt dem Kinderschutzkonzept, dem Ehrenkodex und der Einsichtnahme in erweiterte Führungszeugnisse eine verbindliche Grundlage. Der Landessportbund Thüringen fördert Vereine ab 01.01.2029 nur noch mit Schutzkonzept.</li>
<li><b>Safe Sport Code:</b> Der DOSB hat den Safe Sport Code 2024 beschlossen. Er richtet sich gegen physische, psychische und sexualisierte Gewalt, Diskriminierung und Vernachlässigung. Der LSB Thüringen plant die Verabschiedung für 2027. Das Bekenntnis bezieht jetzt Position; ein Untersuchungs- und Sanktionsverfahren regelt später eine eigene Satzungsänderung, abgestimmt mit LSB und TBV.</li>
<li><b>Einheitliche Grundsätze:</b> Gleiche Grundsätze erleichtern gemeinsame Regeln für Trainer*innen und Betreuer*innen mit unseren Partnervereinen.</li>
<li><b>Geringer Eingriff:</b> Vereinszweck, Paragrafen-Nummern und Mitgliedsrechte bleiben unverändert.</li>
</ul>

<div class="sign"><div>Ort, Datum</div><div>Für den Vorstand</div></div>
</main>
<footer><b>Basketball Club Erfurt e.V.</b><span>Leipziger Straße 71 · 99085 Erfurt · vorstand@bcerfurt.de · bcerfurt.de</span></footer>
</body></html>"""

async def main():
    (HERE / "antrag.html").write_text(HTML, encoding="utf-8")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.set_content(HTML, wait_until="load")
        await pg.evaluate("document.fonts.ready")
        await pg.pdf(path=str(HERE / "2026-12-antrag-satzungsaenderung-kinderschutz.pdf"), format="A4", print_background=True,
                     prefer_css_page_size=True, display_header_footer=False)
        await b.close()
asyncio.run(main())
print("ok")
