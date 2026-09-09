#!/usr/bin/env python3
"""Renderuje karty atrakcji Fuleda (1080x1350) do plikow PNG.

Kazda karta to strona HTML zlozona w Chromium przez Playwright: tekst po lewej,
rysunkowy motyw SVG w prawym dolnym rogu, kreski wody i trzciny w tle.

    python3 generate_cards.py --out out --reeds sciezka/do/trzcin.png

Fonty (Cormorant Garamond, Inter) sa pobierane raz do assets/fonts/. Jesli nie
da sie ich pobrac, karty renderuja sie na systemowym szeryfie i bezszeryfie.
"""

import argparse
import base64
import glob
import os
import random
import sys
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
FONTS = {
    "CormorantGaramond.ttf":
        "https://raw.githubusercontent.com/google/fonts/main/ofl/"
        "cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf",
    "Inter.ttf":
        "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/"
        "Inter%5Bopsz,wght%5D.ttf",
}

DEEP, MID, PALE = "#2A5F86", "#5893B8", "#9ABFD8"

S = f'stroke="{DEEP}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"'
M = f'stroke="{MID}" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"'
P = f'stroke="{PALE}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"'

# Kazdy motyw ma viewBox 0 0 460 460, linia wody siedzi na y=400.
MOTIFS = {
"zaglowki": f'''
<path d="M105 400 H395 L362 448 H140 Z" {S}/>
<line x1="252" y1="400" x2="252" y2="110" {S}/>
<path d="M262 128 L262 382 H402 Q330 290 262 128 Z" {S} fill="{PALE}" fill-opacity="0.45"/>
<path d="M240 160 L240 382 H118 Z" {M}/>
<path d="M60 468 Q90 458 120 468" {P}/>
''',
"motorowka": f'''
<path d="M70 400 L410 400 L442 352 Q432 332 405 332 H140 Q95 342 70 400 Z" {S}/>
<path d="M285 332 L305 282 H372 L352 332" {S}/>
<line x1="150" y1="366" x2="260" y2="366" {P}/>
<path d="M10 420 Q40 408 70 420" {M}/>
<path d="M0 448 Q35 436 70 448 Q105 460 140 448" {P}/>
<path d="M330 428 Q380 418 430 428" {P}/>
''',
"quady": f'''
<circle cx="140" cy="358" r="42" stroke="{DEEP}" stroke-width="11" fill="none"/>
<circle cx="140" cy="358" r="13" {M}/>
<circle cx="330" cy="358" r="42" stroke="{DEEP}" stroke-width="11" fill="none"/>
<circle cx="330" cy="358" r="13" {M}/>
<path d="M95 315 Q120 268 190 268 H285 Q330 268 372 312" {S}/>
<path d="M185 268 V330 M285 268 V330" {M}/>
<path d="M300 268 L318 222 M286 222 H352" {S}/>
<path d="M150 262 H240" {M}/>
<path d="M40 418 Q60 408 82 418 M380 418 Q400 408 422 418" {P}/>
''',
"rowery": f'''
<circle cx="130" cy="340" r="60" {S}/>
<circle cx="330" cy="340" r="60" {S}/>
<path d="M130 340 L205 238 L232 340 Z" {S}/>
<path d="M205 238 L305 244 L330 340 M232 340 L305 244" {S}/>
<path d="M305 244 L322 222 M183 236 H225" {M}/>
<circle cx="232" cy="340" r="9" {M}/>
''',
"golf": f'''
<path d="M0 400 Q230 322 460 400" {P}/>
<line x1="300" y1="380" x2="300" y2="175" {S}/>
<path d="M300 175 L375 202 L300 230 Z" {S} fill="{PALE}" fill-opacity="0.5"/>
<ellipse cx="300" cy="380" rx="32" ry="9" {M}/>
<circle cx="168" cy="368" r="14" {M}/>
<path d="M162 365 Q168 360 174 365 M160 372 Q168 378 176 372" {P}/>
''',
"tenis": f'''
<ellipse cx="200" cy="232" rx="92" ry="118" stroke="{DEEP}" stroke-width="9" fill="none"/>
<path d="M160 130 V334 M180 118 V346 M200 114 V350 M220 118 V346 M240 130 V334" {P}/>
<path d="M112 190 H288 M108 232 H292 M112 274 H288" {P}/>
<path d="M200 350 V400" stroke="{DEEP}" stroke-width="14" stroke-linecap="round"/>
<circle cx="338" cy="374" r="26" {M}/>
<path d="M320 356 Q338 374 320 392 M356 356 Q338 374 356 392" {P}/>
''',
"padel": f'''
<rect x="112" y="140" width="176" height="196" rx="66" stroke="{DEEP}" stroke-width="9" fill="none"/>
<g fill="{PALE}">
<circle cx="170" cy="200" r="7"/><circle cx="200" cy="200" r="7"/><circle cx="230" cy="200" r="7"/>
<circle cx="155" cy="238" r="7"/><circle cx="185" cy="238" r="7"/><circle cx="215" cy="238" r="7"/><circle cx="245" cy="238" r="7"/>
<circle cx="170" cy="276" r="7"/><circle cx="200" cy="276" r="7"/><circle cx="230" cy="276" r="7"/>
</g>
<path d="M200 336 V400" stroke="{DEEP}" stroke-width="16" stroke-linecap="round"/>
<circle cx="338" cy="374" r="26" {M}/>
<path d="M320 356 Q338 374 320 392 M356 356 Q338 374 356 392" {P}/>
''',
"masaz": f'''
<ellipse cx="220" cy="378" rx="112" ry="22" {S}/>
<ellipse cx="220" cy="338" rx="86" ry="20" {S}/>
<ellipse cx="220" cy="303" rx="60" ry="17" {M}/>
<path d="M345 250 Q420 205 440 135 Q365 150 345 250 Z" {M}/>
<path d="M348 246 Q385 200 425 150" {P}/>
''',
"sauna": f'''
<path d="M150 300 L172 400 H312 L334 300" {S}/>
<path d="M136 300 H348" {S}/>
<path d="M175 298 Q242 222 309 298" {M}/>
<path d="M340 376 L412 252" {M}/>
<circle cx="418" cy="240" r="17" {M}/>
<path d="M200 262 Q184 232 202 200 Q220 168 204 138" {P}/>
<path d="M242 250 Q226 220 244 188 Q262 156 246 126" {P}/>
<path d="M284 262 Q268 232 286 200 Q304 168 288 138" {P}/>
''',
"sala": f'''
<line x1="118" y1="372" x2="342" y2="372" stroke="{DEEP}" stroke-width="12" stroke-linecap="round"/>
<rect x="86" y="322" width="30" height="78" rx="6" {S}/>
<rect x="116" y="336" width="22" height="64" rx="5" {M}/>
<rect x="344" y="322" width="30" height="78" rx="6" {S}/>
<rect x="322" y="336" width="22" height="64" rx="5" {M}/>
<path d="M180 296 Q230 240 280 296" {P}/>
''',
}

CARDS = [
 ("zaglowki", "Żaglówki",
  "Wiatr od jeziora, biały żagiel i cisza, która działa lepiej niż urlop. Spotkamy się na pomoście."),
 ("motorowka", "Motorówka<br>i skutery wodne",
  "Trochę prędkości, trochę wody w twarz i dużo śmiechu. Weź strój kąpielowy."),
 ("quady", "Quady",
  "Leśne dukty, trochę błota i silnik, który nie lubi delikatności. Ubierz się w coś, czego nie żal."),
 ("rowery", "Rowery",
  "Spokojne tempo, mazurskie drogi i widoki, które warto mijać powoli."),
 ("golf", "Golf",
  "Zielona trawa, poranne słońce i pierwszy udany swing. Sprzęt czeka na miejscu."),
 ("tenis", "Tenis",
  "Kort, piłka i porządna partia. Weź buty, w których nie boisz się biegać."),
 ("padel", "Padel",
  "Szybki, towarzyski i wciągający od pierwszego serwisu. Rakietki dostaniesz na miejscu."),
 ("masaz", "Masaż",
  "Godzina tylko dla Ciebie. Bez telefonu, bez planu, tylko spokój."),
 ("sauna", "Sauna",
  "Ciepło, cisza i jezioro na wyciągnięcie ręki, gdyby zrobiło się za gorąco."),
 ("sala", "Sala do ćwiczeń",
  "Krótki trening z widokiem na jezioro. Wystarczą wygodne buty i dobry humor."),
]


def chromium_path():
    """Sciezka do zainstalowanego Chromium, gdy nie zgadza sie on z wersja Playwrighta."""
    explicit = os.environ.get("CHROMIUM_EXECUTABLE")
    if explicit:
        return explicit
    roots = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or "", "/opt/pw-browsers"]
    for root in roots:
        if not root:
            continue
        for pattern in ("chromium-*/chrome-linux/chrome",
                        "chromium_headless_shell-*/chrome-linux/chrome-headless-shell"):
            found = sorted(glob.glob(os.path.join(root, pattern)))
            if found:
                return found[-1]
    return None


def launch_chromium(p):
    """Startuje Chromium; po niezgodnosci wersji probuje binarki znalezionej na dysku."""
    try:
        return p.chromium.launch()
    except Exception:
        path = chromium_path()
        if not path:
            raise
        print(f"uwaga: uzywam Chromium z {path}", file=sys.stderr)
        return p.chromium.launch(executable_path=path)


def b64(path):
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode()


def font_face(name, filename, offline_ok=True):
    """Zwraca @font-face z wbudowanym fontem albo pusty string (fallback systemowy)."""
    path = os.path.join(FONT_DIR, filename)
    if not os.path.exists(path):
        os.makedirs(FONT_DIR, exist_ok=True)
        try:
            urllib.request.urlretrieve(FONTS[filename], path)
        except Exception as exc:                      # brak sieci / zablokowany host
            if os.path.exists(path):
                os.remove(path)
            if not offline_ok:
                raise
            print(f"uwaga: nie pobrano {filename} ({exc}) - fallback systemowy",
                  file=sys.stderr)
            return ""
    return (f"@font-face {{ font-family:'{name}'; "
            f"src:url(data:font/ttf;base64,{b64(path)}) format('truetype'); "
            f"font-weight:100 900; }}")


def reeds_svg():
    """Rysunkowe trzciny - uzywane, gdy nie podano zdjecia przez --reeds."""
    random.seed(11)
    parts = []
    for i in range(9):
        x = 24 + i * 32 + random.randint(-6, 6)
        h = random.randint(300, 500)
        bend = random.choice((-1, 1)) * random.randint(18, 46)
        top = 520 - h
        parts.append(
            f'<path d="M{x} 520 Q{x + bend // 2} {top + h // 3} {x + bend} {top}" '
            f'stroke="{PALE if i % 2 else MID}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        if i % 3 != 1:                                # co jakas lodyga - palka wodna
            parts.append(
                f'<rect x="{x + bend - 8}" y="{top}" width="16" height="74" rx="8" '
                f'fill="{MID if i % 2 else PALE}"/>')
    return "\n".join(parts)


def water_dashes():
    """Trzy rzedy kresek po prawej stronie, w rytmie grafiki wzorcowej."""
    random.seed(7)
    rows = [1227, 1248, 1269]
    out = []
    for y in rows:
        x = 560
        while x < 1030:
            w = random.randint(60, 150)
            if x + w > 1030:
                w = 1030 - x
            out.append(f'<line x1="{x}" y1="{y}" x2="{x + w}" y2="{y}" '
                       f'stroke="{PALE}" stroke-width="5" stroke-linecap="round"/>')
            x += w + random.randint(45, 110)
    return "\n".join(out)


HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
{serif_face}
{sans_face}
html,body {{ margin:0; }}
.card {{ position:relative; width:1080px; height:1350px; background:#fff; overflow:hidden; font-family:'Cormorant',Garamond,serif; color:{deep}; }}
.text {{ position:absolute; left:96px; top:128px; width:880px; }}
.date {{ font-family:'Inter',sans-serif; font-weight:450; font-size:26px; color:{mid}; margin-bottom:112px; }}
.lead {{ font-size:46px; font-weight:400; color:{mid}; margin-bottom:6px; }}
.name {{ margin-left:-4px; font-size:124px; line-height:1.0; font-weight:500; letter-spacing:-0.01em; margin-bottom:26px; }}
.name.long {{ font-size:104px; }}
.copy {{ width:660px; font-size:40px; line-height:1.3; font-weight:400; font-style:italic; color:{deep}; margin-bottom:34px; }}
.note {{ font-family:'Inter',sans-serif; font-size:21px; font-weight:400; color:{mid}; }}
.reeds {{ position:absolute; left:64px; bottom:60px; height:520px; }}
.motif {{ position:absolute; left:560px; top:827px; width:460px; height:460px; }}
.water {{ position:absolute; left:0; top:0; }}
</style></head><body>
<div class="card">
  <div class="text">
  <div class="date">{date}</div>
  <div class="lead">{lead}</div>
  <div class="name {longcls}">{name}</div>
  <div class="copy">{copy}</div>
  <div class="note">{note}</div>
  </div>
  {reeds}
  <svg class="water" width="1080" height="1350" xmlns="http://www.w3.org/2000/svg">{water}</svg>
  <svg class="motif" viewBox="0 0 460 460" xmlns="http://www.w3.org/2000/svg">{motif}</svg>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(ROOT, "out"),
                    help="katalog na pliki PNG (domyslnie ./out)")
    ap.add_argument("--reeds", default=os.environ.get("FULEDA_REEDS"),
                    help="zdjecie trzcin w tle; bez niego rysowane sa trzciny SVG")
    ap.add_argument("--date", default="Fuleda, drugi dzień")
    ap.add_argument("--lead", default="Twoja atrakcja 15 września to")
    ap.add_argument("--note", default="Godzinę i miejsce zbiórki znajdziesz w treści maila.")
    ap.add_argument("--only", nargs="*", choices=sorted(MOTIFS),
                    help="renderuj tylko wybrane karty")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)

    serif_face = font_face("Cormorant", "CormorantGaramond.ttf")
    sans_face = font_face("Inter", "Inter.ttf")

    if args.reeds:
        reeds = f'<img class="reeds" src="data:image/png;base64,{b64(args.reeds)}">'
    else:
        reeds = ('<svg class="reeds" width="316" height="520" viewBox="0 0 316 520" '
                 f'xmlns="http://www.w3.org/2000/svg">{reeds_svg()}</svg>')

    water = water_dashes()
    cards = [c for c in CARDS if not args.only or c[0] in args.only]

    with sync_playwright() as p:
        browser = launch_chromium(p)
        page = browser.new_page(viewport={"width": 1080, "height": 1350},
                                device_scale_factor=2)
        for key, name, copy in cards:
            html = HTML.format(
                serif_face=serif_face, sans_face=sans_face,
                deep=DEEP, mid=MID,
                date=args.date, lead=args.lead, note=args.note,
                longcls="long" if "<br>" in name else "",
                name=name, copy=copy,
                reeds=reeds, water=water, motif=MOTIFS[key])
            page.set_content(html)
            page.wait_for_timeout(250)
            path = os.path.join(args.out, f"fuleda_{key}.png")
            page.locator(".card").screenshot(path=path)
            print("ok", path)
        browser.close()


if __name__ == "__main__":
    main()
