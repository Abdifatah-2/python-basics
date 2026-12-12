"""Evaluate using the exact frozen subset listed in manifest.csv."""
import csv
import hashlib
from pathlib import Path
import sys
import time
import numpy as np
from detector import describe, Detector

ROOT = Path(__file__).parent


def read_image(folder, row):
    raw = (folder/row['name']).read_bytes()
    if hashlib.sha256(raw).hexdigest() != row['sha256']:
        raise ValueError('Image checksum mismatch ' + row['name'])
    return raw


def run(folder, dest):
    with (ROOT/'manifest.csv').open() as f:
        rows = list(csv.DictReader(f))
    if len(set(r['sha256'] for r in rows)) != len(rows):
        raise ValueError('Repeated images')
    train = [r for r in rows if r['split'] == 'train']
    assert len(train) == 16 and all(r['name'].startswith('good_train_') for r in train)
    model = Detector([describe(read_image(folder, r)) for r in train])
    results = []
    for row in rows:
        if row['split'] != 'test':
            continue
        raw = read_image(folder, row)
        start = time.perf_counter()
        status, score = model.check(raw)
        ms = (time.perf_counter()-start)*1000
        results.append([row['name'],row['name'].split('_')[0],status,score,model.limit,round(ms,3)])
    dest.parent.mkdir(exist_ok=True, parents=True)
    with dest.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['file','truth','status','score','limit','ms'])
        writer.writerows(results)
    for label in sorted(set(r[1] for r in results)):
        print(label, {s:sum(r[1]==label and r[2]==s for r in results)
                      for s in ['CLEAR','REVIEW','FLAG']})
    print('Threshold',model.limit, 'median/p95 ms',np.percentile([r[-1] for r in results],[50,95]))


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path('local/results.csv'))
