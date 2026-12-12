"""Replay a real benchmark photo through a local HTTP camera stand-in."""
from http.server import HTTPServer
from pathlib import Path
from threading import Thread
from types import SimpleNamespace
import csv
import io
import sys
from unittest.mock import patch
from PIL import Image
from benchmark import ROOT, read_image
from detector import describe, Detector
from test_station import Camera, Link
import station


def main(folder, port=None):
    with (ROOT/'manifest.csv').open() as f:
        rows=list(csv.DictReader(f))
    model=Detector([describe(read_image(folder,r)) for r in rows if r['split']=='train'])
    link=Link()
    if port:
        import serial
        import time
        link=serial.Serial(port,115200,timeout=.25,write_timeout=2)
        time.sleep(2.5)
    print('Camera simulated. Indicator',port or 'simulated')
    station.LOCAL=station.LOCAL/'replay'
    station.LOCAL.mkdir(exist_ok=True,parents=True)
    try:
        for name in ['good_test_000.png','color_009.png','scratch_003.png']:
            raw=read_image(folder,next(r for r in rows if r['name']==name))
            jpeg=io.BytesIO()
            Image.open(io.BytesIO(raw)).convert('RGB').save(jpeg,'JPEG',quality=95)
            with HTTPServer(('127.0.0.1',0),Camera) as server:
                server.photo=jpeg.getvalue()
                thread=Thread(target=server.handle_request,daemon=True)
                thread.start()
                original=station.capture
                print(name)
                with patch('station.capture',lambda ip: original(ip,server.server_port)):
                    station.cycle(SimpleNamespace(file=None,ip='127.0.0.1',
                                                  collect=False,save=False),model,link)
                thread.join(2)
                if port:
                    time.sleep(3)
    finally:
        if port:
            link.close()


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else None)
