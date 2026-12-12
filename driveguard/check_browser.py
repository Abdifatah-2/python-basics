"""Optional Chromium end-to-end checks with a caller-provided virtual camera."""
from start import Handler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server,sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--disable-gpu']
    if os.getenv('Y4M'):
        args.append('--use-file-for-fake-video-capture='+str(Path(os.environ['Y4M']).resolve()))
    b=pw.chromium.launch(executable_path=os.getenv('CHROME') or None,args=args)
    p=b.new_page(viewport={'width':1280,'height':970})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.on('console',lambda msg: print(msg.text[:240]) if msg.type=='error' else None)
    p.goto(f'http://127.0.0.1:{server.server_port}/')
    def snap(n,title):
        if not os.getenv('CAPTURE'):return
        p.evaluate("""title=>{
          let c=document.createElement('div');c.id='caption';
          c.style='position:fixed;bottom:0;left:0;right:0;background:#10263d;color:white;padding:25px 5%;font:bold 23px Arial;border-top:4px solid #78e6d3';
          c.textContent=title;document.body.append(c);
        }""",title)
        p.screenshot(path=f'dg{n}.png')
        p.evaluate("document.getElementById('caption').remove()")
    if os.getenv('Y4M'):
        p.click('#camera')
        try:
            p.get_by_text('Monitoring signals',exact=True).wait_for(timeout=65000)
            print('Camera calibrated',p.inner_text('#eye'),p.inner_text('#mouth'),p.inner_text('#offset'))
            p.wait_for_function("() => session.last > 0",timeout=10000)
        except Exception:
            print(p.inner_text('.screen'),errors)
            raise
        p.click('#stop')
        assert p.evaluate("document.querySelector('video').srcObject === null")
    p.click('#demo')
    p.wait_for_timeout(600)
    snap(0,'01   /   This 15-second simulation uses no webcam. The lines show three facial signals.')
    for i,(signal,caption) in enumerate([
        ('Low eye opening','02   /   More than 1.2 seconds of low eye opening triggers an event.'),
        ('Mouth open','03   /   The mouth signal crosses its 1.5-second duration threshold.'),
        ('Head offset','04   /   The nose moves away from the calibrated center between the eyes.'),
        ('Tracking unavailable','05   /   Missing landmarks reset the timers and leave a gap in each chart.'),
        ('Replay complete','06   /   Three events recorded. Export the timing data to CSV for review.')],1):
        p.wait_for_function("s=>document.querySelector('#status').textContent===s",arg=signal,timeout=5000)
        if i==3 and os.getenv('CAPTURE'):p.screenshot(path='driveguard/preview.jpg',quality=84)
        snap(i,caption)
    assert p.locator('tbody tr').count()==3
    with p.expect_download() as dl:p.click('#export')
    print(dl.value.path().read_text())
    assert len(dl.value.path().read_text().splitlines())==4
    p.set_viewport_size({'width':390,'height':844})
    assert p.evaluate('document.body.scrollWidth <= innerWidth')
    assert not errors,errors
    b.close()
    server.shutdown()
