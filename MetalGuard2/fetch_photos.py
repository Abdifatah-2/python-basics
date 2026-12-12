"""Download the pinned noncommercial research subset, verifying every file."""
import csv
import hashlib
from pathlib import Path
import urllib.request
import time

BASE = ('https://raw.githubusercontent.com/sparsh0106/industrial-edge-defect-detection/'
        '95726262c499314051788111626890bde9081735/dataset/images/')


def main():
    dest = Path('photos')
    dest.mkdir(exist_ok=True)
    with Path(__file__).with_name('comparison.csv').open() as f:
        rows = list(csv.DictReader(f))
    for i,row in enumerate(rows,1):
        p = dest/row['name']
        if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']:
            continue
        for attempt in range(3):
            try:
                with urllib.request.urlopen(BASE+row['split']+'/'+p.name,timeout=30) as resp:
                    raw = resp.read(3000000)
                if hashlib.sha256(raw).hexdigest()!=row['sha256']:
                    raise ValueError('Checksum mismatch for '+p.name)
                p.write_bytes(raw)
                print(i,len(rows),p.name)
                break
            except OSError:
                if attempt==2:
                    raise
                time.sleep(2**attempt)


if __name__=='__main__':
    main()
