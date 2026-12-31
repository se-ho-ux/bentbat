#!/usr/bin/env python3
"""Génère css/icons.css : icônes du site en CSS pur (masques SVG), sans Font Awesome.

Les pages gardent leurs classes `fas fa-xxx` / `fab fa-xxx`. Ce script associe chaque nom
à une icône Phosphor (licence MIT, https://github.com/phosphor-icons/core) et l'intègre
en data-URI dans css/icons.css. Le site n'a aucune dépendance externe à l'exécution.

Usage : python3 scripts/build_icons.py          (télécharge les SVG, régénère le CSS)
        python3 scripts/build_icons.py --check  (échoue si une classe fa-* utilisée n'est pas associée)
Après régénération : monter VERSIONS['icons'] dans scripts/build.py puis lancer build.py.
"""
import re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://raw.githubusercontent.com/phosphor-icons/core/main/assets'

# classe Font Awesome -> (icône Phosphor, graisse). Graisse « regular » par défaut, « fill » pour les étoiles.
ICONS = {
    'phone': 'phone', 'phone-alt': 'phone', 'arrow-right': 'arrow-right', 'plus': 'plus',
    'whatsapp': 'whatsapp-logo', 'star': ('star', 'fill'), 'map-marker-alt': 'map-pin',
    'clock': 'clock', 'envelope': 'envelope-simple', 'times': 'x', 'instagram': 'instagram-logo',
    'facebook-f': 'facebook-logo', 'file-invoice': 'file-text', 'layer-group': 'stack',
    'route': 'path', 'key': 'key', 'shield-alt': 'shield-check', 'hard-hat': 'hard-hat',
    'tools': 'wrench', 'paint-roller': 'paint-roller', 'th-large': 'squares-four',
    'gem': 'diamond', 'faucet': 'drop-half', 'droplet': 'drop', 'bolt': 'lightning',
    'ruler-combined': 'ruler', 'couch': 'couch', 'broom': 'broom', 'utensils': 'fork-knife',
    'calendar-check': 'calendar-check', 'border-all': 'grid-four', 'palette': 'palette',
    'hammer': 'hammer', 'bath': 'bathtub', 'sink': 'drop', 'shower': 'shower',
    'lightbulb': 'lightbulb', 'home': 'house', 'file-contract': 'file-text', 'file-alt': 'file-text',
    'building': 'buildings', 'users-cog': 'users-three', 'users': 'users', 'user-tie': 'user-circle',
    'tree': 'tree', 'temperature-low': 'thermometer-cold', 'stairs': 'stairs',
    'spray-can': 'spray-bottle', 'plug': 'plug', 'handshake': 'handshake', 'google': 'google-logo',
    'check-circle': 'check-circle', 'window-maximize': 'app-window', 'user-check': 'user-check',
    'tshirt': 't-shirt', 'truck': 'truck', 'trash': 'trash', 'tasks': 'list-checks',
    'sliders-h': 'sliders-horizontal', 'shoe-prints': 'footprints', 'ruler': 'ruler',
    'redo': 'arrow-clockwise', 'pencil-ruler': 'pencil-simple', 'paper-plane': 'paper-plane-tilt',
    'medal': 'medal', 'lock': 'lock', 'leaf': 'leaf', 'info-circle': 'info',
    'house-signal': 'house', 'grip-horizontal': 'dots-six', 'fire': 'fire', 'eye': 'eye',
    'expand': 'arrows-out', 'euro-sign': 'currency-eur', 'dungeon': 'door', 'compress': 'arrows-in',
    'city': 'buildings', 'chair': 'chair', 'building-columns': 'bank', 'book': 'book',
    'arrows-left-right': 'arrows-left-right', 'spinner': 'spinner',
}

SOURCES = [*ROOT.glob('*.html'), *ROOT.glob('src/**/*.html'), *ROOT.glob('content/**/*.json'),
           *ROOT.glob('src/**/*.json'), *ROOT.glob('js/*.js')]


def used():
    names = set()
    for f in SOURCES:
        t = f.read_text(encoding='utf-8', errors='ignore')
        for m in re.finditer(r'\bfa[sbrl]\s+((?:fa-[a-z0-9-]+\s*)+)', t):
            names.update(n[3:] for n in m.group(1).split() if n not in ('fa-spin',))
    return names


def fetch(name, weight):
    path = f'{weight}/{name}.svg' if weight == 'regular' else f'{weight}/{name}-{weight}.svg'
    with urllib.request.urlopen(f'{BASE}/{path}', timeout=30) as r:
        return r.read().decode('utf-8')


def data_uri(svg):
    svg = re.sub(r'\s+', ' ', svg.strip()).replace(' fill="currentColor"', '')
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg, safe="/:=,;' ") .replace("'", '%27') + '")'


def main():
    missing = sorted(n for n in used() if n not in ICONS)
    if missing:
        print('Classes sans icône associée :', ', '.join(missing)); sys.exit(1)
    if '--check' in sys.argv:
        print('OK :', len(used()), 'icônes utilisées, toutes associées.'); return
    out = ['/* Généré par scripts/build_icons.py : ne pas modifier à la main.',
           '   Icônes : Phosphor Icons (MIT), https://github.com/phosphor-icons/core */',
           '.fas, .fab, .far {',
           '  display: inline-block; width: 1em; height: 1em; flex-shrink: 0;',
           '  vertical-align: -0.125em; background-color: currentColor;',
           '  -webkit-mask: var(--ic) no-repeat center / contain; mask: var(--ic) no-repeat center / contain;',
           '}',
           '.fa-spin { animation: ic-spin 0.9s linear infinite; }',
           '@keyframes ic-spin { to { transform: rotate(360deg); } }',
           '@media (prefers-reduced-motion: reduce) { .fa-spin { animation-duration: 2.4s; } }']
    for key in sorted(ICONS):
        spec = ICONS[key]
        name, weight = (spec, 'regular') if isinstance(spec, str) else spec
        out.append(f'.fa-{key} {{ --ic: {data_uri(fetch(name, weight))}; }}')
    (ROOT / 'css' / 'icons.css').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('css/icons.css :', len(ICONS), 'icônes,', round(sum(len(l) for l in out) / 1024, 1), 'Ko')


if __name__ == '__main__':
    main()
