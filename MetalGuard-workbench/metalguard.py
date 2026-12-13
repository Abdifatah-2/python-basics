"""Windows inspection demo. Keep the fixture and lighting fixed."""
from pathlib import Path
from datetime import datetime
import csv, io, time, urllib.request
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parent
REF = ROOT / 'reference.jpg'
OUT = ROOT / 'photos'
LOG = ROOT / 'inspection.csv'
LIMIT = 12.0  # Illustrative mean grayscale difference (0-255). Validate locally.
URL = 'http://192.168.4.1/capture'

def fetch():
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(URL, timeout=8) as response:
        data = response.read()
    with Image.open(io.BytesIO(data)) as im:
        if im.format != 'JPEG':
            raise ValueError('Expected a JPEG from the camera')
        im.load()
    return data

def crop(im):
    w, h = im.size
    return im.convert('L').crop((w//4,h//4,3*w//4,3*h//4))

def inspect_part(data):
    with Image.open(REF) as ref, Image.open(io.BytesIO(data)) as now:
        if ref.size != now.size:
            raise ValueError('Resolution changed. Make a new reference.')
        score = ImageStat.Stat(ImageChops.difference(crop(ref),crop(now))).mean[0]
    result = 'REVIEW / 需复检' if score >= LIMIT else 'SIMILAR / 相似'
    OUT.mkdir(exist_ok=True)
    stamp = datetime.now().astimezone()
    path = OUT / (stamp.strftime('%Y%m%d_%H%M%S_%f') + '.jpg')
    path.write_bytes(data)
    fresh = not LOG.exists() or LOG.stat().st_size == 0
    with LOG.open('a', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        if fresh:
            writer.writerow(['time','photo','difference','threshold','result'])
        writer.writerow([stamp.isoformat(),str(path.relative_to(ROOT)),round(score,3),LIMIT,result])
    print(result, round(score, 2), path.name)
    return score

def main():
    import serial
    from serial.tools.list_ports import comports
    mode = input('R = save reference, T = test photo, A = automatic: ').strip().upper()
    if mode == 'R':
        input('Center a good nut. Press Enter to replace reference.jpg or Ctrl+C to cancel.')
        REF.write_bytes(fetch())
        print('Saved', REF)
        return
    if mode not in ('T','A') or not REF.exists():
        print('Choose R first, then T or A.')
        return
    if mode == 'T':
        inspect_part(fetch())
        return
    for p in comports():
        print(p.device, p.description)
    port = input('WROOM port e.g. COM5: ').strip()
    with serial.Serial(port,115200,timeout=1) as link:
        print('Remove the part, then place it again. Ctrl+C stops.')
        while True:
            msg = link.readline().decode(errors='ignore').strip()
            if msg:
                print(msg)
            if msg == 'PART':
                time.sleep(0.45)
                try:
                    inspect_part(fetch())
                except (OSError,ValueError) as e:
                    print('Failed. Check camera Wi-Fi and close CSV. Remove and retry.',e)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Stopped')
    except (OSError,ValueError,ImportError) as e:
        print('Check installation, COM port, files and camera Wi-Fi:',e)
