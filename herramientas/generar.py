#!/usr/bin/env python3
"""Actualiza el sitio a partir de catalogo.csv.

Uso:  python3 herramientas/generar.py

Genera las filas de nuevo/catalogo.html, la lista de marcas de nuevo/index.html,
las páginas de nuevo/tapones-de-block/ y nuevo/sitemap.xml.
El encabezado y el pie de las páginas de marca se copian de catalogo.html.
"""
import csv
import json
import re
import unicodedata
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / 'nuevo'
BRAND_DIR = 'tapones-de-block'
BASE_URL = 'https://taponesfos.com.ar/'
MIN_ITEMS = 4  # con menos artículos, la marca enlaza al catálogo filtrado

TYPES = {
    'juego': 'Juego de motor',
    'tacita': 'Tacita de block',
    'expansion': 'Tapón de expansión',
    'roscado': 'Tapón roscado',
    'macizo': 'Tapón macizo',
}


def plain(text):
    return unicodedata.normalize('NFD', text.lower()).encode('ascii', 'ignore').decode()


def slug(brand):
    return re.sub(r'[^a-z0-9]+', '-', plain(brand)).strip('-')


def read_catalog():
    with open(HERE / 'catalogo.csv', newline='', encoding='utf-8-sig') as file:
        items = list(csv.DictReader(file))
    for item in items:
        if item['tipo'] not in TYPES:
            raise SystemExit(f"Código {item['codigo']}: tipo desconocido «{item['tipo']}»")
        item['marcas'] = [b.strip() for b in item['marcas'].split('|') if b.strip()]
    repeated = [c for c, n in Counter(i['codigo'] for i in items).items() if n > 1]
    if repeated:
        raise SystemExit(f'Códigos repetidos: {", ".join(repeated)}')
    return items


def row(item, prefix=''):
    kind = TYPES[item['tipo']]
    ref = f"{item['codigo']} - {kind} {item['aplicacion']}"
    if item['medida']:
        ref += f" ({item['medida']})"
    return (
        f'            <tr data-tipo="{item["tipo"]}" data-marcas="{escape("|".join(item["marcas"]))}">'
        f'<td>{escape(item["codigo"])}</td><th scope="row">{escape(item["aplicacion"])}</th><td>{kind}</td>'
        f'<td>{escape(item["medida"] or "Juego completo")}</td><td>{escape(item["material"])}</td>'
        f'<td><a href="{prefix}contacto.html?producto={quote(ref)}" '
        f'aria-label="Cotizar código {escape(item["codigo"])}">Cotizar</a></td></tr>'
    )


def table(items):
    heads = ''.join(f'<th scope="col">{h}</th>' for h in ('Código', 'Aplicación', 'Tipo', 'Medida', 'Material', 'Pedido'))
    body = '\n'.join(row(i, '../') for i in items)
    return f'''        <table class="catalog-table">
          <thead><tr>{heads}</tr></thead>
          <tbody>
{body}
          </tbody>
        </table>'''


def replace_block(text, name, content):
    pattern = re.compile(rf'(<!-- INICIO {name}\b.*?-->).*?(<!-- FIN {name} -->)', re.S)
    text, count = pattern.subn(lambda m: m[1] + content + m[2], text)
    if count != 1:
        raise SystemExit(f'No se encontró el bloque «{name}»')
    return text


def plural(number, one, many):
    return f'{number} {one if number == 1 else many}'


def brand_link(brand, counts, prefix=''):
    if counts[brand] >= MIN_ITEMS:
        return f'{prefix}{BRAND_DIR}/{slug(brand)}.html'
    return f'{prefix}catalogo.html?marca={quote(brand)}'


def brand_page(brand, items, counts, shell):
    own = [i for i in items if brand in i['marcas']]
    kits = [i for i in own if i['tipo'] == 'juego']
    loose = [i for i in own if i['tipo'] != 'juego']
    parts = []
    if kits:
        parts.append(plural(len(kits), 'juego por motor', 'juegos por motor'))
    if loose:
        parts.append(plural(len(loose), 'tapón suelto', 'tapones sueltos'))
    summary = ' y '.join(parts)

    sizes = sorted((float(m[1].replace(',', '.')), m[1]) for i in loose if (m := re.match(r'([\d,]+) mm', i['medida'])))
    size_text = f' Diámetros de {sizes[0][1]} a {sizes[-1][1]} mm.' if len(sizes) > 1 else ''
    models = []
    for item in kits:
        name = item['aplicacion'].removeprefix(brand).strip()
        name = re.sub(r'\s+(block|tapa)$', '', name)
        if name and not name.startswith('(') and name not in models:
            models.append(name)
    title = f'Tapones de block {brand}: juegos y medidas | FOS' if kits else f'Tapones de block {brand}: medidas | FOS'
    description = f'Tapones de block de acero inoxidable para motores {brand}: {summary}, con código y medida.{size_text} Pedí cotización a FOS.'
    url = f'{BASE_URL}{BRAND_DIR}/{slug(brand)}.html'

    sections = ''
    if kits:
        intro = f'\n        <p>Para {escape(", ".join(models))}.</p>' if len(models) > 1 else ''
        sections += f'\n        <h2>Juegos para motores {brand}</h2>{intro}\n{table(kits)}\n'
    if loose:
        sections += (f'\n        <h2>Tapones sueltos para {brand}</h2>'
                     f'\n        <p>Medidas para reponer un tapón puntual.{size_text}</p>\n{table(loose)}\n')

    related = Counter(b for i in own for b in i['marcas'] if b != brand)
    near = [b for b, _ in related.most_common() if counts[b] >= MIN_ITEMS]
    near += [b for b, _ in counts.most_common() if b != brand and b not in near and counts[b] >= MIN_ITEMS]
    links = '\n'.join(f'          <li><a href="{slug(b)}.html">{b}</a></li>' for b in near[:8])

    main = f'''  <main id="mainContent">
    <section class="page-head">
      <div class="container">
        <nav class="breadcrumb" aria-label="Ruta"><a href="../index.html">Inicio</a> / <a href="../catalogo.html">Catálogo</a> / <span aria-current="page">{brand}</span></nav>
        <h1>Tapones de block para {brand}</h1>
        <p>{summary[0].upper() + summary[1:]} en catálogo. Elegí el código y pedí cotización.</p>
      </div>
    </section>

    <section class="section brand-tables">
      <div class="container">{sections}
      </div>
    </section>

    <section class="section section-tint">
      <div class="container">
        <h2>Otras marcas</h2>
        <ul class="brand-list">
{links}
        </ul>
      </div>
    </section>

{shell['cta']}
  </main>
'''
    crumbs = {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Inicio', 'item': BASE_URL},
            {'@type': 'ListItem', 'position': 2, 'name': 'Catálogo', 'item': BASE_URL + 'catalogo.html'},
            {'@type': 'ListItem', 'position': 3, 'name': brand, 'item': url},
        ],
    }
    head = shell['head']
    for pattern, value in (
        (r'(<title>).*?(</title>)', title),
        (r'(<meta name="description" content=").*?(")', description),
        (r'(<link rel="canonical" href=").*?(")', url),
        (r'(<meta property="og:title" content=").*?(")', title),
        (r'(<meta property="og:description" content=").*?(")', description),
        (r'(<meta property="og:url" content=").*?(")', url),
    ):
        head = re.sub(pattern, lambda m, v=value: m[1] + escape(v) + m[2], head)
    ld = json.dumps(crumbs, ensure_ascii=False)
    head = head.replace('</head>', f'  <script type="application/ld+json">{ld}</script>\n</head>')
    return head + main + shell['foot']


def read_shell(catalog_html):
    """Encabezado, llamado final y pie de catalogo.html, con rutas para una carpeta más abajo."""
    head, rest = catalog_html.split('  <main id="mainContent">\n')
    main, foot = rest.split('  </main>\n')
    cta = main[main.index('    <section class="cta">'):].rstrip('\n')
    foot = re.sub(r'  <script src="js/catalogo\.js"></script>\n', '', foot)
    head = head.replace(' aria-current="page"', '')

    def deeper(text):
        return re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#)', r'\1="../', text)

    return {'head': deeper(head), 'cta': deeper(cta), 'foot': deeper(foot)}


def main():
    items = read_catalog()
    counts = Counter(b for i in items for b in i['marcas'])
    brands = sorted(counts, key=plain)
    with_page = [b for b in brands if counts[b] >= MIN_ITEMS]

    path = SITE / 'catalogo.html'
    html = path.read_text(encoding='utf-8')
    html = replace_block(html, 'filas', '\n' + '\n'.join(row(i) for i in items) + '\n            ')
    html = replace_block(html, 'opciones', '<option value="">Todas</option>' + ''.join(f'<option>{b}</option>' for b in brands))
    html = re.sub(r'(id="resultCount" role="status">)\d+', rf'\g<1>{len(items)}', html)
    path.write_text(html, encoding='utf-8')
    shell = read_shell(html)

    path = SITE / 'index.html'
    home = path.read_text(encoding='utf-8')
    links = '\n'.join(f'          <li><a href="{escape(brand_link(b, counts))}">{b}</a></li>' for b in brands)
    home = replace_block(home, 'marcas', f'\n        <ul class="brand-list">\n{links}\n        </ul>\n        ')
    path.write_text(home, encoding='utf-8')

    folder = SITE / BRAND_DIR
    folder.mkdir(exist_ok=True)
    expected = {f'{slug(b)}.html' for b in with_page}
    for old in folder.glob('*.html'):
        if old.name not in expected:
            old.unlink()
    for brand in with_page:
        (folder / f'{slug(brand)}.html').write_text(brand_page(brand, items, counts, shell), encoding='utf-8')

    pages = ['', 'productos.html', 'catalogo.html', 'empresa.html', 'preguntas-frecuentes.html', 'contacto.html']
    pages += [f'{BRAND_DIR}/{slug(b)}.html' for b in with_page]
    urls = ''.join(f'  <url><loc>{BASE_URL}{p}</loc></url>\n' for p in pages)
    (SITE / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding='utf-8')
    print(f'{len(items)} artículos, {len(with_page)} páginas de marca, {len(pages)} URL en el sitemap')


if __name__ == '__main__':
    main()
