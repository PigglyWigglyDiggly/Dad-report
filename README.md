# Dad-report

Generator kart z atrakcjami na wyjazd do Fuledy — 10 plików PNG 1080×1350,
po jednym na atrakcję (żaglówki, motorówka, quady, rowery, golf, tenis, padel,
masaż, sauna, sala do ćwiczeń).

Każda karta składana jest jako strona HTML i zrzucana przez Chromium
(Playwright): tekst po lewej, rysunkowy motyw SVG w prawym dolnym rogu,
kreski wody i trzciny w tle. Paleta: `#2A5F86` / `#5893B8` / `#9ABFD8`.

## Uruchomienie

```bash
pip install -r requirements.txt
playwright install chromium     # jeśli Chromium nie jest jeszcze w systemie
python3 generate_cards.py
```

PNG-i lądują w `out/`. Przydatne opcje:

| opcja | działanie |
| --- | --- |
| `--out KATALOG` | inny katalog wyjściowy |
| `--reeds PLIK.png` | zdjęcie trzcin w tle; bez niego rysowane są trzciny SVG |
| `--only zaglowki golf` | renderuje tylko wybrane karty |
| `--date`, `--lead`, `--note` | teksty nagłówka, wprowadzenia i stopki |

## Fonty

Cormorant Garamond i Inter pobierają się przy pierwszym uruchomieniu do
`assets/fonts/` (nie są trzymane w repo). Bez dostępu do sieci karty renderują
się na systemowym szeryfie i bezszeryfie — układ zostaje, zmienia się krój.

## Chromium

Skrypt startuje domyślne Chromium Playwrighta. Jeśli wersje się rozjadą,
sam szuka binarki w `PLAYWRIGHT_BROWSERS_PATH` / `/opt/pw-browsers`; można ją
też wskazać wprost przez `CHROMIUM_EXECUTABLE`.
