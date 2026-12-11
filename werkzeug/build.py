#!/usr/bin/env python3
"""BCE Vereinsnews: Generator fuer die Versand-, Web- und Vorschau-Version.

Grundsaetze (siehe Style Guide):
* alles inline, keine Abhaengigkeit von <style>, Media Queries oder MSO-Kommentaren
  (Gmail-Compose entfernt beim Einfuegen <head>, <style> und Kommentare)
* feste 600er Breite per Attribut fuer Outlook, max-width:100% fuer Mobil
* Systemschriften zuerst im Stack (Outlook faellt sonst auf Times zurueck)
* ein Token-Satz fuer Abstaende, Typo, Buttons, Kanten

Aufruf:
  python3 build.py [ausgabeordner] [ausgabe ...]
  ohne Ausgabe-Namen werden alle Ausgaben gebaut, z. B. nur die neue:
  python3 build.py out frauen
"""
import base64, pathlib, sys, urllib.parse

HERE = pathlib.Path(__file__).parent


def find_asset(name):
    """Datei in werkzeug/ oder im Repo-Ordner assets/ suchen."""
    for d in (HERE, HERE.parent / "assets"):
        if (d / name).exists():
            return d / name
    return HERE / name
SITE = "https://bcerfurt.de"
ASSETS = f"{SITE}/newsletter"          # Web-Versionen (nur wenn WEB_PAGES)
# Bilder und .ics liegen im GitHub-Repo weblokks/bce_newsletter (oeffentlich, Ordner assets/)
IMG_BASE = "https://raw.githubusercontent.com/weblokks/bce_newsletter/main/assets"
WEB_PAGES = False   # True, sobald die Web-Versionen auf bcerfurt.de/newsletter/ liegen
ICS_URL = f"{IMG_BASE}/mitgliederversammlung-2026.ics"
UE40_ICS_URL = f"{IMG_BASE}/ue40-landesfinale-2026.ics"
SENDER = "vorstand@bcerfurt.de"

ANTRAG_PDF = "2026-12-antrag-satzungsaenderung-kinderschutz.pdf"
# Antrag liegt im CMS (hochgeladen am 16.11.2026, Fassung mit „Gesamter Vorstand“)
ANTRAG_URL = "https://cms.p-ww8cu3.project.space/assets/c90998e8-76f8-4006-a12d-afca0c433fca"

# ---------- Ausgaben (je eine E-Mail) ----------
# rewe: (gesammelt, Ziel, Stand) je Ausgabe, damit alte Ausgaben beim Neubau unveraendert bleiben
ISSUES = {
    "einladung": dict(
        button="#EA2127",   # vor Dezember 2026: rote Buttons, so verschickt
        slug="2026-10-einladung-mitgliederversammlung",
        file="BCE_2026-11_Einladung-Mitgliederversammlung",
        campaign="2026-11-einladung-mv",
        subject="Einladung zur Mitgliederversammlung am 5. Dezember",
        preheader="Samstag, 10 Uhr im LSB. Wir wählen drei Vorstandsämter neu und stimmen über eine Satzungsergänzung zum Kinderschutz ab.",
        assets=(),
    ),
    "news": dict(
        button="#EA2127",   # vor Dezember 2026: rote Buttons, so verschickt
        slug="2026-10-neues-aus-dem-bcerfurt",
        file="BCE_2026-10_Neues-aus-dem-bcerfurt",
        campaign="2026-10-news",
        subject="Neues aus dem #bcerfurt: Musa geht nach Bamberg",
        preheader="Außerdem: REWE Vereinsscheine nur noch bis 11. Oktober und Gesundheitstage bei pro optik im Dezember.",
        rewe=(478, 2670, "30.09.2026"),
        assets=("2026-10-musa.jpg", "bce-logo-header.png"),
    ),
    "frauen": dict(
        button="#EA2127",   # vor Dezember 2026: rote Buttons, so verschickt
        slug="2026-10-neues-aus-dem-bcerfurt-frauenbasketball",
        file="BCE_2026-10_Neues-aus-dem-bcerfurt_Frauenbasketball",
        campaign="2026-10-frauenbasketball",
        subject="Neues aus dem #bcerfurt: Frauen-Basketball",
        preheader="Außerdem: REWE Scheine noch bis 25. Oktober zuordnen und unsere Ü40 im Landesfinale am 21. November.",
        rewe=(1438, 2670, "13.10.2026"),
        assets=("2026-10-frauen.jpg", "2026-10-ue40.jpg", "bce-logo-header.png"),
    ),
    "feueralarm": dict(
        button="#EA2127",   # vor Dezember 2026: rote Buttons, so verschickt
        slug="2026-11-feueralarm-suedpark",
        file="BCE_2026-11_Feueralarm-Halle-Suedpark",
        campaign="2026-11-feueralarm",
        subject="Feueralarm in der Halle am Südpark: Konsequenzen und Regeln",
        preheader="Zweimal in einer Woche musste die Feuerwehr ausrücken. Was passiert ist, was jetzt gilt und worum wir euch bitten.",
        assets=("bce-logo-header.png",),
    ),
    "dezember": dict(
        slug="2026-12-neues-aus-dem-bcerfurt",
        file="BCE_2026-12_Neues-aus-dem-bcerfurt",
        campaign="2026-12-news",
        subject="Neues aus dem #bcerfurt: Neujahrszock am 2. Januar",
        preheader="Turnier in gemischten Teams. Außerdem: Mitgliederversammlung, Dank für REWE Scheine und pro optik.",
        assets=("bce-logo-header.png", "2026-12-meet-the-vorstand-theresia.jpg", "2026-12-rewe-praemien.jpg"),
    ),
    "jahresende": dict(
        slug="2026-12-offenes-training-neujahrszock",
        file="BCE_2026-12_Offenes-Training-Neujahrszock-Vorstand",
        campaign="2026-12-jahresende",
        subject="Offenes Training, Neujahrszock und Vorstand",
        preheader="Dienstag, 15. Dezember: Basketball für Mädchen ab 16 und Frauen. Dazu alle Aufgaben für den Neujahrszock.",
        assets=("bce-logo-header.png", "2026-12-offenes-training.jpg", "2026-12-vorstand-mv.jpg"),
    ),
}
CUR = {}   # wird in build() gesetzt


def web_url(issue):
    return f"{ASSETS}/{ISSUES[issue]['slug']}.html"

# ---------- Links und Termine, vor Versand pruefen ----------
REWE_URL = "https://scheinefuervereine.rewe.de/verein/10000090358"
PROOPTIK_URL = "https://prooptik-erfurt.de/termin-vereinbaren/"
MUSA_URL = "https://www.instagram.com/p/Dd3830hCJ49/?img_index=19"

# ---------- Tokens ----------
HEAD = "Impact, 'Arial Narrow Bold', 'Arial Narrow', 'Roboto Condensed', 'sans-serif-condensed', Arial, sans-serif"
BODY = "Arial, Helvetica, sans-serif"
PX = 32                 # Seitenrand
GAP_SECTION = 40
GAP_BLOCK = 16
GAP_BOX = 24
ACCENT_W = 4            # Akzentkante

THEMES = {
    "A": dict(name="Nachtspiel", outer="#171717", card="#222222", text="#EBEBEB", muted="#A3A3A3",
              heading="#FFFFFF", line="#3A3A3A", box="#2B2B2B", label="#11AFCC", link="#FFFFFF",
              stripe="#EA2127", scheme="dark"),
    "B": dict(name="Hallenlicht", outer="#EBEBEB", card="#FFFFFF", text="#222222", muted="#525252",
              heading="#171717", line="#E0E0E0", box="#F6F6F6", label="#C8161C", link="#C8161C",
              stripe="#11AFCC", scheme="light"),
}
RED, DARK, BTN_TEXT = "#EA2127", "#171717", "#FFFFFF"
PINK = "#C5003E"   # BCE-Pink aus dem Corporate Design: Themenbalken


def de(n):
    return f"{n:,}".replace(",", ".")


def utm(url):
    q = f"utm_source=vereinsnews&utm_medium=email&utm_campaign={CUR.get('campaign', 'vereinsnews')}"
    return url + ("&" if "?" in url else "?") + q


def maps(q):
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q)


def gcal(text, dates, details, location):
    return "https://calendar.google.com/calendar/render?" + urllib.parse.urlencode(
        {"action": "TEMPLATE", "text": text, "dates": dates, "details": details, "location": location})


CAL_URL = gcal("Mitgliederversammlung BC Erfurt", "20261205T090000Z/20261205T110000Z",
               "Mitgliederversammlung 2026 des Basketball Club Erfurt e.V. mit Vorstandswahlen. Seminarraum 129.",
               "Landessportbund Thüringen, Werner-Seelenbinder-Straße 1, 99096 Erfurt")
MAPS_URL = maps("Landessportbund Thüringen, Werner-Seelenbinder-Straße 1, 99096 Erfurt")

# Neujahrszock: Sa 02.01.2027, 10 bis 16 Uhr (MEZ = UTC+1)
SUEDPARK = "Sporthalle am Südpark, Johann-Sebastian-Bach-Straße 7, 99096 Erfurt"
ZOCK_CAL_URL = gcal("Neujahrszock BC Erfurt", "20270102T090000Z/20270102T150000Z",
                    "Turnier in gemischten Teams. Jede Mannschaft übernimmt einen Beitrag, die Einteilung kommt über die Coaches.",
                    SUEDPARK)
INSTAGRAM_URL = "https://www.instagram.com/bcerfurt/"
THERESIA_REEL_URL = "https://www.instagram.com/reel/DgNKZXHI86f/"
TIKTOK_URL = "https://www.tiktok.com/@bcerfurt"

# Ue40-Landesfinale: Sa 21.11.2026, 14 Uhr (MEZ = UTC+1), Ende geschaetzt 19:30 Uhr nach dem Finale
UE40_ORT = "Fit-In, Osterlange 13, 99189 Elxleben"
UE40_CAL_URL = gcal("Ü40-Landesfinale mit dem BC Erfurt", "20261121T130000Z/20261121T183000Z",
                    "14:00 Halbfinale SG BC Erfurt / BBC Mühlhausen gegen Culture City Weimar, "
                    "16:00 Halbfinale Science City Jena gegen USV Erfurt, 18:00 Finale.", UE40_ORT)
UE40_MAPS_URL = maps(UE40_ORT)
DOMSPORTHALLE_MAPS_URL = maps("Domsporthalle Erfurt")
FRAUEN_MAIL = f"mailto:{SENDER}?" + urllib.parse.urlencode(
    {"subject": "Probetraining Frauen-Basketball", "body": "Hallo, ich möchte gern beim Frauen-Basketball am Dienstag vorbeikommen."},
    quote_via=urllib.parse.quote)

# Offenes Training Frauen: Di 15.12.2026, 19:15 bis 20:30 Uhr (MEZ = UTC+1), Domsporthalle
TRAINING_CAL_URL = gcal("Offenes Training Basketball für Mädchen und Frauen", "20261215T180000Z/20261215T193000Z",
                        "Treffpunkt 19:00 Uhr vor der Domsporthalle, Training 19:15 bis 20:30 Uhr. Offenes Training beim BC Erfurt für Mädchen ab 16 Jahren und Frauen mit Trainerin Elena. Keine Vorkenntnisse nötig.",
                        "Domsporthalle Erfurt")
SATZUNG_URL = "https://cms.p-ww8cu3.project.space/assets/b3bf636e-538b-4838-b4b1-53caf7c35fb7"
ZOCK2_CAL_URL = gcal("Neujahrszock BC Erfurt", "20270102T090000Z/20270102T150000Z",
                     "Halle öffnet 9:00 Uhr. Anmeldung aller Spielerinnen und Spieler vor Ort von 9:00 bis spätestens 9:30 Uhr. "
                     "Turnier 10:00 bis 16:00 Uhr in gemischten Teams.", SUEDPARK)

UNSUB = f"mailto:{SENDER}?" + urllib.parse.urlencode(
    {"subject": "Vereinsnews abbestellen", "body": "Bitte nehmt mich aus dem Verteiler der BCE Vereinsnews."},
    quote_via=urllib.parse.quote)


# ---------- Bausteine ----------
class B:
    def __init__(self, t, mode="send"):
        self.t = t
        self.mode = mode

    def asset(self, name, mime="image/jpeg"):
        f = find_asset(name)
        if self.mode == "preview" and f.exists():
            return f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
        return f"{IMG_BASE}/{name}"

    def img(self, name, w, h, alt, credit=None):
        t = self.t
        if self.mode == "gmail":
            return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                    f'<td align="center" bgcolor="{t["line"]}" style="background:{t["line"]};padding:28px 16px;font-family:{BODY};'
                    f'font-size:14px;line-height:20px;font-weight:bold;color:{RED};">FOTO HIER EINFÜGEN ({name})</td></tr></table>'
                    '<div style="height:16px;line-height:16px;font-size:1px;">&nbsp;</div>')
        out = (f'<img src="{self.asset(name)}" width="{w}" height="{h}" alt="{alt}" '
               f'style="display:block;width:100%;max-width:{w}px;height:auto;border:0;background:{t["line"]};'
               f'font-family:{BODY};font-size:14px;line-height:20px;color:{t["muted"]};">')
        if credit:
            out += (f'<p style="margin:6px 0 0 0;font-family:{BODY};font-size:11px;line-height:15px;color:{t["muted"]};">{credit}</p>')
        return out + '<div style="height:16px;line-height:16px;font-size:1px;">&nbsp;</div>'

    def a(self, href, label, bold=False, color=None):
        c = color or self.t["link"]
        w = "font-weight:bold;" if bold else ""
        tgt = "" if href.startswith("mailto:") else ' target="_blank"'
        return f'<a href="{href}"{tgt} style="color:{c};{w}text-decoration:underline;">{label}</a>'

    def row(self, inner, top=GAP_BLOCK, bottom=0):
        return f'\n<tr><td style="padding:{top}px {PX}px {bottom}px {PX}px;">{inner}</td></tr>'

    def label(self, txt, color=None):
        return (f'<p style="margin:0 0 8px 0;font-family:{BODY};font-size:12px;line-height:16px;font-weight:bold;'
                f'letter-spacing:1.5px;text-transform:uppercase;color:{color or self.t["label"]};">{txt}</p>')

    def h1(self, txt):
        return (f'<h1 style="margin:0;font-family:{HEAD};font-size:36px;line-height:40px;font-weight:normal;'
                f'text-transform:uppercase;color:{self.t["heading"]};word-break:break-word;">{txt}</h1>')

    def h2(self, txt, top=GAP_SECTION):
        return self.row(f'<h2 style="margin:0;font-family:{HEAD};font-size:28px;line-height:32px;font-weight:normal;'
                        f'text-transform:uppercase;color:{self.t["heading"]};word-break:break-word;">{txt}</h2>', top=top)

    def h3(self, txt, level=3):
        return (f'<h{level} style="margin:0;font-family:{HEAD};font-size:22px;line-height:26px;font-weight:normal;'
                f'text-transform:uppercase;color:{self.t["heading"]};word-break:break-word;">{txt}</h{level}>')

    def ptag(self, html, size=16, color=None, top=0):
        lh = {16: 24, 15: 23, 14: 21, 13: 19, 12: 18}[size]
        return (f'<p style="margin:{top}px 0 0 0;font-family:{BODY};font-size:{size}px;line-height:{lh}px;'
                f'color:{color or self.t["text"]};">{html}</p>')

    def p(self, html, size=16, top=GAP_BLOCK):
        return self.row(self.ptag(html, size), top=top)

    def button(self, href, label):
        bg = CUR.get("button", DARK)   # Standard Schwarz, alte Ausgaben setzen Rot
        return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td bgcolor="{bg}" style="background:{bg};border-radius:4px;padding:14px 22px;">'
                f'<a href="{href}" target="_blank" style="font-family:{BODY};font-size:13px;line-height:16px;'
                f'font-weight:bold;letter-spacing:1px;text-transform:uppercase;color:{BTN_TEXT};text-decoration:none;'
                f'display:inline-block;">{label}</a></td></tr></table>')

    def quote(self, txt):
        t = self.t
        return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:12px;"><tr>'
                f'<td width="{ACCENT_W}" bgcolor="{RED}" style="background:{RED};width:{ACCENT_W}px;font-size:1px;line-height:1px;">&nbsp;</td>'
                f'<td bgcolor="{t["box"]}" style="background:{t["box"]};padding:16px 18px;font-family:{BODY};font-size:15px;line-height:23px;'
                f'font-style:italic;color:{t["heading"]};">{txt}</td></tr></table>')

    def numbered(self, items):
        t = self.t
        rows = "".join(
            f'<tr><td valign="top" width="28" style="padding:10px 0 0 0;font-family:{BODY};font-size:15px;line-height:23px;font-weight:bold;color:{t["text"]};">{i}.</td>'
            f'<td valign="top" style="padding:10px 0 0 0;font-family:{BODY};font-size:15px;line-height:23px;color:{t["text"]};">{x}</td></tr>'
            for i, x in enumerate(items, 1))
        return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:4px;">{rows}</table>'

    def box(self, inner, top=GAP_BOX):
        return self.row(
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
            f'<tr><td width="{ACCENT_W}" bgcolor="{RED}" style="background:{RED};width:{ACCENT_W}px;font-size:1px;line-height:1px;">&nbsp;</td>'
            f'<td bgcolor="{self.t["box"]}" style="background:{self.t["box"]};padding:24px;">{inner}</td></tr></table>', top=top)

    def divider(self):
        return self.row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                        f'<td height="1" bgcolor="{self.t["line"]}" style="height:1px;font-size:1px;line-height:1px;background:{self.t["line"]};">&nbsp;</td>'
                        f'</tr></table>', top=GAP_SECTION)

    def kv_table(self, rows, key_w=None, key_strong=False, val_strong=True):
        t = self.t
        out = []
        for i, (k, v) in enumerate(rows):
            b = f"border-top:1px solid {t['line']};" if i else ""
            kw = f' width="{key_w}"' if key_w else ""
            kstyle = f"color:{t['heading']};font-weight:bold;" if key_strong else f"color:{t['muted']};"
            vstyle = "font-weight:bold;" if val_strong else ""
            out.append(f'<tr><td valign="top"{kw} style="{b}padding:10px 12px 10px 0;font-family:{BODY};font-size:14px;line-height:20px;{kstyle}">{k}</td>'
                       f'<td valign="top" style="{b}padding:10px 0;font-family:{BODY};font-size:14px;line-height:20px;color:{t["text"]};{vstyle}">{v}</td></tr>')
        return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{"".join(out)}</table>'


# ---------- Inhalt ----------
def rewe_bar(b, t, prize="eine Anzeigetafel"):
    have, goal, _ = CUR["rewe"]
    pct = max(3, min(100, round(have / goal * 100)))
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:16px;"><tr>'
            f'<td width="{pct}%" height="10" bgcolor="{RED}" style="background:{RED};height:10px;font-size:1px;line-height:1px;">&nbsp;</td>'
            f'<td height="10" bgcolor="{t["line"]}" style="background:{t["line"]};height:10px;font-size:1px;line-height:1px;">&nbsp;</td>'
            f'</tr></table>'
            + b.ptag(f'<strong style="color:{t["text"]};">{de(have)} von {de(goal)} Scheinen</strong> für unsere Wunschprämie, {prize}',
                     size=13, color=t["muted"], top=6))


def parts(b, t):
    fact = b.kv_table([
        ("Wann", "Samstag, 5. Dezember 2026<br><span style=\"font-weight:normal;\">10:00 bis 12:00 Uhr</span>"),
        ("Wo", b.a(MAPS_URL, "Landessportbund Thüringen", bold=True, color=t["text"]) +
               "<br><span style=\"font-weight:normal;\">Seminarraum 129<br>Werner-Seelenbinder-Straße 1, 99096 Erfurt</span>"),
        ("Stimme", "<span style=\"font-weight:normal;\">Jedes Mitglied hat eine Stimme. Für Mitglieder unter 18 Jahren stimmt ein Elternteil ab.</span>"),
    ], key_w=72)

    wahl = "".join(
        f'<tr><td style="{"border-top:1px solid " + t["line"] + ";" if i else ""}padding:{"0" if i == 0 else "12px"} 0 {"0" if i == 2 else "12px"} 0;">'
        f'<p style="margin:0;font-family:{BODY};font-size:16px;line-height:22px;font-weight:bold;color:{t["heading"]};">{amt}</p>'
        f'<p style="margin:2px 0 0 0;font-family:{BODY};font-size:14px;line-height:20px;color:{t["muted"]};">bisher {name}</p></td></tr>'
        for i, (amt, name) in enumerate([("1. Vorsitzender", "Alexander Hüller"), ("2. Vorsitzender", "Marc Reimschüssel"),
                                         ("Sportbeauftragter", "Aaron Rommeley")]))
    wahl = f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{wahl}</table>'

    bleibt = b.kv_table([
        ("Kassenwartin", "Theresia Piszczan"),
        ("Schriftführer", "David Bretschneider"),
        ("Schiedsrichterbeauftragter", "Maximilian Paul Reymann"),
        ("Rechnungsprüfer", "Tanja Schäffner, Marko Fliege"),
    ], val_strong=False)

    agenda_items = [
        "Eröffnung der Versammlung",
        "Wahl des Versammlungs- und Wahlleiters",
        "Feststellung der ordnungsgemäßen Einberufung und der Beschlussfähigkeit",
        "Genehmigung der Tagesordnung",
        "Berichte über das Vereinsjahr: 1. Vorsitzender, Sportbeauftragter, Kassenwartin, Rechnungsprüfer",
        "Aussprache zu den Berichten",
        "Entlastung des Vorstandes",
        "Wahlvorschläge",
        "Wahlen: 1. Vorsitzender, 2. Vorsitzender, Sportbeauftragter",
        "Antrag des Vorstands auf Satzungsänderung: Ergänzung von § 2 (Zielsetzung) um Kinderschutz und Safe Sport Code",
        "Planung der Saison 2026/27",
        "Schlusswort",
    ]
    agenda = "".join(
        f'<tr><td valign="top" width="36" style="padding:6px 0;font-family:{HEAD};font-size:20px;line-height:22px;color:{RED};">{i:02d}</td>'
        f'<td valign="top" style="padding:6px 0;font-family:{BODY};font-size:15px;line-height:22px;color:{t["text"]};">{x}</td></tr>'
        for i, x in enumerate(agenda_items, 1))
    agenda = f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{agenda}</table>'

    spacer = '<div style="height:18px;line-height:18px;font-size:1px;">&nbsp;</div>'
    mail = b.a(f"mailto:{SENDER}", SENDER, bold=True)

    sig = lambda closing: "".join([
        b.p(closing, top=GAP_SECTION),
        b.row(b.ptag("Sportliche Grüße") +
              b.ptag("<strong>Alexander Hüller</strong><br>"
                     f"<span style=\"color:{t['muted']};font-size:14px;\">1. Vorsitzender, für den Vorstand des BC Erfurt</span>", top=12),
              top=GAP_BLOCK, bottom=GAP_SECTION)])

    mv_hint = b.row(b.label("Termin vormerken") + b.h3("Mitgliederversammlung am 5. Dezember", level=2) +
                    b.ptag("Samstag, 10:00 bis 12:00 Uhr, im Landessportbund Thüringen. Die Einladung mit Tagesordnung bekommt ihr in einer eigenen E-Mail. "
                           + (b.a(web_url("einladung"), "Einladung online lesen") + "." if WEB_PAGES and b.mode != "gmail" else ""), size=15, top=10), top=GAP_SECTION)
    return dict(fact=fact, wahl=wahl, bleibt=bleibt, agenda=agenda, spacer=spacer, mail=mail, sig=sig, mv_hint=mv_hint)


def content_einladung(b, t):
    c = parts(b, t)
    return "".join([
        b.row(b.label("Mitgliederversammlung 2026") + b.h1("Einladung zur Mitglieder&shy;versammlung"), top=GAP_SECTION),
        b.p("Liebe Mitglieder, liebe Eltern,", top=GAP_BOX),
        b.p("hiermit lädt der Vorstand euch herzlich zur Mitgliederversammlung 2026 des Basketball Club Erfurt e.V. ein. "
            "Wir blicken auf das Vereinsjahr zurück, die Kassenwartin stellt den Kassenbericht vor, und wir wählen drei Vorstandsämter neu. "
            "Außerdem stimmen wir über eine Ergänzung unserer Satzung zum Kinderschutz ab."),
        b.box(c["fact"]),
        b.row(b.button(CAL_URL, "Im Kalender eintragen") +
              ("" if b.mode == "gmail" else b.ptag("Apple Kalender oder Outlook? " + b.a(ICS_URL, "Termin als Datei laden (.ics)"), size=13, color=t["muted"], top=10)), top=GAP_BOX),
        b.p("Ihr könnt nicht kommen? Dann kann euch ein anderes Mitglied mit schriftlicher Vollmacht vertreten. "
            "Die unterschriebene Vollmacht gibt euer Vertreter zu Beginn der Versammlung beim Vorstand ab.", size=14, top=GAP_BOX),

        b.divider(),
        b.h2("Tagesordnung"),
        b.row(c["agenda"]),
        b.p(f"Anträge zur Tagesordnung schickt ihr bitte vorab an {b.a('mailto:' + SENDER, SENDER)}.", size=14),

        b.divider(),
        b.h2("Vorstandswahlen 2026"),
        b.p("Unser Vorstand hat sechs Ämter mit einer Amtszeit von jeweils zwei Jahren. Gewählt wird im Wechsel, "
            "damit nie der ganze Vorstand auf einmal neu ist. Am 5. Dezember stehen diese drei Ämter zur Wahl:"),
        b.box(c["wahl"], top=GAP_BLOCK),
        b.row(b.label("Bis 2027 im Amt", color=t["muted"]) + c["bleibt"], top=GAP_BOX),
        b.p(f"Ihr möchtet kandidieren oder jemanden vorschlagen? Schreibt uns an {c['mail']}. "
            "Wahlvorschläge sind auch in der Versammlung selbst noch möglich."),

        b.divider(),
        b.h2("Antrag auf Satzungs&shy;änderung: Kinderschutz"),
        b.p("Der Vorstand beantragt, § 2 unserer Satzung (Zielsetzung) um einen Absatz zum Kinderschutz zu ergänzen. "
            "Verein und Mitglieder verpflichten sich damit ausdrücklich zum Schutz von Kindern und Jugendlichen und bekennen sich "
            "zum Safe Sport Code des Deutschen Olympischen Sportbundes."),
        b.p("Der neue Absatz ist die verbindliche Grundlage für unser Kinderschutzkonzept, den Ehrenkodex und die Einsichtnahme "
            "in erweiterte Führungszeugnisse. Ab 2029 fördert der Landessportbund Thüringen nur noch Vereine mit Schutzkonzept. "
            "Vereinszweck, Paragrafen-Nummern und Mitgliedsrechte bleiben unverändert."),
        b.box(b.kv_table([
            ("Antragsteller", "Gesamter Vorstand des BCE (§ 16 der Satzung)"),
            ("Gegenstand", "Ergänzung von § 2 (Zielsetzung) um einen Absatz"),
            ("Mehrheit", "2/3 der anwesenden Mitglieder (§ 11 Nr. 2)"),
        ], key_w=112, val_strong=False), top=GAP_BOX),
        b.row(b.label("Beschlussvorschlag im Wortlaut") +
              b.ptag("Die Mitgliederversammlung möge beschließen:", size=15) +
              b.numbered([
                  "§ 2 der Satzung (Zielsetzung) wird nach dem letzten Satz („Der Verein bezieht aktiv Stellung gegen jede verbale "
                  "und nonverbale Form von Gewalt, Diskriminierung, Rassismus, Fremdenfeindlichkeit und Sexismus.“) um folgenden Absatz ergänzt:"
                  + b.quote("„Der Verein und alle seine Mitglieder sind sich der hohen Verantwortung in der Arbeit mit Kindern und Jugendlichen bewusst "
                            "und setzen sich aktiv für den Kinderschutz ein, verurteilen jede Form von Gewalt und "
                            "sorgen mit einer wirksamen Präventionsarbeit und einer Kultur der Aufmerksamkeit für den Schutz von Kindern und Jugendlichen. "
                            "Der Verein bekennt sich zum Safe Sport Code für den organisierten Sport des Deutschen Olympischen Sportbundes und zu dessen Ziel, "
                            "alle Sportbeteiligten vor interpersonaler Gewalt in all ihren Erscheinungsformen zu schützen.“"),
                  "Alle übrigen Bestimmungen bleiben unverändert. Die Änderung tritt mit Eintragung in das Vereinsregister in Kraft.",
                  "Der Vorstand wird ermächtigt, redaktionelle Änderungen vorzunehmen, die Registergericht oder Finanzamt aus formalen Gründen verlangen.",
              ]), top=GAP_BOX),
        b.row(b.button(ANTRAG_URL, "Antrag mit Begründung (PDF)") +
              b.ptag("Im PDF steht zusätzlich die vollständige Begründung des Vorstands.", size=13, color=t["muted"], top=10),
              top=GAP_BOX),

        c["sig"]("Fragen zur Versammlung, zu den Wahlen oder zum Antrag? Antwortet einfach auf diese E-Mail. Wir freuen uns auf euch!"),
    ])


def prooptik_box(b, t, sp, label="Partner-Aktion · 8. bis 10. Dezember", hint="", head=True, top=GAP_BLOCK):
    return b.box(b.label(label) + (b.h3("Gesundheitstage bei pro optik", level=2) if head else "") +
              b.ptag("Unser Partner pro optik lädt alle BCE-Mitglieder, ihre Familien und Freunde zu den Gesundheitstagen ein. "
                     "Vom <strong>8. bis 10. Dezember</strong>, jeweils 9:00 bis 18:00 Uhr, bekommt ihr in beiden Erfurter Filialen "
                     "einen professionellen Sehtest (ab 10 Jahren), eine Augeninnendruckmessung (ab 18 Jahren) und einen Hörtest.", size=15, top=10) +
              '<div style="height:12px;line-height:12px;font-size:1px;">&nbsp;</div>' +
              b.kv_table([("30 %", "auf alle Brillen mit Sehstärke"), ("10 %", "auf alle Sonnenbrillen ohne Sehstärke")],
                         key_w=64, key_strong=True, val_strong=False) +
              b.ptag("Partner-Vorteile für BCE-Mitglieder, einzelne Produkte sind ausgenommen.", size=13, color=t["muted"], top=6) +
              b.ptag("<strong>Filialen:</strong> Bahnhofstraße 39 und Mainzerhofplatz 14, 99084 Erfurt. "
                     "Damit alles reibungslos läuft, bucht bitte vorab online einen Termin.", size=15, top=12) +
              (b.ptag(hint, size=15, top=10) if hint else "") +
              sp + b.button(PROOPTIK_URL, "Termin buchen"), top=top)


def content_news(b, t):
    c = parts(b, t)
    sp = c["spacer"]
    return "".join([
        b.row(b.label("Oktober 2026") + b.h1("Neues aus dem #bcerfurt"), top=GAP_SECTION),
        b.p("Liebe Mitglieder, liebe Eltern,", top=GAP_BOX),
        b.p("hier sind die Neuigkeiten aus unserem Verein. Ganz vorn steht eine Erfolgsgeschichte, die in unserer Halle begonnen hat."),

        b.box(b.img("2026-10-musa.jpg", 484, 484, "Musa als junger Spieler im dunklen Trikot mit der Nummer 4 beim Dribbling in der Halle",
                    credit="Foto: Basketball Löwen Erfurt, Instagram") + b.label("Eigengewächs") + b.h3("Vom BCE nach Bamberg: Musa unterschreibt für drei Jahre", level=2) +
              b.ptag("Mit 9 Jahren hatte Musa beim BC Erfurt seinen ersten Ballkontakt. Heute ist er 20, Junioren-Nationalspieler "
                     "und wechselt von den Basketball Löwen Erfurt zu den Bamberg Baskets. Dort hat er einen Dreijahresvertrag unterschrieben.", size=15, top=10) +
              b.ptag("Musa ist ein Eigengewächs unseres Vereins und zeigt, wie weit man mit Basketball kommen kann, wenn man früh anfängt und dranbleibt. "
                     "Wir sind stolz auf dich, Musa, und drücken dir für den nächsten Schritt die Daumen.", size=15, top=10) +
              b.ptag("Jede Karriere beginnt mit dem ersten Training. Kennt ihr Kinder, die es ausprobieren möchten? "
                     + b.a(utm(SITE + "/training"), "Hier geht es zum Probetraining") + ".", size=15, top=10) +
              sp + b.button(MUSA_URL, "Beitrag ansehen"), top=GAP_BOX),
        b.box(b.label("Nur noch bis 11. Oktober") + b.h3("REWE Scheine für Vereine", level=2) +
              b.ptag("Bei REWE gibt es für je 15 € Einkauf einen Vereinsschein, mit REWE Bonus und gescannter App sogar einen zusätzlichen. "
                     "Die Scheine werden bis zum <strong>11. Oktober</strong> ausgegeben, zuordnen könnt ihr sie bis zum <strong>25. Oktober</strong>. "
                     "Fragt auch Großeltern, Nachbarn und Kollegen nach ihren Scheinen.", size=15, top=10) +
              rewe_bar(b, t) + sp + b.button(REWE_URL, "Scheine zuordnen"), top=GAP_BLOCK),
        prooptik_box(b, t, sp),
        b.box(b.label("@bcerfurt") + b.h3("Wir sind auf TikTok", level=2) +
              b.ptag("Spielszenen, Trainingsmomente und Teamgeist aus Erfurt. Wir stehen kurz vor unseren ersten 100 Followern. "
                     "Folgt dem Kanal und teilt die Videos mit Freunden und Familie, damit noch mehr Kinder in Erfurt Basketball für sich entdecken.", size=15, top=10) +
              sp + b.button("https://www.tiktok.com/@bcerfurt", "@bcerfurt folgen"), top=GAP_BLOCK),

        b.divider(),
        c["mv_hint"],

        c["sig"]("Ihr habt Neuigkeiten aus euren Teams, Fotos oder Ideen für die nächste Ausgabe? Antwortet einfach auf diese E-Mail."),
    ])


def content_frauen(b, t):
    c = parts(b, t)
    sp = c["spacer"]
    s = t["text"]
    return "".join([
        b.row(b.label("Oktober 2026") + b.h1("Neues aus dem #bcerfurt"), top=GAP_SECTION),
        b.p("Liebe Mitglieder, liebe Eltern,", top=GAP_BOX),
        b.p("wir haben gute Nachrichten: Der BC Erfurt bekommt eine neue Trainingsgruppe. Außerdem geht es um den Endspurt "
            "bei REWE, um ein Landesfinale, bei dem wir eure Unterstützung von der Tribüne brauchen, und um die Gesundheitstage bei pro optik."),

        b.box(b.img("2026-10-frauen.jpg", 484, 363, "Basketballerin im weißen Trikot hält den Ball wurfbereit über dem Kopf in einer hellen Sporthalle") + b.label("Neu ab sofort") + b.h3("Basketball für Mädchen und Frauen", level=2) +
              b.ptag("Ab sofort gibt es beim BC Erfurt ein Angebot, das sich speziell an Mädchen ab 16 Jahren und Frauen richtet. "
                     "Dafür haben wir mit <strong>Elena Faytelson</strong> eine neue Trainerin gewonnen.", size=15, top=10) +
              b.ptag("Das Freizeitangebot ist für alle gedacht, die bisher wenig mit Basketball zu tun hatten und sich gern einmal "
                     "ausprobieren möchten. Vorkenntnisse braucht ihr keine.", size=15, top=10) +
              '<div style="height:12px;line-height:12px;font-size:1px;">&nbsp;</div>' +
              b.kv_table([
                  ("Wann", "dienstags<br><span style=\"font-weight:normal;\">19:15 bis 20:30 Uhr</span>"),
                  ("Wo", b.a(DOMSPORTHALLE_MAPS_URL, "Domsporthalle Erfurt", bold=True, color=s)),
                  ("Für", "Mädchen ab 16 Jahren und Frauen"),
                  ("Trainerin", "Elena Faytelson"),
              ], key_w=72) +
              b.ptag("Sagt es gern weiter an Freundinnen, Mütter, Töchter und Kolleginnen. "
                     "Schreibt uns kurz, wenn ihr vorbeikommen möchtet.", size=15, top=12) +
              sp + b.button(FRAUEN_MAIL, "Probetraining anfragen"), top=GAP_BOX),

        b.box(b.label("Endspurt bis 25. Oktober") + b.h3("REWE Scheine für Vereine", level=2) +
              b.ptag("Mehr als die Hälfte ist geschafft. Danke an alle, die schon gesammelt haben. "
                     "Damit wir die <strong>mobile Anzeigetafel</strong> sicher bekommen, brauchen wir weiter eure Unterstützung.", size=15, top=10) +
              b.ptag("Die Ausgabe an der Kasse endete am 11. Oktober, zuordnen könnt ihr eure Scheine aber noch bis zum "
                     "<strong>25. Oktober</strong>. Schaut in Geldbörse, Handschuhfach und Küchenschublade und fragt Großeltern, "
                     "Nachbarn und Kollegen nach ihren Scheinen.", size=15, top=10) +
              rewe_bar(b, t, "die mobile Anzeigetafel") + sp + b.button(REWE_URL, "Scheine zuordnen"), top=GAP_BLOCK),

        b.box(b.img("2026-10-ue40.jpg", 484, 363, "Die Ü40 des BC Erfurt in schwarzen Erfurt-Trikots als Teamfoto unter dem Basketballkorb in der Halle") +
              b.label("Samstag, 21. November") + b.h3("Unsere Ü40 im Landesfinale", level=2) +
              b.ptag("Unsere Ü40 spielt als Spielgemeinschaft <strong>SG BC Erfurt / BBC Mühlhausen</strong> im Landesfinale "
                     "und trifft im Halbfinale auf Culture City Weimar. Kommt vorbei und feuert unser Team an.", size=15, top=10) +
              '<div style="height:12px;line-height:12px;font-size:1px;">&nbsp;</div>' +
              b.kv_table([
                  ("14:00", "Halbfinale 1<br><span style=\"font-weight:normal;\">SG BC Erfurt / BBC Mühlhausen gegen Culture City Weimar</span>"),
                  ("16:00", "Halbfinale 2<br><span style=\"font-weight:normal;\">Science City Jena e.V. gegen USV Erfurt</span>"),
                  ("18:00", "Finale"),
              ], key_w=64, key_strong=True) +
              b.ptag("<strong>Ort:</strong> " + b.a(UE40_MAPS_URL, "Fit-In, Osterlange 13, 99189 Elxleben") +
                     ". Für Catering und ausreichend Sitzplätze ist gesorgt.", size=15, top=12) +
              sp + b.button(UE40_CAL_URL, "Im Kalender eintragen") +
              ("" if b.mode == "gmail" or not WEB_PAGES else b.ptag("Apple Kalender oder Outlook? " + b.a(UE40_ICS_URL, "Termin als Datei laden (.ics)"), size=13, color=t["muted"], top=10)),
              top=GAP_BLOCK),

        prooptik_box(b, t, sp, label="Erinnerung · Termin bis Anfang November buchen",
                     hint="Damit pro optik das Personal planen kann, bucht euren Termin bitte möglichst <strong>bis Anfang November</strong>. "
                          "Spätere Buchungen sind natürlich trotzdem möglich."),

        b.divider(),
        c["mv_hint"],

        c["sig"]("Ihr habt Neuigkeiten aus euren Teams, Fotos oder Ideen für die nächste Ausgabe? Antwortet einfach auf diese E-Mail."),
    ])


def content_feueralarm(b, t):
    c = parts(b, t)
    rules = [
        ("Keine Deosprays in der Halle.",
         "Deosprays sind in Umkleiden und Duschen verboten. Ab sofort gilt das für die gesamte Halle: Sprays bleiben zu Hause. "
         "Erlaubt sind Roller, Stick oder Creme. Wer mit Spray erwischt wird, verlässt das Training."),
        ("Kein Rauchen, keine E-Zigaretten.",
         "Rauchen und E-Zigaretten sind in und an der Halle verboten. Für Minderjährige verbietet das ohnehin das Jugendschutzgesetz. "
         "Verstöße melden wir den Eltern."),
        ("Umkleiden nur für das eigene Team.",
         "Die Umkleiden sind nur für die Spieler*innen des jeweiligen Teams da. Gäste und Zuschauer*innen haben dort nichts zu suchen. "
         "Wer Freund*innen zum Zuschauen mitbringen möchte, spricht das vorher mit dem Trainerteam ab und trägt die Verantwortung für die Gäste."),
        ("Absichtlicher Alarm hat Folgen.",
         "Wer künftig absichtlich einen Alarm auslöst, wird gesperrt und trägt die entstandenen Kosten. "
         "Im Wiederholungsfall muss er oder sie mit dem Vereinsausschluss und einer Anzeige rechnen."),
    ]
    rule_rows = "".join(
        f'<tr><td valign="top" width="40" style="{"border-top:1px solid " + t["line"] + ";" if i > 1 else ""}padding:14px 0;'
        f'font-family:{HEAD};font-size:22px;line-height:24px;color:{RED};">{i:02d}</td>'
        f'<td valign="top" style="{"border-top:1px solid " + t["line"] + ";" if i > 1 else ""}padding:14px 0;">'
        f'<p style="margin:0;font-family:{BODY};font-size:16px;line-height:22px;font-weight:bold;color:{t["heading"]};">{head}</p>'
        f'<p style="margin:4px 0 0 0;font-family:{BODY};font-size:15px;line-height:23px;color:{t["text"]};">{body}</p></td></tr>'
        for i, (head, body) in enumerate(rules, 1))
    rule_table = f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{rule_rows}</table>'
    return "".join([
        b.row(b.label("Mitteilung des Vorstands") + b.h1("Feueralarm in der Halle am Südpark"), top=GAP_SECTION),
        b.p("Liebe Mitglieder, liebe Eltern,", top=GAP_BOX),
        b.p("in dieser Woche haben Spieler unseres Vereins zweimal absichtlich den Feueralarm in der Sporthalle am Südpark ausgelöst. "
            "Beide Male ist die Feuerwehr ausgerückt, am Dienstag mit drei Löschfahrzeugen, am Donnerstag mit einem. "
            "Wir sind darüber gleichermaßen verärgert wie enttäuscht und werden das nicht hinnehmen."),

        b.h2("Was passiert ist"),
        b.p("<strong>Dienstag:</strong> Ein Spieler hat während seiner Trainingszeit in einer Umkleide so viel Deospray versprüht, "
            "dass die Brandmeldeanlage auslöste. Die Flasche lag danach noch in der Kabine. "
            "An den Umkleidetüren hängen Schilder, die das Sprühen dort verbieten."),
        b.p("<strong>Donnerstag:</strong> Nur zwei Tage später lief es fast genauso ab. Drei Spieler hatten drei Freunde mitgebracht, "
            "die nicht im Verein sind. Die drei fragten, ob sie beim Training zuschauen dürfen, und der Trainer erlaubte das. "
            "Während des Trainings ging die Gruppe in eine Umkleide. Dort wurde erneut Deospray versprüht und mit großer "
            "Wahrscheinlichkeit eine E-Zigarette benutzt. Kurz nachdem der Alarm auslöste, kamen alle sechs aus der Umkleide "
            "und wurden dabei vom Trainer gesehen. Die Kabine roch danach stark nach Deo und nach dem Rauch einer E-Zigarette."),
        b.p("Wir müssen deshalb davon ausgehen, dass beide Alarme absichtlich ausgelöst wurden."),

        b.h2("Warum das so ernst ist"),
        b.p("Die Brandmeldeanlage der Halle ist direkt mit der Feuerwehr verbunden. Jeder Alarm führt also zu einem echten Einsatz. "
            "Die Einsatzkräfte, die dann zu uns fahren, fehlen bei einem echten Brand oder Unfall woanders. "
            "Außerdem kosten die Einsätze Geld."),
        b.p("Dazu kommt unsere Hallensituation: Der Erfurter Sportbetrieb vergibt Hallenzeiten an Vereine, auf die er sich verlassen kann. "
            "Wer zweimal in einer Woche die Feuerwehr in die Halle holt, setzt die <strong>Hallenzeiten aller Teams</strong> aufs Spiel."),

        b.box(b.label("Konsequenzen") + b.h3("Für die Beteiligten", level=2) +
              b.ptag("Die beteiligten Spieler werden für Training und Spielbetrieb gesperrt und leisten eine Wiedergutmachung im Verein. "
                     "Die Dauer der Sperre richtet sich auch danach, ob jemand offen zu seinem Verhalten steht.", size=15, top=10) +
              b.ptag("Die Eltern beteiligen wir an den Kosten der Feuerwehreinsätze, sobald uns diese in Rechnung gestellt werden. "
                     "Mit den Familien sprechen wir persönlich.", size=15, top=10) +
              b.ptag("<strong>Wer noch einmal auffällt, muss mit dem Vereinsausschluss rechnen.</strong>", size=15, top=10),
              top=GAP_SECTION),

        b.divider(),
        b.h2("Regeln für alle"),
        b.p("Die meisten dieser Regeln gelten schon lange. Sie stehen an den Umkleidetüren und in der Hallenordnung, "
            "wurden aber offensichtlich nicht von allen ernst genommen. Deshalb hier noch einmal für alle:"),
        b.row(rule_table, top=8),

        b.box(b.label("Bis Sonntag, 22. November") + b.h3("Bitte in allen Teams besprechen", level=2) +
              b.ptag("Alle Trainer*innen sprechen diese Regeln in ihren Teams an, auch in Teams, die mit den Vorfällen nichts zu tun haben.", size=15, top=10) +
              b.ptag("Liebe Eltern, bitte sprecht auch zu Hause mit euren Kindern darüber. Duschen nach dem Training ist ohnehin "
                     "hygienischer und gesünder als jedes Deo. Wer trotzdem eines braucht, packt einen Roller oder Stick in die Sporttasche.", size=15, top=10),
              top=GAP_BOX),

        c["sig"]("Der allergrößte Teil von euch verhält sich in der Halle einwandfrei. "
                 "Umso mehr ärgert es uns, dass einige wenige die Trainingszeiten aller gefährden."),
    ])


def topic(b, txt, top=GAP_SECTION):
    """Themen-Überschrift: weiße H2 auf pinkem Balken, leitet jedes Thema ein."""
    return b.row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                 f'<td bgcolor="{PINK}" style="background:{PINK};padding:12px 16px;">'
                 f'<h2 style="margin:0;font-family:{HEAD};font-size:24px;line-height:28px;font-weight:normal;'
                 f'text-transform:uppercase;color:#FFFFFF;word-break:break-word;">{txt}</h2></td></tr></table>', top=top)


def content_dezember(b, t):
    c = parts(b, t)
    sp = c["spacer"]
    beitraege = [
        ("Salate und Kuchen", "für das Buffet, damit alle über den Tag gut versorgt sind."),
        ("Aufbau und Abbau", "die Halle morgens vorbereiten und nach dem Turnier wieder aufräumen."),
        ("Catering und Standbetreuung", "Verkauf und Getränke während des Turniers."),
    ]
    rows = "".join(
        f'<tr><td valign="top" width="40" style="{"border-top:1px solid " + t["line"] + ";" if i > 1 else ""}padding:14px 0;'
        f'font-family:{HEAD};font-size:22px;line-height:24px;color:{RED};">{i:02d}</td>'
        f'<td valign="top" style="{"border-top:1px solid " + t["line"] + ";" if i > 1 else ""}padding:14px 0;">'
        f'<p style="margin:0;font-family:{BODY};font-size:16px;line-height:22px;font-weight:bold;color:{t["heading"]};">{head}</p>'
        f'<p style="margin:4px 0 0 0;font-family:{BODY};font-size:15px;line-height:23px;color:{t["text"]};">{body}</p></td></tr>'
        for i, (head, body) in enumerate(beitraege, 1))
    beitrag_table = f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{rows}</table>'
    zock_fact = b.kv_table([
        ("Wann", "Samstag, 2. Januar 2027<br><span style=\"font-weight:normal;\">10:00 bis 16:00 Uhr</span>"),
        ("Wo", b.a(maps(SUEDPARK), "Sporthalle am Südpark", bold=True, color=t["text"]) +
               "<br><span style=\"font-weight:normal;\">Johann-Sebastian-Bach-Straße 7, 99096 Erfurt</span>"),
        ("Wer", "<span style=\"font-weight:normal;\">Alle Mannschaften des BC Erfurt, gespielt wird in gemischten Teams</span>"),
    ], key_w=72)
    return "".join([
        b.row(b.label("November 2026") + b.h1("Neues aus dem #bcerfurt"), top=GAP_SECTION),
        b.p("Liebe Mitglieder, liebe Eltern,", top=GAP_BOX),
        b.p("heute haben wir drei Termine für euren Kalender, einen Tipp für Instagram und TikTok und ein großes Dankeschön."),

        topic(b, "Neujahrszock am 2. Januar"),
        b.p("Wir starten gemeinsam ins neue Jahr: Beim Neujahrszock spielen wir ein Turnier in gemischten Teams, "
            "so wie schon beim letzten Neujahrszock."),
        b.box(zock_fact),
        b.row(b.button(ZOCK_CAL_URL, "Im Kalender eintragen"), top=GAP_BOX),

        b.h2("Jede Mannschaft trägt etwas bei"),
        b.p("Damit der Tag für alle gelingt, übernimmt jede Mannschaft einen kleinen Beitrag:"),
        b.row(beitrag_table, top=8),
        b.box(b.label("Bitte vormerken") + b.h3("Einteilung über die Coaches", level=2) +
              b.ptag("Welche Mannschaft welchen Beitrag übernimmt, stimmen wir mit den Coaches ab. "
                     "Die Einteilung bekommt ihr anschließend über eure Teams.", size=15, top=10) +
              b.ptag("<strong>Haltet euch den 2. Januar bitte schon jetzt frei.</strong>", size=15, top=10),
              top=GAP_BOX),

        topic(b, "Mitgliederversammlung am 5. Dezember"),
        b.box(b.label("Nächsten Samstag") +
              b.ptag("Samstag, 10:00 bis 12:00 Uhr, im Landessportbund Thüringen, Seminarraum 129, "
                     "Werner-Seelenbinder-Straße 1, 99096 Erfurt.", size=15, top=10) +
              b.ptag("Wir wählen den 1. Vorsitzenden, den 2. Vorsitzenden und den Sportbeauftragten neu und stimmen über "
                     "eine Ergänzung unserer Satzung zum Kinderschutz ab. Dafür braucht es eine Zweidrittelmehrheit, "
                     "deshalb zählt jede Stimme.", size=15, top=10) +
              b.ptag("Für Mitglieder unter 18 Jahren stimmt ein Elternteil ab. Wer nicht kommen kann, lässt sich mit "
                     "schriftlicher Vollmacht von einem anderen Mitglied vertreten.", size=15, top=10) +
              sp + b.button(ANTRAG_URL, "Antrag lesen (PDF)") +
              b.ptag(b.a(CAL_URL, "Termin in den Kalender eintragen"), size=13, color=t["muted"], top=10),
              top=GAP_BOX),

        topic(b, "Meet the Vorstand"),
        b.box(b.img("2026-12-meet-the-vorstand-theresia.jpg", 484, 363,
                    "Theresia, Kassenwartin des BC Erfurt, lächelnd vor hellem Hintergrund") +
              b.label("Instagram und TikTok") +
              b.ptag("In unserer neuen Serie stellen wir euch nach und nach die Menschen in unserem Vorstand vor. "
                     "In Folge 2 ist <strong>Theresia</strong> an der Reihe: Sie ist unsere Kassenwartin, kümmert sich um die "
                     "Beitragseinzüge und gehört zu den ersten Mitgliedern des Vereins.", size=15, top=10) +
              b.ptag("Im Video erzählt sie, wie wir einmal im Winter bis nach Halle gerutscht sind, nur um vor der Sporthalle zu hören, "
                     "dass sie belegt ist. Und bei einer Frage musste sie passen. Welche, seht ihr am Ende.", size=15, top=10) +
              sp + b.button(THERESIA_REEL_URL, "Video ansehen") +
              b.ptag("Lieber TikTok? " + b.a(TIKTOK_URL, "Hier geht es zu @bcerfurt auf TikTok") + ".", size=13, color=t["muted"], top=10),
              top=GAP_BOX),

        topic(b, "Danke für eure REWE Scheine"),
        b.box(b.label("REWE Scheine für Vereine") +
              b.ptag("Danke an alle Unterstützerinnen und Unterstützer, die für uns gesammelt, Scheine zugeordnet und "
                     "Familie, Nachbarn und Kollegen gefragt haben.", size=15, top=10) +
              b.ptag("Für die mobile Anzeigetafel hat es am Ende nicht ganz gereicht. Mit euren <strong>1.640 Vereinsscheinen</strong> "
                     "haben wir aber fünf Ausstattungsprämien bestellt, die unseren Coaches im Training weiterhelfen:", size=15, top=10) +
              '<div style="height:12px;line-height:12px;font-size:1px;">&nbsp;</div>' +
              b.kv_table([("Westen", "je ein 20er-Set Mannschaftswesten für Kinder und für Jugendliche"),
                          ("Teller", "80 Markierungsteller"),
                          ("Seile", "40 Gymnastikseile"),
                          ("Pumpe", "ein mobiler Ballkompressor")],
                         key_w=72, key_strong=True, val_strong=False) +
              '<div style="height:16px;line-height:16px;font-size:1px;">&nbsp;</div>' +
              b.img("2026-12-rewe-praemien.jpg", 484, 484,
                    "Die vier Prämien: gelbe und schwarze Mannschaftswesten mit Tasche, ein Stapel bunter Markierungsteller, "
                    "rote, blaue, grüne und gelbe Gymnastikseile und ein schwarzer Ballkompressor mit Zubehör",
                    credit="Produktbilder: Prämienshop von REWE Scheine für Vereine"),
              top=GAP_BOX),

        topic(b, "Gesundheitstage bei pro optik"),
        prooptik_box(b, t, sp, label="Erinnerung · 8. bis 10. Dezember", head=False,
                     hint="Wer noch keinen Termin hat, bucht ihn bitte jetzt, damit pro optik gut planen kann.", top=GAP_BOX),

        c["sig"]("Fragen zum Neujahrszock oder zur Mitgliederversammlung? Antwortet einfach auf diese E-Mail. "
                 "Wir sehen uns am 5. Dezember!"),
    ])


def numlist(b, t, items):
    """Nummernliste mit zweistelligen roten Nummern (Regeln, Tagesordnung, Aufgaben)."""
    rows = "".join(
        f'<tr><td valign="top" width="40" style="{"border-top:1px solid " + t["line"] + ";" if i > 1 else ""}padding:12px 0;'
        f'font-family:{HEAD};font-size:22px;line-height:24px;color:{RED};">{i:02d}</td>'
        f'<td valign="top" style="{"border-top:1px solid " + t["line"] + ";" if i > 1 else ""}padding:12px 0;">'
        f'<p style="margin:0;font-family:{BODY};font-size:16px;line-height:22px;font-weight:bold;color:{t["heading"]};">{head}</p>'
        f'<p style="margin:2px 0 0 0;font-family:{BODY};font-size:15px;line-height:23px;color:{t["text"]};">{body}</p></td></tr>'
        for i, (head, body) in enumerate(items, 1))
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{rows}</table>'


def content_jahresende(b, t):
    c = parts(b, t)
    sp = c["spacer"]
    s = t["text"]
    aufgaben = [
        ("U9 und U10", "Salate"),
        ("U11 und U12", "Kuchen"),
        ("U13", "herzhafte Snacks"),
        ("U14", "süße Snacks"),
        ("U15", "Betreuung des Catering-Stands"),
        ("U16", "Limonaden und Säfte"),
        ("U19", "Aufbau von 8:00 bis 10:00 Uhr"),
        ("Herren 3", "Hot-Dog-Stand von 11:00 bis 14:00 Uhr"),
        ("Herren 2 und Herren 1", "Abbau von 15:00 bis 17:00 Uhr"),
        ("Damen", "Obst- und Gemüse-Snacks"),
    ]
    team = [
        ("1", "U9 oder U10"), ("1", "U11 oder U12"), ("1", "U13 oder U14"), ("1", "U15 oder U16"),
        ("1", "U19 oder Herren 3"), ("1", "Herren 2 oder Herren 1"), ("1", "Damen"),
    ]
    return "".join([
        b.row(b.label("Dezember 2026") + b.h1("Neues aus dem #bcerfurt"), top=GAP_SECTION),
        b.p("Liebe Mitglieder, liebe Eltern,", top=GAP_BOX),
        b.p("zum Jahresende haben wir drei Themen für euch: ein offenes Training für Mädchen und Frauen, "
            "alle Infos zum Neujahrszock und einen Rückblick auf unsere Mitgliederversammlung."),

        topic(b, "Exklusiv für Mädchen und Frauen"),
        b.box(b.img("2026-12-offenes-training.jpg", 484, 484,
                    "Basketballerin im weißen Erfurt-Trikot mit dem Ball in der Hand in einer hellen Sporthalle mit Holzwänden",
                    credit="Foto: PIARAZZI") +
              b.label("Offenes Training am Dienstag, 15. Dezember") +
              b.ptag("Sonst steht ihr am Spielfeldrand und feuert eure Kinder an. Jetzt seid ihr selbst dran: "
                     "Das offene Training ist die Gelegenheit für <strong>Mütter und große Schwestern</strong>, "
                     "Basketball zum ersten Mal selbst auszuprobieren.", size=15, top=10) +
              b.ptag("Vorkenntnisse braucht ihr keine, nur Lust darauf. Das Training ist ein geschützter Raum für Mädchen ab 16 Jahren "
                     "und Frauen, geleitet von unserer Trainerin <strong>Elena</strong>.", size=15, top=10) +
              '<div style="height:12px;line-height:12px;font-size:1px;">&nbsp;</div>' +
              b.kv_table([
                  ("Wann", "Dienstag, 15. Dezember 2026<br><span style=\"font-weight:normal;\">19:15 bis 20:30 Uhr</span>"),
                  ("Treffpunkt", "19:00 Uhr<br><span style=\"font-weight:normal;\">vor der Domsporthalle</span>"),
                  ("Wo", b.a(DOMSPORTHALLE_MAPS_URL, "Domsporthalle Erfurt", bold=True, color=s)),
                  ("Für", "Mädchen ab 16 Jahren und Frauen"),
                  ("Trainerin", "Elena Faytelson"),
              ], key_w=88) +
              b.ptag("Sagt es gern weiter an Freundinnen und Kolleginnen. Alle Infos zum Teilen stehen unter "
                     + b.a("https://maedchen.bcerfurt.de", "maedchen.bcerfurt.de", bold=True, color=s) + ".", size=15, top=12) +
              sp + b.button(TRAINING_CAL_URL, "Im Kalender eintragen") +
              b.ptag("Fragen vorab? " + b.a(FRAUEN_MAIL, "Schreibt uns eine E-Mail") + ".", size=13, color=t["muted"], top=10),
              top=GAP_BOX),

        topic(b, "Neujahrszock am 2. Januar"),
        b.p("Wir starten gemeinsam ins neue Jahr. Beim Neujahrszock spielen alle Mannschaften des BC Erfurt "
            "zusammen ein Turnier in gemischten Teams."),
        b.box(b.kv_table([
            ("Wann", "Samstag, 2. Januar 2027<br><span style=\"font-weight:normal;\">10:00 bis 16:00 Uhr, Halle öffnet um 9:00 Uhr</span>"),
            ("Wo", b.a(maps(SUEDPARK), "Sporthalle am Südpark", bold=True, color=s) +
                   "<br><span style=\"font-weight:normal;\">Johann-Sebastian-Bach-Straße 7, 99096 Erfurt</span>"),
            ("Wer", "<span style=\"font-weight:normal;\">Alle Mannschaften des BC Erfurt</span>"),
        ], key_w=72) + sp + b.button(ZOCK2_CAL_URL, "Im Kalender eintragen")),
        b.box(b.label("Wichtig") + b.h3("Anmeldung vor Ort bis 9:30 Uhr", level=2) +
              b.ptag("Alle Spielerinnen und Spieler melden sich am Turniertag vor Ort an, "
                     "und zwar <strong>von 9:00 bis spätestens 9:30 Uhr</strong>. Nur so können wir die Teams rechtzeitig einteilen.",
                     size=15, top=10)),

        b.h2("So werden die Teams gemischt"),
        b.p("Jedes Team hat sieben Spielerinnen und Spieler, aus jeder Altersgruppe eine oder einen:"),
        b.row(b.kv_table(team, key_w=40, key_strong=True, val_strong=False), top=8),
        b.p("Ein- und ausgewechselt wird immer altersgerecht. So stehen sich auf dem Platz stets faire Paarungen gegenüber."),

        b.h2("Jede Mannschaft trägt etwas bei"),
        b.p("Damit der Tag für alle gelingt, übernimmt jede Mannschaft eine Aufgabe:"),
        b.row(numlist(b, t, aufgaben), top=8),

        topic(b, "Unser Vorstand ist gewählt"),
        b.box(b.img("2026-12-vorstand-mv.jpg", 484, 363,
                    "Vier Mitglieder des Vorstands sitzen mit Laptops am Tisch vor der Versammlung im Seminarraum") +
              b.label("Mitgliederversammlung am 5. Dezember") +
              b.ptag("Danke an alle, die dabei waren. Alles ist wie geplant gelaufen: Wir haben den 1. Vorsitzenden, "
                     "den 2. Vorsitzenden und den Sportbeauftragten gewählt und die Ergänzung unserer Satzung zum "
                     "Kinderschutz beschlossen.", size=15, top=10) +
              '<div style="height:12px;line-height:12px;font-size:1px;">&nbsp;</div>' +
              b.kv_table([
                  ("1. Vorsitzender", "Alexander Hüller"),
                  ("2. Vorsitzender", "Marc Reimschüssel"),
                  ("Sportbeauftragter", "Aaron Rommeley"),
                  ("Kassenwartin", "Theresia Piszczan"),
                  ("Schriftführer", "David Bretschneider"),
                  ("Schiedsrichter&shy;beauftragter", "Maximilian Paul Reymann"),
              ], key_w=120) +
              b.ptag("Die neue Satzung gilt, sobald sie in das Vereinsregister eingetragen ist.", size=15, top=12) +
              sp + b.button(SATZUNG_URL, "Neue Satzung lesen (PDF)"),
              top=GAP_BOX),

        b.h2("Das Jahr 2025 in Zahlen"),
        b.p("Im Geschäftsbericht hat der Vorstand auf das Jahr 2025 zurückgeschaut. Das Wichtigste in Kürze:"),
        b.row(b.kv_table([
            ("+9.836 €", "Jahresergebnis 2025, unsere Kasse ist stärker als in den Jahren davor"),
            ("312", "Mitglieder aktuell, nach 285 Ende 2025"),
            ("14", "Mannschaften in der Saison 2025/2026"),
            ("2×", "Thüringer Meister: Ü40 Damen und Ü40 Herren"),
            ("12", "Trainerinnen und Trainer bei der Fortbildung, 10.784,70 € für Fortbildung, so viel wie nie zuvor"),
        ], key_w=96, key_strong=True, val_strong=False), top=8),

        c["sig"]("Wir freuen uns auf euch am 15. Dezember in der Domsporthalle und am 2. Januar in der Südparkhalle. "
                 "Habt schöne Feiertage!"),
    ])


CONTENT = {"einladung": content_einladung, "news": content_news, "frauen": content_frauen, "feueralarm": content_feueralarm, "dezember": content_dezember, "jahresende": content_jahresende}


def build(key, issue, mode="send"):
    """mode: send (Gmail-Versand, Bilder von bcerfurt.de), web (Browser-Version auf bcerfurt.de), preview (Bilder eingebettet),
    gmail (Kopiervorlage ohne gehostete Dateien: Logo als Schriftzug, Fotos werden in Gmail eingefuegt)."""
    CUR.clear(); CUR.update(ISSUES[issue])
    t = THEMES[key]
    b = B(t, mode)
    logo = b.asset("bce-logo-header.png", "image/png")
    logo_html = (f'<span style="font-family:{HEAD};font-size:24px;line-height:28px;text-transform:uppercase;color:#FFFFFF;">'
                 f'Basketball <span style="color:{RED};">Club</span> Erfurt</span>' if mode == "gmail" else
                 f'<img src="{logo}" width="220" height="42" alt="Basketball Club Erfurt" style="display:block;width:220px;max-width:100%;height:auto;border:0;font-family:{HEAD};font-size:16px;line-height:20px;color:#FFFFFF;">')
    fl = lambda href, label: b.a(href, label, color="#BDBDBD")
    filler = "&#8199;&#65279;&#847; " * 60  # verhindert, dass Gmail nach dem Preheader Fliesstext anzeigt

    view_link = "" if mode in ("web", "gmail") or not WEB_PAGES else (
        f'<tr><td align="right" style="padding:0 {PX}px 10px {PX}px;font-family:{BODY};font-size:12px;line-height:16px;color:{t["muted"]};">'
        f'{b.a(web_url(issue), "Im Browser ansehen", color=t["muted"])}</td></tr>')

    return _esc_amp(f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="x-apple-disable-message-reformatting">
<meta name="color-scheme" content="{t['scheme']}">
<meta name="supported-color-schemes" content="{t['scheme']}">
<title>{CUR["subject"]}</title>
</head>
<body style="margin:0;padding:0;background:{t['outer']};">
<div style="display:none;font-size:1px;line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;mso-hide:all;">{CUR["preheader"]}{filler}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{t['outer']}" style="background:{t['outer']};">
<tr><td align="center" style="padding:16px 0 32px 0;">
<!--[if mso]><table role="presentation" align="center" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table role="presentation" align="center" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;">
{view_link}
<tr><td height="6" bgcolor="{t['stripe']}" style="height:6px;font-size:1px;line-height:1px;background:{t['stripe']};">&nbsp;</td></tr>
<tr><td bgcolor="{DARK}" style="background:{DARK};padding:22px {PX}px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
    <td valign="middle"><a href="{utm(SITE)}" target="_blank" style="text-decoration:none;">{logo_html}</a></td>
    <td valign="middle" align="right" width="90" style="font-family:{BODY};font-size:11px;line-height:14px;font-weight:bold;letter-spacing:1.5px;text-transform:uppercase;color:#A3A3A3;">Ehrlich.<br>Sportlich.<br>Cool.</td>
  </tr></table>
</td></tr>
<tr><td bgcolor="{t['card']}" style="background:{t['card']};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{CONTENT[issue](b, t)}
</table>
</td></tr>
<tr><td bgcolor="{DARK}" style="background:{DARK};padding:28px {PX}px;font-family:{BODY};font-size:12px;line-height:18px;color:#BDBDBD;">
  <p style="margin:0 0 10px 0;font-family:{HEAD};font-size:18px;line-height:22px;text-transform:uppercase;color:#FFFFFF;">Basketball Club Erfurt e.V.</p>
  <p style="margin:0 0 12px 0;font-family:{BODY};font-size:12px;line-height:18px;color:#BDBDBD;">{fl(utm(SITE), "bcerfurt.de")} &nbsp;·&nbsp; {fl("https://www.instagram.com/bcerfurt/", "Instagram")} &nbsp;·&nbsp; {fl("https://www.tiktok.com/@bcerfurt", "TikTok")} &nbsp;·&nbsp; {fl("mailto:" + SENDER, SENDER)}</p>
  <p style="margin:0 0 12px 0;font-family:{BODY};font-size:12px;line-height:18px;color:#BDBDBD;">Ihr bekommt diese E-Mail, weil ihr Mitglied im BC Erfurt seid oder euer Kind bei uns spielt. {fl(UNSUB, "Vereinsnews abbestellen")}</p>
  <p style="margin:0;font-family:{BODY};font-size:12px;line-height:18px;color:#BDBDBD;">Basketball Club Erfurt e.V. · Leipziger Straße 71 · 99085 Erfurt<br>{fl(SITE + "/impressum", "Impressum")} &nbsp;·&nbsp; {fl(SITE + "/datenschutz", "Datenschutz")}</p>
</td></tr>
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>
</table>
</body>
</html>
""")


def _typo(txt):
    import re
    months = "Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember"
    txt = re.sub(rf"(\d{{1,2}}\.) ({months})", r"\1&nbsp;\2", txt)
    txt = re.sub(r"(\d{5}) ([A-ZÄÖÜ][a-zäöüß]+)", r"\1&nbsp;\2", txt)
    txt = re.sub(r"\b([12]\.) (Vorsitz)", r"\1&nbsp;\2", txt)
    txt = re.sub(r"(\d) (€|%|Uhr|Jahren)", r"\1&nbsp;\2", txt)
    txt = re.sub(r"§ (\d)", r"§&nbsp;\1", txt)
    txt = re.sub(r"(Nr\.) (\d)", r"\1&nbsp;\2", txt)
    txt = txt.replace("Seminarraum 129", "Seminarraum&nbsp;129").replace("E-Mail", "E&#8209;Mail")
    return txt


def _esc_amp(h):
    import re
    h = re.sub(r">([^<]+)<", lambda m: ">" + _typo(m.group(1)) + "<", h)
    return re.sub(r'href="([^"]*)"', lambda m: 'href="' + m.group(1).replace("&amp;", "&").replace("&", "&amp;") + '"', h)


def ics(uid, start, end, summary, location, description):
    esc = lambda s: s.replace(",", "\\,").replace(";", "\\;")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Basketball Club Erfurt e.V.//Vereinsnews//DE",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "BEGIN:VEVENT", f"UID:{uid}", "DTSTAMP:20261013T080000Z",
             f"DTSTART:{start}", f"DTEND:{end}", f"SUMMARY:{esc(summary)}", f"LOCATION:{esc(location)}",
             f"DESCRIPTION:{esc(description)}", f"ORGANIZER;CN=Basketball Club Erfurt e.V.:mailto:{SENDER}",
             "END:VEVENT", "END:VCALENDAR"]
    return ("\r\n".join(lines) + "\r\n").encode("utf-8")


ICS_FILES = {
    "mitgliederversammlung-2026.ics": ics(
        "mv-2026@bcerfurt.de", "20261205T090000Z", "20261205T110000Z", "Mitgliederversammlung BC Erfurt",
        "Landessportbund Thüringen, Seminarraum 129, Werner-Seelenbinder-Straße 1, 99096 Erfurt",
        "Mitgliederversammlung 2026 des Basketball Club Erfurt e.V. mit Vorstandswahlen."),
    "ue40-landesfinale-2026.ics": ics(
        "ue40-landesfinale-2026@bcerfurt.de", "20261121T130000Z", "20261121T183000Z", "Ü40-Landesfinale mit dem BC Erfurt",
        UE40_ORT, "14:00 Halbfinale SG BC Erfurt / BBC Mühlhausen gegen Culture City Weimar. "
                  "16:00 Halbfinale Science City Jena gegen USV Erfurt. 18:00 Finale."),
}

if __name__ == "__main__":
    # Einzige Designvorlage: wie die Mitteilung "Feueralarm" vom 13.11.2026 (Versandmodus "send")
    # (Logo-PNG und Dateien aus assets/ im Repo weblokks/bce_newsletter, keine Web-Version, keine Titelbilder).
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "out")
    only = sys.argv[2:] or list(ISSUES)
    key = "B"   # festgelegt: Hallenlicht
    (out / "versand").mkdir(parents=True, exist_ok=True)
    (out / "assets").mkdir(parents=True, exist_ok=True)
    for issue in only:
        meta = ISSUES[issue]
        (out / "versand" / f"{meta['file']}.html").write_text(build(key, issue, "send"), encoding="utf-8")
        for asset in meta["assets"]:
            if find_asset(asset).exists():
                (out / "assets" / asset).write_bytes(find_asset(asset).read_bytes())
    print("ok", out, only)
