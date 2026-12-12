"""PC bridge between CameraWebServer and the WROOM review indicator."""
import argparse
import csv
from datetime import datetime, timezone
from http.client import HTTPConnection
from ipaddress import IPv4Address
from pathlib import Path
import secrets
import time
from detector import describe, Detector

LOCAL = Path('local')


def capture(host, port=80):
    ip = IPv4Address(host)
    if not any(str(ip).startswith(prefix) for prefix in ('10.', '192.168.', '127.')) and not (
            ip.packed[0] == 172 and 16 <= ip.packed[1] <= 31):
        raise ValueError('Enter the local camera IPv4 address only')
    conn = HTTPConnection(str(ip), port, timeout=5)
    try:
        conn.request('GET', '/capture')
        response = conn.getresponse()
        data = response.read(4000001)
        if response.status != 200 or len(data) > 4000000 or not data.startswith(b'\xff\xd8'):
            raise ValueError('Camera did not return a valid JPEG response')
        return data
    finally:
        conn.close()


def signal(link, action):
    if action not in ('REVIEW','FLAG'):
        raise ValueError('Unsupported indicator command')
    msg = secrets.token_hex(4) + ' ' + action
    link.reset_input_buffer()
    link.write((msg+'\n').encode())
    deadline = time.monotonic()+2
    while time.monotonic() < deadline:
        if link.readline().strip() == ('ACK '+msg).encode():
            return
    raise TimeoutError('No matching WROOM acknowledgement. Check port and firmware.')


def log_event(folder, tag, action, score, ack):
    path = folder/'inspections.csv'
    with path.open('a', newline='') as f:
        writer = csv.writer(f)
        if f.tell() == 0:
            writer.writerow(['utc','event','action','score','indicator'])
        writer.writerow([datetime.now(timezone.utc).isoformat(),tag,action,score,ack])


def cycle(args, model, link):
    tag = secrets.token_hex(5)
    action, score, note = 'REVIEW', None, 'Manual check required'
    ack = 'offline'
    try:
        raw = args.file.read_bytes() if args.file else capture(args.ip)
        if args.collect:
            describe(raw)
            folder = LOCAL/'good'
            folder.mkdir(exist_ok=True)
            (folder/(tag+'.jpg')).write_bytes(raw)
            note = 'Saved known-good calibration frame ' + tag
        else:
            status, score = model.check(raw)
            if status == 'FLAG':
                action = 'FLAG'
            if score is None:
                note = 'Image quality check failed. Retake.'
            elif args.save:
                (LOCAL/(tag+('.jpg' if raw.startswith(b'\xff\xd8') else '.png'))).write_bytes(raw)
    except (OSError,ValueError) as exc:
        note = 'Capture error. ' + str(exc)
    finally:
        try:
            if link:
                ack = 'unconfirmed'
                signal(link, action)
                ack = 'confirmed'
        finally:
            log_event(LOCAL,tag,action,score,ack)
            print(tag,action,score,ack,note)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ip')
    parser.add_argument('--file',type=Path)
    parser.add_argument('--port')
    parser.add_argument('--collect',action='store_true')
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--lights',action='store_true')
    parser.add_argument('--once',action='store_true')
    args = parser.parse_args()
    if args.lights and not args.port:
        parser.error('--lights needs --port')
    if not args.lights and (bool(args.ip) == bool(args.file) or (args.file and args.collect)):
        parser.error('Choose --ip for camera or --file for one photo. Collection needs --ip.')
    LOCAL.mkdir(exist_ok=True)
    model = None
    if not args.lights and not args.collect:
        unique = {p.read_bytes() for p in (LOCAL/'good').glob('*.jpg')}
        model = Detector([describe(raw) for raw in unique])
        print('Local calibration frames',len(unique),'limit',model.limit)
    link = None
    if args.port:
        import serial
        link = serial.Serial(args.port,115200,timeout=.25,write_timeout=2)
        time.sleep(2.5)
    try:
        if args.lights:
            for cmd in ('REVIEW','FLAG','REVIEW'):
                signal(link,cmd)
                print('Confirmed',cmd)
                time.sleep(1.5)
            return
        while True:
            if not args.once and not args.file and input('Enter to capture or q to stop > ').lower()=='q':
                break
            cycle(args,model,link)
            if args.once or args.file:
                break
    finally:
        if link:
            link.close()


if __name__ == '__main__':
    main()
