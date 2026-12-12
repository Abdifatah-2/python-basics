from pathlib import Path
root = Path(__file__).parent
html = (root/'template.html').read_text(encoding='utf-8')
for name in ['ledger','app']:
    html = html.replace('/*'+name.upper()+'*/',(root/(name+'.js')).read_text(encoding='utf-8'))
(root/'TruckPilot.html').write_text(html,encoding='utf-8')
