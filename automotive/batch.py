"""One reproducible execution of every lab demo. No webcam, GPS or hardware."""
import base64
import csv
import html
import io
import zipfile


def run_all(modules):
    for name,module in modules.items():
        args = dict(data=getattr(module,'sample',''),option=module.parameter)
        if hasattr(module,'demo'):
            args['images'] = module.demo()
        yield name,module.run(**args)


def csv_bytes(rows):
    buf = io.StringIO()
    csv.writer(buf).writerows(rows)
    return buf.getvalue().encode('utf-8-sig')


def bundle(modules):
    result = io.BytesIO()
    summary = [['Project','Metric','Value']]
    cards = []
    esc = lambda s: html.escape(str(s))
    with zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED) as z:
        for i,(name,answer) in enumerate(run_all(modules),1):
            table = [answer['columns'],*answer['table']]
            z.writestr(name+'.csv',csv_bytes(table))
            stats = []
            for key,value in answer['metrics'].items():
                summary.append([name,key,value])
                stats.append(f'<div>{esc(key)}<b>{esc(value)}</b></div>')
            picture = ''
            if 'image' in answer:
                z.writestr(name+'.png',base64.b64decode(answer['image'].split(',')[1]))
                picture = f'<img alt="{name} overlay" src="{answer["image"]}">'
            grid = ''.join('<tr>'+''.join(f'<td>{esc(v)}</td>' for v in row)+'</tr>' for row in table)
            cards.append(f'<section><small>PROJECT {i:02}</small><h2>{name}</h2><p>{esc(modules[name].__doc__)}</p>'
                         f'<article>{"".join(stats)}</article>{picture}<details><summary>Inspect rows</summary>'
                         f'<table>{grid}</table></details><p>{esc(answer["note"])}</p></section>')
        z.writestr('Summary.csv',csv_bytes(summary))
        page = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Automotive Lab | Results</title><style>
body{background:#eff3ef;color:#14302c;font:16px/1.5 system-ui;margin:4% auto;width:92%;max-width:1150px}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(445px,100%),1fr));gap:18px;align-items:start}
section{padding:22px;border-radius:16px;background:white;min-width:0}h2{font-size:30px;margin:6px 0}
small{font-weight:bold;letter-spacing:2px;color:#226f60}article{display:flex;gap:15px;flex-wrap:wrap;
background:#113a36;color:white;border-radius:9px;padding:15px;font-size:13px}b{display:block;color:#cefc88;font-size:20px}
img{width:100%;margin-top:12px;border-radius:10px}details{margin-top:15px;overflow:auto}summary{cursor:pointer}
td{font-size:14px;padding:6px;border-bottom:1px solid #ddd}tr:first-child{font-weight:bold}p{color:#425a56}
</style><small>FATEBILE / AUTOMOTIVE LAB</small><h1>Ten projects in one run</h1>
<p>Recorded results with synthetic inputs. Expand each table to see how the numbers were calculated.
The full hardware and webcam applications run separately.</p><main>"""
        z.writestr('Results.html',page+''.join(cards)+'</main>')
    return result.getvalue()


if __name__ == '__main__':
    from app import MODULES
    from pathlib import Path
    from datetime import datetime
    dest=Path('runs')/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    dest.mkdir(parents=True)
    with zipfile.ZipFile(io.BytesIO(bundle(MODULES))) as archive:
        archive.extractall(dest)
    print((dest/'Results.html').resolve())
