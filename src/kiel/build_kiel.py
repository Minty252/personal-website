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


def layout(title, description, body):
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="stylesheet" href="/assets/fonts.css">
<link rel="stylesheet" href="{BASE}/kiel.css">
</head>
<body>
<p class="preview">Vorschau für Starke.Immobilien. Entwurf von Moritz Hofmann, nicht öffentlich verlinkt.</p>
<header class="top">
  <a class="brand" href="{BASE}/">Immobilienpreise Kiel</a>
  <nav aria-label="Seitenbereiche">
    <a href="{BASE}/#stadtteile">Stadtteile</a>
    <a href="{BASE}/#haeuser">Häuser</a>
    <a href="{BASE}/#entwicklung">Entwicklung</a>
    <a class="cta" href="{VALUATION_URL}">Wert ermitteln</a>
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
</body>
</html>
"""


def valuation_block():
    return f"""<section class="actions" id="wertermittlung">
  <div class="action">
    <h2>Was ist Ihre Immobilie wert?</h2>
    <p>Die Zahlen auf dieser Seite sind Durchschnitte aus Kaufverträgen. Lage im Haus, Zustand und Grundriss verschieben den Preis Ihrer Immobilie nach oben oder unten.</p>
    <a class="btn" href="{VALUATION_URL}">Wert online ermitteln</a>
    <p class="small">Kostenlos, mit Ergebnis sofort. Die Wertermittlung läuft auf starke.immobilien.</p>
  </div>
  <div class="action alt">
    <h2>Preis-Update Kiel</h2>
    <p>Der Gutachterausschuss veröffentlicht zweimal im Jahr neue Zahlen. Sie bekommen sie als kurze E-Mail, sobald sie da sind.</p>
    <form class="signup" onsubmit="event.preventDefault();document.getElementById('signup-note').hidden=false;">
      <label for="signup-mail">E-Mail-Adresse</label>
      <div class="row"><input id="signup-mail" type="email" placeholder="name@beispiel.de" autocomplete="email"><button type="submit">Anmelden</button></div>
    </form>
    <p class="small" id="signup-note" hidden>In der Vorschau ist die Anmeldung noch nicht aktiv. Es wurde nichts gespeichert.</p>
  </div>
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
    body = f"""<section class="hero">
  <h1>Was kosten Wohnungen und Häuser in Kiel?</h1>
  <p class="lead">Preise aus echten Kaufverträgen, ausgewertet vom Gutachterausschuss der Landeshauptstadt Kiel. Für 26 Stadtteile, mit Stand und Quelle.</p>
  <div class="figures">
    <div><b>2.900 €/m²</b><span>Eigentumswohnung, Weiterverkauf, 60-100 m²</span><small>1. Halbjahr 2026, 4 % über dem Jahresmittel 2025</small></div>
    <div><b>3.300 €/m²</b><span>Ein- und Zweifamilienhaus, Reihenhaus</span><small>1. Halbjahr 2026, 1 % über dem Jahresmittel 2025</small></div>
    <div><b>2.019</b><span>Kaufverträge in Kiel im Jahr 2025</span><small>rund 10 % mehr als 2024</small></div>
  </div>
</section>

<section id="stadtteile">
  <h2>Wohnungspreise nach Stadtteil</h2>
  <p>Durchschnittlicher Kaufpreis je Quadratmeter Wohnfläche für weiterverkaufte Eigentumswohnungen im Jahr 2025. Ein Klick auf die Spaltenüberschrift sortiert die Tabelle.</p>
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

{valuation_block()}

<section class="about">
  <h2>Wer hinter dieser Seite steht</h2>
  <p>Christiane Starke vermittelt mit Starke.Immobilien Häuser und Wohnungen in Kiel und Umgebung. Beratung und Service sind für Eigentümer bis zum Verkauf kostenlos.</p>
  <p><a href="https://www.starke.immobilien">Zu Starke.Immobilien</a></p>
</section>
{SORT_JS}"""
    return layout("Immobilienpreise Kiel 2026: Preise je Stadtteil",
                  "Kaufpreise für Wohnungen und Häuser in Kiel nach Stadtteil, aus dem Immobilienmarktbericht 2026 des Gutachterausschusses.", body)


def district_page(d):
    name, sales, built, area, price = d
    rank = RANKED.index(d) + 1
    total = round(price * area, -3)
    few = (f'<p class="warn">Dieser Wert beruht auf nur {sales} Verkäufen. Eine einzelne Wohnung kann ihn stark verschieben.</p>'
           if sales < FEW_SALES else "")
    neighbours = []
    for other in RANKED[max(0, rank - 3):rank + 2]:
        cls = ' class="self"' if other is d else ""
        neighbours.append(
            f'<li{cls}><a href="{district_url(other[0])}">{html.escape(other[0])}</a>'
            f'<span class="bar" style="--w:{other[4] / MAX_PRICE * 100:.0f}%"></span><b>{eur(other[4])} €</b></li>')
    body = f"""<section class="hero">
  <p class="crumb"><a href="{BASE}/#stadtteile">Alle Stadtteile</a></p>
  <h1>Wohnungspreise in {html.escape(name)}</h1>
  <div class="figures">
    <div><b>{eur(price)} €/m²</b><span>Eigentumswohnung, Weiterverkauf</span><small>Durchschnitt 2025</small></div>
    <div><b>Platz {rank} von {len(RANKED)}</b><span>unter den Kieler Stadtteilen mit Preisangabe</span><small>Platz 1 ist der teuerste</small></div>
    <div><b>{sales}</b><span>ausgewertete Verkäufe 2025</span><small>Ø {area} m² Wohnfläche, Ø Baujahr {built}</small></div>
  </div>
  {few}
</section>

<section>
  <h2>Was das in Euro heißt</h2>
  <p>Die verkauften Wohnungen in {html.escape(name)} hatten im Schnitt {area} m². Bei {eur(price)} € je m² sind das rund {eur(int(total))} € je Wohnung. Das ist ein Rechenbeispiel aus den beiden Durchschnittswerten, kein Preis für eine bestimmte Wohnung.</p>
</section>

<section>
  <h2>Im Vergleich</h2>
  <ul class="compare">
{chr(10).join(neighbours)}
  </ul>
  <p class="small">{SOURCE_SHORT}, Abschnitt 7.1.4. Stadtweit lag der Durchschnitt für Wohnungen mit 60-100 m² im 1. Halbjahr 2026 bei rund 2.900 € je m².</p>
</section>

{valuation_block()}"""
    return layout(f"Wohnungspreise {name} (Kiel): {eur(price)} € je m²",
                  f"Durchschnittlicher Kaufpreis für Eigentumswohnungen in Kiel-{name} im Jahr 2025, aus dem Immobilienmarktbericht des Gutachterausschusses.", body)


def main():
    if (OUT / "stadtteil").exists():
        shutil.rmtree(OUT / "stadtteil")
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(pathlib.Path(__file__).with_name("kiel.css"), OUT / "kiel.css")
    (OUT / "index.html").write_text(index_page(), encoding="utf-8")
    for d in DISTRICTS:
        target = OUT / "stadtteil" / slug(d[0])
        target.mkdir(parents=True)
        (target / "index.html").write_text(district_page(d), encoding="utf-8")
    print(f"wrote {1 + len(DISTRICTS)} pages to {OUT}")


if __name__ == "__main__":
    main()
