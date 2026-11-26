#!/usr/bin/env python3
"""Preview of immobilienpreise-kiel.de for Starke.Immobilien.

Writes vorschau/immobilienpreise-kiel/ (overview + one page per Stadtteil).
Run from the repo root: python3 src/kiel/build_kiel.py

All figures come from the Gutachterausschuss für Grundstückswerte in der
Landeshauptstadt Kiel: Immobilienmarktbericht 2026 (Berichtsjahr 2025) and
"Zusätzliche Immobilienmarktinformationen" for the first half of 2026.
Nothing here is estimated; a figure that is not in those reports is not shown.
"""
import html
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = "/vorschau/immobilienpreise-kiel"
OUT = ROOT / BASE.strip("/")
VALUATION_URL = "https://starke.immobilien/immobilienbewertung-kiel/"
REPORT_URL = "https://www.gutachterausschuss-kiel.de/dienstleistungen/marktbericht-marktinformationen/"

# Immobilienmarktbericht 2026, 7.1.4.1: resold condominiums 2025 per Stadtteil.
# (name, sales, avg year built, avg living area m², avg price €/m²)
DISTRICTS = [
    ("Altstadt", 5, 1985, 95, 4900), ("Vorstadt", 4, 1998, 57, 4500),
    ("Exerzierplatz", 27, 1944, 73, 3600), ("Damperhof", 14, 1955, 68, 3850),
    ("Brunswik", 27, 1946, 73, 3800), ("Düsternbrook", 6, 1964, 130, 5750),
    ("Blücherplatz", 46, 1938, 90, 4000), ("Wik", 62, 1961, 66, 3150),
    ("Ravensberg", 51, 1946, 71, 3850), ("Schreventeich", 41, 1933, 61, 3250),
    ("Südfriedhof", 66, 1944, 64, 2750), ("Gaarden-Ost", 32, 1959, 52, 2200),
    ("Gaarden-Süd und Kronsburg", 12, 1962, 65, 2600), ("Hassee", 42, 1967, 75, 2950),
    ("Ellerbek", 28, 1965, 58, 2150), ("Wellingdorf", 12, 1962, 62, 2500),
    ("Holtenau", 21, 1948, 71, 3550), ("Pries", 11, 1982, 78, 2700),
    ("Friedrichsort", 6, 1907, 105, 2500), ("Neumühlen-Dietrichsdorf", 27, 1991, 58, 3050),
    ("Elmschenhagen", 33, 1969, 66, 2350), ("Suchsdorf", 27, 1974, 64, 2900),
    ("Schilksee", 66, 1974, 62, 3100), ("Mettenhof", 69, 1971, 77, 2100),
    ("Russee", 12, 1990, 71, 3100), ("Wellsee", 20, 1981, 69, 2650),
]
FEW_SALES = 10  # below this the average rests on very few contracts

# 6.1.1.2, 6.1.2.2, 6.1.3.2: houses 2025, €/m² living area incl. land, by year built.
# None = fewer than 3 sales, the report gives no value.
HOUSE_CLASSES = ["1919-1949", "1950-1974", "1975-1989", "1990-2001", "2002-2022"]
HOUSES = [
    ("Einfamilienhaus", [3100, 3400, 3450, None, None]),
    ("Doppelhaushälfte, Reihenendhaus", [3000, 3100, 3350, 3800, 4300]),
    ("Reihenmittelhaus", [3000, 2950, 3100, 3200, 3800]),
]

# 7.1.5 and 6.1.5: yearly index, 2014 = 1.00
INDEX_FLATS = [(2015, 1.08), (2016, 1.20), (2017, 1.29), (2018, 1.46), (2019, 1.61), (2020, 1.81),
               (2021, 2.11), (2022, 2.22), (2023, 1.95), (2024, 1.92), (2025, 1.98)]
INDEX_HOUSES = [(2016, 1.17), (2017, 1.25), (2018, 1.32), (2019, 1.43), (2020, 1.61),
                (2021, 1.79), (2022, 1.91), (2023, 1.73), (2024, 1.70), (2025, 1.82)]

SOURCE_SHORT = "Quelle: Gutachterausschuss für Grundstückswerte in der Landeshauptstadt Kiel, Immobilienmarktbericht 2026"


def eur(n):
    return f"{n:,}".replace(",", ".")


def slug(name):
    table = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", " ": "-"})
    return name.lower().translate(table)


def district_url(name):
    return f"{BASE}/stadtteil/{slug(name)}/"


RANKED = sorted(DISTRICTS, key=lambda d: -d[4])
MAX_PRICE = RANKED[0][4]


# Schematic position of each Stadtteil on an 8-column tile map (row, column), north at the top.
# Read off the district map in the report (7.1.4.2); positions are approximate, not to scale.
TILE_POS = {
    "Schilksee": (0, 3), "Pries": (1, 3), "Friedrichsort": (1, 4), "Holtenau": (2, 3), "Suchsdorf": (3, 1),
    "Wik": (3, 3), "Ravensberg": (4, 2), "Blücherplatz": (4, 3), "Düsternbrook": (4, 4),
    "Neumühlen-Dietrichsdorf": (4, 7), "Mettenhof": (5, 0), "Schreventeich": (5, 2), "Brunswik": (5, 3),
    "Exerzierplatz": (6, 2), "Damperhof": (6, 3), "Altstadt": (6, 4), "Ellerbek": (6, 6), "Wellingdorf": (6, 7),
    "Südfriedhof": (7, 2), "Vorstadt": (7, 3), "Gaarden-Ost": (7, 5), "Russee": (8, 0), "Hassee": (8, 1),
    "Gaarden-Süd und Kronsburg": (8, 3), "Elmschenhagen": (8, 5), "Wellsee": (9, 4),
}
TILE_SHORT = {"Neumühlen-Dietrichsdorf": "Neumühlen-D.", "Gaarden-Süd und Kronsburg": "Gaarden-Süd"}
BUCKETS = [(4000, "b5", "ab 4.000 €"), (3500, "b4", "3.500 bis 3.999 €"), (3000, "b3", "3.000 bis 3.499 €"),
           (2500, "b2", "2.500 bis 2.999 €"), (0, "b1", "unter 2.500 €")]
DEFAULT_DISTRICT = "Holtenau"


def bucket(price):
    return next(cls for limit, cls, _ in BUCKETS if price >= limit)


def layout(title, description, body):
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="stylesheet" href="{BASE}/kiel.css">
</head>
<body>
<p class="preview">Vorschau für Starke.Immobilien. Entwurf von Moritz Hofmann, nicht öffentlich verlinkt.</p>
<header class="top">
  <a class="brand" href="{BASE}/"><img src="{BASE}/img/starke-logo.png" alt="Starke.Immobilien" width="81" height="54"><span>Immobilienpreise Kiel</span></a>
  <nav aria-label="Seitenbereiche">
    <a href="{BASE}/#stadtteile">Stadtteile</a>
    <a href="{BASE}/#haeuser">Häuser</a>
    <a href="{BASE}/#entwicklung">Entwicklung</a>
    <a class="pill lime" href="{VALUATION_URL}">Wert ermitteln</a>
  </nav>
</header>
<main>
{body}
</main>
<footer class="foot">
  <p>Ein Angebot von Christiane Starke, cs-direkt Starke.Immobilien, Dorfstraße 21, 24109 Melsdorf/Kiel. <a href="https://www.starke.immobilien">starke.immobilien</a></p>
  <p>{SOURCE_SHORT} (Berichtsjahr 2025) und Zusätzliche Immobilienmarktinformationen 1. Halbjahr 2026. Beide Berichte stehen <a href="{REPORT_URL}">beim Gutachterausschuss</a> zum Abruf bereit.</p>
  <p>Diese Vorschau liegt auf hofmannmoritz.com. <a href="/impressum.html">Impressum</a> · <a href="/datenschutz.html">Datenschutz</a></p>
</footer>
<script>{MAP_JS}</script>
</body>
</html>
"""


# One script for every page: the Stadtteil select in the hero, the tile map, the newsletter stub.
MAP_JS = """
(function () {
  var pick = document.getElementById('stadtteil-wahl');
  if (pick) {
    pick.form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (pick.value) { location.href = pick.value; }
    });
  }
  var tiles = document.querySelectorAll('.tile');
  var card = document.getElementById('auswahl');
  function show(tile) {
    tiles.forEach(function (t) { t.setAttribute('aria-pressed', t === tile ? 'true' : 'false'); });
    var d = tile.dataset;
    card.querySelector('[data-f=name]').textContent = d.name;
    card.querySelector('[data-f=price]').textContent = d.price + ' €';
    card.querySelector('[data-f=facts]').textContent = 'je m², Platz ' + d.rank + ' von ' + tiles.length + ', aus ' + d.sales + ' Verkäufen.';
    var more = card.querySelector('[data-f=more]');
    more.textContent = 'Mehr zu ' + d.name;
    more.href = d.url;
    card.querySelector('[data-f=few]').hidden = Number(d.sales) >= Number(card.dataset.few);
  }
  tiles.forEach(function (t) { t.addEventListener('click', function () { show(t); }); });
  var form = document.getElementById('signup');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      document.getElementById('signup-note').hidden = false;
    });
  }
})();
"""


def district_map(selected, heading):
    """Tile map of all districts plus the card for the selected one. Tiles are buttons: a click fills the card."""
    tiles = []
    for name, sales, built, area, price in DISTRICTS:
        row, col = TILE_POS[name]
        rank = RANKED.index((name, sales, built, area, price)) + 1
        pressed = "true" if name == selected else "false"
        tiles.append(
            f'<button type="button" class="tile {bucket(price)}" style="grid-row:{row + 1};grid-column:{col + 1}" aria-pressed="{pressed}" '
            f'data-name="{html.escape(name)}" data-price="{eur(price)}" data-rank="{rank}" data-sales="{sales}" data-url="{district_url(name)}">'
            f'<span>{html.escape(TILE_SHORT.get(name, name))}</span><b>{eur(price)}</b></button>')
    legend = "".join(f'<li><i class="{cls}"></i>{label}</li>' for _, cls, label in reversed(BUCKETS))
    name, sales, built, area, price = next(d for d in DISTRICTS if d[0] == selected)
    rank = RANKED.index((name, sales, built, area, price)) + 1
    few_hidden = "" if sales < FEW_SALES else " hidden"
    return f"""<section id="stadtteile" class="mapsection">
  <div class="intro">
    {heading}
    <p>Durchschnittlicher Kaufpreis je Quadratmeter für weiterverkaufte Eigentumswohnungen im Jahr 2025. Tippen Sie auf einen Stadtteil.</p>
  </div>
  <div class="maprow">
    <div class="mapcol">
      <div class="mapscroll"><div class="tilemap">
{chr(10).join(tiles)}
        <span class="foerde" aria-hidden="true">KIELER FÖRDE</span>
      </div></div>
      <p class="small">Schematische Lage der Stadtteile, nicht maßstäblich. Norden ist oben. Auf dem Handy lässt sich die Karte seitlich verschieben.</p>
    </div>
    <aside class="pickcol">
      <div class="pick" id="auswahl" data-few="{FEW_SALES}" aria-live="polite">
        <span class="eyebrow">Ausgewählt</span>
        <strong data-f="name">{html.escape(name)}</strong>
        <b data-f="price">{eur(price)} €</b>
        <span data-f="facts">je m², Platz {rank} von {len(RANKED)}, aus {sales} Verkäufen.</span>
        <span class="warn" data-f="few"{few_hidden}>Wenige Verkäufe: Eine einzelne Wohnung kann diesen Wert stark verschieben.</span>
        <a data-f="more" href="{district_url(name)}">Mehr zu {html.escape(name)}</a>
        <a class="pill blue" href="{VALUATION_URL}">Wohnungswert ermitteln</a>
      </div>
      <ul class="legend">{legend}</ul>
    </aside>
  </div>
</section>"""


def broker_block():
    return f"""<section class="band grey">
  <div class="broker">
    <img src="{BASE}/img/starke-buero.jpg" alt="Im Büro von Starke.Immobilien" width="1024" height="683" loading="lazy">
    <div>
      <h2>Der Durchschnitt ist nicht Ihr Haus.</h2>
      <p>Lage, Zustand und Grundriss verschieben den Preis nach oben oder unten. Christiane Starke ermittelt den Wert Ihrer Immobilie. Beratung und Service sind für Eigentümer bis zum Verkauf kostenlos.</p>
      <div class="buttons">
        <a class="pill blue" href="{VALUATION_URL}">Wert online ermitteln</a>
        <a class="pill ghost" href="https://starke.immobilien/kontakt/">Kontakt aufnehmen</a>
      </div>
    </div>
  </div>
</section>"""


def signup_block():
    return """<section class="signuprow">
  <div>
    <h2>Preis-Update Kiel</h2>
    <p>Der Gutachterausschuss veröffentlicht zweimal im Jahr neue Zahlen. Sie bekommen sie als kurze E-Mail.</p>
  </div>
  <form id="signup">
    <label for="signup-mail">E-Mail-Adresse</label>
    <div class="row"><input id="signup-mail" type="email" placeholder="name@beispiel.de" autocomplete="email"><button type="submit" class="pill lime">Anmelden</button></div>
    <p class="small" id="signup-note" hidden>In der Vorschau ist die Anmeldung noch nicht aktiv. Es wurde nichts gespeichert.</p>
  </form>
</section>"""


def index_chart():
    w, h, left, right, top, bottom = 680, 300, 44, 150, 16, 34
    lo, hi, y0, y1 = 0.9, 2.3, 2015, 2025

    def x(year):
        return left + (year - y0) / (y1 - y0) * (w - left - right)

    def y(v):
        return top + (hi - v) / (hi - lo) * (h - top - bottom)

    parts = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Preisindex für Eigentumswohnungen und Häuser in Kiel, 2014 gleich 1,00">']
    for v in (1.0, 1.4, 1.8, 2.2):
        parts.append(f'<line class="grid" x1="{left}" x2="{w - right}" y1="{y(v):.1f}" y2="{y(v):.1f}"/>')
        parts.append(f'<text class="axis" x="{left - 8}" y="{y(v) + 4:.1f}" text-anchor="end">{str(v).replace(".", ",")}0</text>')
    for year in range(y0, y1 + 1, 2):
        parts.append(f'<text class="axis" x="{x(year):.1f}" y="{h - 10}" text-anchor="middle">{year}</text>')
    for cls, series, label in (("flats", INDEX_FLATS, "Wohnungen"), ("houses", INDEX_HOUSES, "Häuser")):
        pts = " ".join(f"{x(a):.1f},{y(b):.1f}" for a, b in series)
        parts.append(f'<polyline class="line {cls}" points="{pts}"/>')
        ly, lv = series[-1]
        parts.append(f'<circle class="dot {cls}" cx="{x(ly):.1f}" cy="{y(lv):.1f}" r="4"/>')
        parts.append(f'<text class="end {cls}" x="{x(ly) + 10:.1f}" y="{y(lv) + 4:.1f}">{label} {str(lv).replace(".", ",")}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def district_rows():
    rows = []
    for name, sales, built, area, price in RANKED:
        few = ' <span class="few">wenige Verkäufe</span>' if sales < FEW_SALES else ""
        rows.append(
            f'<tr><td data-v="{html.escape(name)}"><a href="{district_url(name)}">{html.escape(name)}</a>{few}</td>'
            f'<td class="num" data-v="{price}"><span class="bar" style="--w:{price / MAX_PRICE * 100:.0f}%"></span><b>{eur(price)} €</b></td>'
            f'<td class="num" data-v="{sales}">{sales}</td>'
            f'<td class="num" data-v="{area}">{area} m²</td>'
            f'<td class="num" data-v="{built}">{built}</td></tr>')
    return "\n".join(rows)


def house_rows():
    rows = []
    for kind, values in HOUSES:
        cells = "".join(f'<td class="num">{eur(v) + " €" if v else "<span class=nodata>kein Wert</span>"}</td>' for v in values)
        rows.append(f"<tr><td>{kind}</td>{cells}</tr>")
    return "\n".join(rows)


SORT_JS = """<script>
document.querySelectorAll('#stadtteil-tabelle th button').forEach(function (btn, i) {
  btn.addEventListener('click', function () {
    var body = document.querySelector('#stadtteil-tabelle tbody');
    var dir = btn.dataset.dir === 'asc' ? 'desc' : 'asc';
    document.querySelectorAll('#stadtteil-tabelle th button').forEach(function (b) { delete b.dataset.dir; });
    btn.dataset.dir = dir;
    var rows = Array.prototype.slice.call(body.rows);
    rows.sort(function (a, b) {
      var x = a.cells[i].dataset.v, y = b.cells[i].dataset.v;
      var r = i === 0 ? x.localeCompare(y, 'de') : Number(x) - Number(y);
      return dir === 'asc' ? r : -r;
    });
    rows.forEach(function (r) { body.appendChild(r); });
  });
});
</script>"""


def index_page():
    head = "".join(f'<th class="num">{c}</th>' for c in HOUSE_CLASSES)
    options = "".join(f'<option value="{district_url(d[0])}">{html.escape(d[0])}</option>' for d in sorted(DISTRICTS))
    body = f"""<section class="band blue hero">
  <div class="heroin">
    <div class="herotext">
      <h1>Was kostet der Quadratmeter in Ihrem Stadtteil?</h1>
      <p class="lead">Preise aus echten Kaufverträgen für 26 Kieler Stadtteile, ausgewertet vom Gutachterausschuss der Stadt.</p>
      <form class="finder">
        <label for="stadtteil-wahl">Ihr Stadtteil</label>
        <div class="row"><select id="stadtteil-wahl"><option value="">Stadtteil wählen</option>{options}</select><button type="submit" class="pill blue">Preis anzeigen</button></div>
      </form>
    </div>
    <div class="citycard">
      <span class="eyebrow">Kiel gesamt, 1. Halbjahr 2026</span>
      <div><b>2.900 €</b><span>je m² Eigentumswohnung (60-100 m², Weiterverkauf), 4 % über dem Jahresmittel 2025</span></div>
      <hr>
      <div><b>3.300 €</b><span>je m² Ein- und Zweifamilienhaus oder Reihenhaus, 1 % über dem Jahresmittel 2025</span></div>
    </div>
  </div>
</section>

{district_map(DEFAULT_DISTRICT, "<h2>Wohnungspreise nach Stadtteil</h2>")}

<section id="tabelle">
  <h2>Alle 26 Stadtteile als Tabelle</h2>
  <p>Ein Klick auf die Spaltenüberschrift sortiert die Tabelle.</p>
  <div class="tablewrap">
  <table id="stadtteil-tabelle">
    <thead><tr>
      <th><button type="button">Stadtteil</button></th>
      <th class="num"><button type="button" data-dir="desc">Preis je m²</button></th>
      <th class="num"><button type="button">Verkäufe</button></th>
      <th class="num"><button type="button">Ø Wohnfläche</button></th>
      <th class="num"><button type="button">Ø Baujahr</button></th>
    </tr></thead>
    <tbody>
{district_rows()}
    </tbody>
  </table>
  </div>
  <p class="small">{SOURCE_SHORT}, Abschnitt 7.1.4. Ausgewertet sind Kaufverträge mit Angabe der Wohnfläche. Für Stadtteile, die hier fehlen, nennt der Bericht keinen Wert. Bei weniger als {FEW_SALES} Verkäufen kann eine einzelne Wohnung den Durchschnitt stark verschieben.</p>
</section>

<section id="haeuser">
  <h2>Hauspreise nach Baujahr</h2>
  <p>Kaufpreis je Quadratmeter Wohnfläche einschließlich Grundstück, stadtweit, Jahr 2025.</p>
  <div class="tablewrap">
  <table>
    <thead><tr><th>Haustyp, Baujahr</th>{head}</tr></thead>
    <tbody>
{house_rows()}
    </tbody>
  </table>
  </div>
  <p class="small">{SOURCE_SHORT}, Abschnitte 6.1.1 bis 6.1.3. Wohnflächen 70-140 m², beim Einfamilienhaus 90-160 m², ohne Top-Lagen. Kein Wert heißt: weniger als 3 Verkäufe. Neue Doppelhaushälften und Reihenendhäuser im Erstbezug kosteten 2025 im Schnitt 5.100 € je m², neue Eigentumswohnungen 5.700 € je m².</p>
</section>

<section id="entwicklung">
  <h2>So haben sich die Preise entwickelt</h2>
  <p>Wohnungen kosteten 2025 im Jahresmittel fast doppelt so viel wie 2014. Der Höchststand war 2022, danach gaben die Preise nach. 2025 lagen sie wieder leicht über dem Vorjahr.</p>
  <figure class="chart">
{index_chart()}
    <figcaption>Preisindex, 2014 = 1,00. Wohnungen: Weiterverkauf, 60-100 m², ohne Düsternbrook. Häuser: Ein- und Zweifamilienhäuser, Reihenhäuser. {SOURCE_SHORT}, Abschnitte 6.1.5 und 7.1.5.</figcaption>
  </figure>
</section>

{broker_block()}

{signup_block()}
{SORT_JS}"""
    return layout("Immobilienpreise Kiel 2026: Preise je Stadtteil",
                  "Kaufpreise für Wohnungen und Häuser in Kiel nach Stadtteil, aus dem Immobilienmarktbericht 2026 des Gutachterausschusses.", body)


def district_page(d):
    name, sales, built, area, price = d
    rank = RANKED.index(d) + 1
    total = round(price * area, -3)
    few = (f'<p class="herowarn">Dieser Wert beruht auf nur {sales} Verkäufen. Eine einzelne Wohnung kann ihn stark verschieben.</p>'
           if sales < FEW_SALES else "")
    body = f"""<section class="band blue hero">
  <div class="heroin">
    <div class="herotext">
      <p class="crumb"><a href="{BASE}/#stadtteile">Alle Stadtteile</a></p>
      <h1>Wohnungspreise in {html.escape(name)}</h1>
      <p class="lead">Die verkauften Wohnungen hatten im Schnitt {area} m². Bei {eur(price)} € je m² sind das rund {eur(int(total))} € je Wohnung. Das ist ein Rechenbeispiel aus den beiden Durchschnittswerten, kein Preis für eine bestimmte Wohnung.</p>
      {few}
    </div>
    <div class="citycard">
      <span class="eyebrow">{html.escape(name)}, Durchschnitt 2025</span>
      <div><b>{eur(price)} €</b><span>je m² Eigentumswohnung, Weiterverkauf</span></div>
      <hr>
      <div class="facts"><span><strong>Platz {rank} von {len(RANKED)}</strong> unter den Kieler Stadtteilen, Platz 1 ist der teuerste</span><span><strong>{sales} Verkäufe</strong> ausgewertet, Ø Baujahr {built}</span></div>
    </div>
  </div>
</section>

{district_map(name, "<h2>" + html.escape(name) + " im Vergleich</h2>")}

{broker_block()}

{signup_block()}"""
    return layout(f"Wohnungspreise {name} (Kiel): {eur(price)} € je m²",
                  f"Durchschnittlicher Kaufpreis für Eigentumswohnungen in Kiel-{name} im Jahr 2025, aus dem Immobilienmarktbericht des Gutachterausschusses.", body)


def main():
    src = pathlib.Path(__file__).parent
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copyfile(src / "kiel.css", OUT / "kiel.css")
    for folder in ("img", "fonts"):
        shutil.copytree(src / folder, OUT / folder)
    (OUT / "index.html").write_text(index_page(), encoding="utf-8")
    for d in DISTRICTS:
        target = OUT / "stadtteil" / slug(d[0])
        target.mkdir(parents=True)
        (target / "index.html").write_text(district_page(d), encoding="utf-8")
    print(f"wrote {1 + len(DISTRICTS)} pages to {OUT}")


if __name__ == "__main__":
    main()
