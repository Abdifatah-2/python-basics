"""Run from automotive with Playwright installed. CAPTURE=1 saves demo frames."""
import os
import zipfile
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from app import Handler, ThreadingHTTPServer

names = ['FactoryVision','AutoPredict','BatteryIQ','FleetMind','ParkVision','RoadSense','AutoDoc']
notes = [
    'Zone 2 is empty. The part in zone 6 moved 17 pixels to the right.',
    'Compare vibration forecasts with the previous reading at four time points.',
    'Integrate a discharge trace and check for gaps in the sampling interval.',
    'Truck T02 used 5.33 gallons above the six MPG target.',
    'Compare eight bays with an empty lot. Three appear free.',
    'The long mark and the broad patch have different shapes. Both need review.',
    'Search a bilingual manual and verify the result against the source line.'
]
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server,sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=os.getenv('CHROME') or None)
    page=browser.new_page(viewport={'width':1440,'height':1000})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_default_timeout(5000)
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    page.wait_for_selector("#metrics")
    for n,name in enumerate(names+['DriveGuard','TruckPilot','MetalGuard']):
        page.locator("nav button",has_text=name).click()
        page.wait_for_selector("#metrics")
        assert page.inner_text('h1')==name
        if n<7 and os.getenv('CAPTURE'):
            if n==0:
                page.screenshot(path="dashboard.jpg",quality=84)
            page.evaluate("""msg=>{
              const tag=document.createElement('div');tag.id='caption';tag.textContent=msg;
              document.body.append(tag);
            }""",f'{n+1:02}   /   '+notes[n])
            page.screenshot(path=f'runs/demo{n}.png')
            page.evaluate("document.getElementById('caption').remove()")
        with page.expect_download() as dl:
            page.click("#export")
        assert dl.value.path().stat().st_size>15
    page.locator('nav button',has_text='AutoDoc').click()
    page.fill('#option','屏幕亮度')
    page.click('#run')
    page.wait_for_selector('#metrics')
    assert 'brightness' in page.inner_text('#output')
    with page.expect_download() as dl:
        page.click('header a')
    with zipfile.ZipFile(dl.value.path()) as z:
        assert len(z.namelist())==16 and z.testzip() is None
        assert z.read('Results.html').count(b'<section>')==10
    page.set_viewport_size(dict(width=390,height=844))
    assert page.evaluate('document.body.scrollWidth <= innerWidth')
    assert not errors,errors
    browser.close()
    server.shutdown()
    print("All 10 demos and CSVs, batch archive, Chinese lookup and narrow viewport passed")
