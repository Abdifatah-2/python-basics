import io
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
from PIL import Image
import station
from detector import describe, Detector


class Link:
    def reset_input_buffer(self):
        self.data = b''

    def write(self,data):
        self.data = data

    def readline(self):
        return b'ACK ' + self.data


class Camera(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path=='/capture' else 404)
        self.end_headers()
        self.wfile.write(self.server.photo)


class StationTests(unittest.TestCase):
    def setUp(self):
        canvas = np.zeros((256,256),dtype='uint8')
        canvas[48:208,48:208] = 140
        buf = io.BytesIO()
        Image.fromarray(canvas).save(buf,'JPEG')
        self.photo = buf.getvalue()

    def test_jpeg(self):
        self.assertEqual(len(describe(self.photo)),34)

    def test_camera(self):
        with HTTPServer(('127.0.0.1',0),Camera) as server:
            server.photo = self.photo
            thread = threading.Thread(target=server.handle_request,daemon=True)
            thread.start()
            self.assertEqual(station.capture('127.0.0.1',server.server_port),self.photo)
            thread.join(2)

    def test_local_only(self):
        with self.assertRaises(ValueError):
            station.capture('8.8.8.8')

    def test_ack(self):
        link=Link()
        station.signal(link,'FLAG')
        self.assertTrue(link.data.endswith(b' FLAG\n'))

    def test_stale(self):
        link=Link()
        link.readline=lambda:b'ACK 00000000 REVIEW'
        with patch('station.secrets.token_hex',return_value='12345678'), patch(
                'station.time.monotonic',side_effect=[0,1,3]):
            with self.assertRaises(TimeoutError):
                station.signal(link,'REVIEW')

    def test_no_pass(self):
        with self.assertRaises(ValueError):
            station.signal(Link(),'CLEAR')

    def test_too_few(self):
        with self.assertRaises(ValueError):
            Detector([describe(self.photo)])

    def test_invalid_frame(self):
        self.assertEqual(Detector([describe(self.photo)]*10).check(b'bad'),('REVIEW',None))

    def test_disconnect(self):
        with tempfile.TemporaryDirectory() as d, patch('station.LOCAL',Path(d)), patch(
                'station.capture',side_effect=OSError('offline')):
            link=Link()
            station.cycle(SimpleNamespace(file=None,ip='127.0.0.1'),None,link)
            self.assertTrue(link.data.endswith(b' REVIEW\n'))
            self.assertIn('confirmed',(Path(d)/'inspections.csv').read_text())

    def test_manual_review(self):
        with tempfile.TemporaryDirectory() as d, patch('station.LOCAL',Path(d)):
            p=Path(d)/'input.jpg'
            p.write_bytes(self.photo)
            model=Detector([describe(self.photo)]*10)
            link=Link()
            station.cycle(SimpleNamespace(file=p,collect=False,save=False),model,link)
            self.assertTrue(link.data.endswith(b' REVIEW\n'))
