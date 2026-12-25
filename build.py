#!/usr/bin/env python3
"""Фід сайту -> файл цін і залишків у форматі Епіцентру (epicentr.xml)."""
import datetime, os, sys, urllib.request
import xml.etree.ElementTree as E
from zoneinfo import ZoneInfo

SRC = 'https://vodadim.com.ua/marketplace-integration/rozetka-feed/dba6cdd2b8087f4ee2f293b32e6af81b'
OUT = 'epicentr.xml'
data = open(sys.argv[1], 'rb').read() if len(sys.argv) > 1 else urllib.request.urlopen(SRC, timeout=120).read()
skip = set(open('vykliuchyty.txt').read().split())
src = [o for o in E.fromstring(data).iter('offer') if o.get('id') not in skip]
prev = len(E.parse(OUT).findall('.//offer')) if os.path.exists(OUT) else 0
if len(src) < 500 or (prev and len(src) < prev * 0.8):
    sys.exit(f'Підозріло мало товарів: {len(src)} (було {prev}). Файл не змінено.')
root = E.Element('yml_catalog', date=datetime.datetime.now(ZoneInfo('Europe/Kyiv')).strftime('%Y-%m-%d %H:%M'))
offers = E.SubElement(root, 'offers')
for o in src:
    price = float(o.findtext('price') or 0)
    if price <= 0: continue
    ok = o.get('available') == 'true' and float(o.findtext('stock_quantity') or 0) > 0
    e = E.SubElement(offers, 'offer', id=o.get('id'), available='true' if ok else 'false')
    E.SubElement(e, 'price').text = f'{price:g}' if price < 1e6 else str(price)
    E.SubElement(e, 'availability').text = 'in_stock' if ok else 'out_of_stock'
E.indent(root); E.ElementTree(root).write(OUT, encoding='UTF-8', xml_declaration=True)
print(len(offers), 'товарів, у наявності', sum(x.get('available') == 'true' for x in offers))
