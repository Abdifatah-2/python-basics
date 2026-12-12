"""Optional end-to-end checks and demo capture. Requires Playwright Chromium."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parent.resolve()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("CHROME") or None)
    p=browser.new_page(viewport={"width":1280,"height":920})
    p.set_default_timeout(3500)
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto((root/"TruckPilot.html").as_uri())
    assert p.locator("#records tbody tr").count()==6
    def shot(i,msg):
        if not os.getenv("CAPTURE"): return
        p.evaluate("""msg=>{
        let caption=document.createElement('div');caption.id='caption';
        caption.style='position:fixed;bottom:0;left:0;right:0;padding:24px 5%;font:bold 23px Arial;background:#142c39;color:white;border-top:4px solid #ffbb44;z-index:100';
        caption.textContent=msg;document.body.append(caption);
        }""",msg)
        p.screenshot(path=f"trip{i}.png")
        p.evaluate("document.getElementById('caption').remove()")
    if os.getenv("CAPTURE"):p.screenshot(path="truckpilot/preview.jpg",quality=82)
    shot(0,"01   /   Review quarterly cash, fuel purchases and empty miles using fictional loads.")
    p.select_option("#period","2026 Q3")
    assert p.locator("#records tbody tr").count()==1
    shot(1,"02   /   Switch quarters to isolate the September trip and its Minnesota fuel stop.")
    p.select_option("#period","2026 Q4")
    with p.expect_download() as download:p.click("#export")
    assert len(download.value.path().read_text().splitlines())==7
    p.click("#quoteTab")
    assert "24.90 below" in p.inner_text("#estimate")
    shot(2,"03   /   The $1,450 offer falls short when pickup adds 75 unpaid miles.")
    p.fill('#quote [name=empty]',"0")
    assert "above target" in p.inner_text("#estimate")
    shot(3,"04   /   Without the pickup drive, the same offer clears the target.")
    p.click("#mode")
    p.click("#add")
    p.fill('#entry [name=trip]',"TN-78")
    p.fill('#entry [name=date]',"2026-11-02")
    for key,value in dict(loaded=240,empty=35,gallons=55,fuel=194,revenue=880,other=110).items():
        p.fill('#entry [name='+key+']',str(value))
    p.click("#entry .primary")
    p.reload()
    assert "$576.00" in p.inner_text("#metrics")
    shot(4,"05   /   Save a trip in the personal ledger. Back up the records before moving devices.")
    p.click("#records button:first-child")
    p.fill('#entry [name=other]',"120")
    p.click("#entry .primary")
    assert "$566.00" in p.inner_text("#metrics")
    with p.expect_download() as backup:p.click("#backup")
    p.on("dialog",lambda d:d.accept())
    p.click("#records .danger")
    assert p.locator("#records tbody tr").count()==0
    p.set_input_files("#file",backup.value.path())
    p.get_by_text("TN-78").wait_for()
    p.set_viewport_size({"width":390,"height":844})
    assert p.evaluate("document.body.scrollWidth <= innerWidth")
    assert not errors,errors
    browser.close()
    print("Browser checks passed")
