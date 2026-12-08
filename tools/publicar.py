#!/usr/bin/env python3
"""Prepara un número para la web y lo registra en numeros.json.

Uso:
  python3 tools/publicar.py hilo ARCHIVO.html --num 7 --fecha 2026-12-14 --resumen "..."
  python3 tools/publicar.py madeja ARCHIVO.html --mes 202702 --titulo "Madeja Febrero 2027" \
      --periodo "Del 1 al 28 de febrero" --fecha 2027-01-25 --actualizada 2027-01-25 --resumen "..."
  python3 tools/publicar.py madeja ARCHIVO.html --mes 202612 --actualizada 2026-12-14
      (actualización semanal: solo cambian el archivo y la fecha de actualización)

Qué hace con el HTML (si ya está hecho, no lo repite):
  - lo envuelve en un documento completo si le falta el <!doctype html>;
  - añade en <head> el manifiesto, los iconos y los colores para instalarla como app;
  - añade el enlace «← Quiosco» al principio del masthead;
  - añade el registro del modo sin conexión (sw.js);
  - lo guarda en la raíz como hilo-<num>.html o madeja-<AAAA-MM>.html.
"""
import argparse, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ESQUELETO = ('<!doctype html><html><head><meta charset=utf8><meta name=viewport '
             'content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>')

CABECERA = ('<!--app-->'
            '<link rel="manifest" href="manifest.webmanifest">'
            '<meta name="theme-color" content="#F2F3F0" media="(prefers-color-scheme: light)">'
            '<meta name="theme-color" content="#15171B" media="(prefers-color-scheme: dark)">'
            '<link rel="icon" type="image/png" href="icons/favicon-32.png">'
            '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">'
            '<meta name="apple-mobile-web-app-capable" content="yes">'
            '<meta name="mobile-web-app-capable" content="yes">'
            '<meta name="apple-mobile-web-app-title" content="Hilo">')

VOLVER = ('<a class="toquiosco" href="index.html" '
          'style="color:inherit;text-decoration:none">← Quiosco</a>')

SW = ('<script>/*app-sw*/if("serviceWorker" in navigator){addEventListener("load",function(){'
      'navigator.serviceWorker.register("sw.js").catch(function(){});});}</script>')


def preparar(html):
    if not html.lstrip().lower().startswith('<!doctype'):
        html = ESQUELETO + html + '\n</body></html>'
    if '<!--app-->' not in html:
        m = re.search(r'<head[^>]*>', html, re.I)
        if not m:
            sys.exit('El archivo no tiene <head>: revísalo.')
        html = html[:m.end()] + CABECERA + html[m.end():]
    if 'class="toquiosco"' not in html:
        html = html.replace('<div class="masthead">', '<div class="masthead">' + VOLVER, 1)
    if '/*app-sw*/' not in html:
        i = html.lower().rfind('</body>')
        html = (html[:i] + SW + '\n' + html[i:]) if i > -1 else html + SW
    return html


def main():
    p = argparse.ArgumentParser()
    p.add_argument('tipo', choices=['hilo', 'madeja'])
    p.add_argument('archivo')
    p.add_argument('--num', type=int)
    p.add_argument('--mes', type=int, help='AAAAMM, por ejemplo 202702')
    p.add_argument('--titulo')
    p.add_argument('--fecha')
    p.add_argument('--periodo')
    p.add_argument('--actualizada')
    p.add_argument('--resumen')
    a = p.parse_args()

    if a.tipo == 'hilo':
        if not a.num:
            sys.exit('Falta --num')
        doc_id = 'hilo-%d' % a.num
    else:
        if not a.mes:
            sys.exit('Falta --mes')
        doc_id = 'madeja-%d-%02d' % (a.mes // 100, a.mes % 100)
    path = doc_id + '.html'

    with open(a.archivo, encoding='utf-8') as f:
        html = preparar(f.read())
    with open(os.path.join(RAIZ, path), 'w', encoding='utf-8') as f:
        f.write(html)

    jpath = os.path.join(RAIZ, 'numeros.json')
    datos = {'numeros': []}
    if os.path.exists(jpath):
        with open(jpath, encoding='utf-8') as f:
            datos = json.load(f)
    lista = datos.setdefault('numeros', [])
    ficha = next((x for x in lista if x.get('id') == doc_id), None)
    if ficha is None:
        ficha = {'id': doc_id, 'tipo': a.tipo}
        lista.append(ficha)
    ficha['path'] = path
    if a.tipo == 'hilo':
        ficha['num'] = a.num
        ficha.setdefault('titulo', 'Hilo Nº %d' % a.num)
    else:
        ficha['mes'] = a.mes
    for k in ('titulo', 'fecha', 'periodo', 'actualizada', 'resumen'):
        v = getattr(a, k)
        if v:
            ficha[k] = v
    lista.sort(key=lambda x: (x.get('tipo', ''), x.get('fecha', ''), x.get('num', 0)))
    with open(jpath, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('Listo:', path, '· numeros.json actualizado')


if __name__ == '__main__':
    main()
