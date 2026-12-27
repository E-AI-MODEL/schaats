"""UI checks on Chromium and WebKit; synthetic camera/photo, no physical accuracy claim."""
import json, math, os, struct, zlib
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
BASE = os.environ.get("SCHAATS_TEST_URL", "http://127.0.0.1:8080/")
CHROMIUM = os.environ.get("SCHAATS_CHROMIUM", "/usr/bin/chromium")
ENGINE = os.environ.get("SCHAATS_BROWSER", "chromium")
OUT = Path(os.environ.get("SCHAATS_TEST_OUTPUT", "test-results")); OUT.mkdir(exist_ok=True)

def fixture(ambiguous=False):
    # Grayscale PNG: 400 mm x ~42 mm reference, synthetic contrast edge.
    w,h=1200,500; rows=[]
    for y in range(h):
        row=bytearray([0])
        for x in range(w):
            t=(x-120)/960; line=250+2.2*4*t*(1-t)
            v=round(30+200*min(1,max(0,y-line+.5)))
            if ambiguous: v=30 if y<line-14 or y>line+14 else 230
            if 120<=x<=1080 and 350<=y<=450: v=160
            row.append(v)
        rows.append(row)
    def chunk(tag, data): return struct.pack('!I',len(data))+tag+data+struct.pack('!I',zlib.crc32(tag+data)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!IIBBBBB',w,h,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')

def run():
    with sync_playwright() as p:
        browser = p.webkit.launch() if ENGINE == "webkit" else p.chromium.launch(executable_path=CHROMIUM, args=["--no-sandbox", "--use-fake-device-for-media-stream"])
        estimates=[]
        for width, height in [(390,844),(1440,1000),(667,375)]:
            context=browser.new_context(viewport={"width":width,"height":height},device_scale_factor=1,permissions=["camera"] if ENGINE=="chromium" else [])
            page=context.new_page();errors=[];external=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("request",lambda r: external.append(r.url) if not r.url.startswith(BASE.split('/schaats/')[0].rstrip('/')) and not r.url.startswith(("blob:","data:")) else None)
            page.goto(BASE)
            def panel(name):
                if page.locator('#tray').is_hidden(): page.locator('#menu-open').click()
                page.locator(f'.tray-tabs [data-tray="{name}"]').click()
                expect(page.locator(f'[data-panel="{name}"]')).to_be_visible()
            def close():
                if page.locator('#tray').is_visible():page.locator('#tray-close').click()
            def example():panel('info');page.locator('#demo').click();expect(page.locator('#tray')).to_be_hidden()
            def bounds():
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight')
                for selector in ('#camera','#freeze','#auto-scan','#measure','#menu-open','.rail .file-button'):
                    r=page.locator(selector).bounding_box();assert r['x']>=-1 and r['y']>=-1 and r['x']+r['width']<=width+1 and r['y']+r['height']<=height+1,(selector,r,width,height)
            bounds();assert page.locator('#measure').is_disabled();assert page.locator('#save').is_disabled()
            # Genuine image contrast candidate on a local PNG, without automatic scale or a pre-set radius.
            page.locator('#photo').set_input_files({'name':'ambiguous.png','mimeType':'image/png','buffer':fixture(True)})
            expect(page.locator('#status-text')).to_contain_text('Meerdere randen');assert page.locator('#accept-edge').is_hidden();assert page.locator('#measure').is_disabled()
            page.locator('#photo').set_input_files({'name':'blade.png','mimeType':'image/png','buffer':fixture()})
            expect(page.locator('#status-title')).to_have_text('Randkandidaat gevonden');assert page.locator('#overlay .overlay-candidate').count()==1
            assert page.locator('#measure').is_disabled();assert page.locator('#save').is_disabled()
            page.locator('#accept-edge').click();expect(page.locator('[data-panel="settings"]')).to_be_visible()
            page.locator('#ref-height').fill('41.6667');page.locator('#plane-check').check();page.locator('#calibrate').click();expect(page.locator('#tray')).to_be_hidden()
            def settled_box():
                page.evaluate('() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))')
                return page.locator('#overlay').bounding_box()
            box=settled_box();assert abs(box['width']/box['height']-1200/500)<.03
            for x,y in [(120,350),(1080,350),(1080,450),(120,450)]:
                current=settled_box()
                assert max(abs(current[k]-box[k]) for k in ('x','y','width','height'))<.2,('camera moved during calibration',box,current,width)
                page.mouse.click(current['x']+x/1200*current['width'],current['y']+y/500*current['height'])
                after=settled_box();assert max(abs(after[k]-box[k]) for k in ('x','y','width','height'))<.2,('camera moved after tap',box,after,width)
            # Tap quantization can differ across engines/viewports; the controlled fixture
            # error allowance is an app-regression test, explicitly not camera accuracy.

            expect(page.locator('#status-title')).to_have_text('Randkandidaat gevonden');page.locator('#accept-edge').click();expect(page.locator('#status-title')).to_have_text('Proefmeting berekend');assert page.locator('#save').is_enabled();assert page.locator('#overlay .overlay-line').count()==1
            estimate=float(page.locator('#radius-metric').inner_text().split()[0].replace(',','.'));delta=float(page.locator('#delta-metric').inner_text().split()[0].replace(',','.'))
            assert abs(estimate-22)<1.5,('synthetic fixture estimate',estimate,width);assert delta<.08,('synthetic fixture residual',delta,width);estimates.append(estimate)
            print(f'FIXTURE {ENGINE} {width}x{height}: estimate {estimate:.1f} m, max difference {delta:.3f} mm (synthetic only)')
            bounds();page.screenshot(path=str(OUT/f'schaats-auto-{width}.png'))
            # Existing mathematical demo/record/profile checks remain independent of camera proof.
            example();assert '23,0' in page.locator('#radius-metric').inner_text();expect(page.locator('#source-tag')).to_have_text('REKENVOORBEELD')
            panel('profile');page.locator('#save').click();panel('history');assert page.locator('.record').count()==1;panel('profile')
            with page.expect_download() as downloaded:page.locator('#export').click()
            data=json.loads(Path(downloaded.value.path()).read_text());assert data['demo'] is True and data['status']=='experimental';assert data['calibration']['lensCorrection'] is False
            panel('settings');page.locator('#radius').fill('24');close();assert page.locator('#save').is_disabled();assert page.locator('#radius-metric').inner_text()=='-';page.locator('#measure').click();assert page.locator('#save').is_enabled();assert '24' in page.locator('#target-metric').inner_text()
            panel('settings');page.locator('#mode').select_option('machine');assert page.locator('#measure').is_disabled();page.locator('#machine-stopped').check();close();assert page.locator('#measure').is_enabled();page.locator('#measure').click();panel('settings');page.locator('#machine-stopped').uncheck();assert page.locator('#save').is_disabled();page.locator('#ref-width').fill('350');assert page.locator('#measure').is_disabled();assert page.locator('#pick-edge').is_disabled()
            panel('history');page.locator('#import').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{"schema":"<script>throw 1</script>"}'});expect(page.locator('#history-status')).to_contain_text('Import niet gelukt')
            panel('settings');page.locator('#mode').select_option('manual');page.locator('#radius').fill('23');example()
            measured=[[float(v) for v in pair.split(',')] for pair in page.locator('#overlay .overlay-line').get_attribute('points').split()];target=[[float(v) for v in pair.split(',')] for pair in page.locator('#overlay .overlay-target').get_attribute('points').split()]
            assert len(measured)==len(target)==401;assert max(math.dist(a,b) for a,b in zip(measured,target))<.001;assert page.locator('#delta-metric').inner_text()=='0,000 mm'
            panel('history');page.locator('.record').get_by_role('button',name='Vergelijk',exact=True).click();assert page.locator('#chart polyline[stroke="#98a9b5"]').count()==1;example();assert page.locator('#chart polyline[stroke="#98a9b5"]').count()==0
            panel('history');page.locator('.record').get_by_role('button',name='Vergelijk',exact=True).click();panel('settings');page.locator('#pick-edge').click();assert page.locator('#chart polyline[stroke="#98a9b5"]').count()==0
            example();bounds();page.screenshot(path=str(OUT/f'schaats-{width}.png'))
            if ENGINE=='chromium':
                page.locator('#camera').click();expect(page.locator('#source-tag')).to_have_text('CAMERA');expect(page.locator('#freeze')).to_be_enabled();assert page.locator('#measure').is_disabled();assert page.locator('#save').is_disabled();page.locator('#freeze').click();expect(page.locator('#freeze')).to_have_attribute('aria-label','Camera weergeven');page.locator('#camera').click();expect(page.locator('#status-title')).to_have_text('Camera gesloten')
            assert not errors,errors;assert not external,external
            print(f'PASS {ENGINE} {width}x{height}: auto candidate & ambiguous rejection, calibration gate, fixed viewport, profile, machine stop, import/export/storage; fake camera: {ENGINE=="chromium"}');context.close()
        assert max(estimates)-min(estimates)<1.5,('fixture viewport spread',estimates)
        browser.close()
if __name__=='__main__':run()
