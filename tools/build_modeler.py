#!/usr/bin/env python3
"""Erzeugt prozess-modeler.html (eine Datei, offline lauffähig) aus der Vorlage.

Voraussetzung (einmalig, in einem beliebigen Ordner):
    npm i bpmn-js@17

Aufruf:
    python3 tools/build_modeler.py <pfad/zu/node_modules/bpmn-js>
"""
import base64, json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
pkg = pathlib.Path(sys.argv[1]).resolve()
dist = pkg / 'dist'
assets = dist / 'assets'

version = json.loads((pkg / 'package.json').read_text())['version']
js = (dist / 'bpmn-modeler.production.min.js').read_text(encoding='utf-8')
if '</script' in js.lower():
    sys.exit('Abbruch: Bibliothek enthält </script')

font = base64.b64encode((assets / 'bpmn-font/font/bpmn.woff2').read_bytes()).decode()
font_css = (assets / 'bpmn-font/css/bpmn.css').read_text(encoding='utf-8')
# alle externen Font-Verweise durch die eingebettete WOFF2-Schrift ersetzen
font_css = re.sub(r'@font-face\s*\{[^}]*\}',
                  "@font-face{font-family:'bpmn';src:url(data:font/woff2;base64," + font + ") format('woff2');font-weight:normal;font-style:normal}",
                  font_css)
font_css = re.sub(r'@media screen and \(-webkit-min-device-pixel-ratio:0\)\s*\{\s*@font-face\s*\{[^}]*\}\s*\}', '', font_css)
css = '\n'.join([(assets / 'diagram-js.css').read_text(encoding='utf-8'),
                 (assets / 'bpmn-js.css').read_text(encoding='utf-8'),
                 font_css])
if re.search(r"url\((?!['\"]?data:)", css):
    sys.exit('Abbruch: CSS enthält noch externe url()-Verweise')

lic = (pkg / 'LICENSE').read_text(encoding='utf-8').replace('--', '- -')
src = (root / 'tools/prozess-modeler.src.html').read_text(encoding='utf-8')
out = (src.replace('/*__BPMN_CSS__*/', css)
          .replace('/*__BPMN_JS__*/', js)
          .replace('__BPMN_VERSION__', version)
          .replace('__BPMN_LICENSE__', lic))
(root / 'prozess-modeler.html').write_text(out, encoding='utf-8')
print(f'prozess-modeler.html geschrieben ({len(out)//1024} KB, bpmn-js {version})')
