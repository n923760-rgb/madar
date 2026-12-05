from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import os
import tempfile
ROOT=Path(__file__).resolve().parent
results=[]
def passed(name):
    results.append(name)
    print('PASS',name)
with tempfile.TemporaryDirectory(prefix='madar-browser-') as output, sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('MADAR_CHROMIUM'), args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_content((ROOT/'index.html').read_text())
    page.screenshot(path=str(Path(output)/'home-light.png'),full_page=True)
    page.locator('#theme').click();page.screenshot(path=str(Path(output)/'home-dark.png'),full_page=True);page.locator('#theme').click()
    assert page.locator('h1').inner_text()=='يومك، أخفّ مع مدار.'
    for direction,title in [('up','التقويم'),('right','أشيائي'),('left','الوارد'),('down','اسأل مدار')]:
        page.locator('.shortcut.'+direction).click();assert page.locator('h1').inner_text()==title;page.locator('.brand').click()
    passed('four visible shortcut destinations')
    def gesture(dx,dy,wait=0):
        b=page.locator('#circle').bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2
        page.mouse.move(x,y);page.mouse.down();page.wait_for_timeout(wait);page.mouse.move(x+dx,y+dy,steps=3);page.mouse.up()
    for dx,dy,title in [(0,-65,'التقويم'),(65,0,'أشيائي'),(-65,0,'الوارد'),(0,65,'اسأل مدار')]:
        gesture(dx,dy);assert page.locator('h1').inner_text()==title;page.locator('.brand').click()
    passed('four physical swipe directions')
    before=page.evaluate('state.captures.length');gesture(0,0,410);assert page.locator('h1').inner_text()=='الوارد';assert page.evaluate('state.captures.length')==before+1;page.locator('.brand').click()
    passed('hold-release submits one synthetic capture')
    before=page.evaluate('state.captures.length');gesture(0,-110,410);assert page.evaluate('state.captures.length')==before
    passed('upward recording cancellation')
    b=page.locator('#circle').bounding_box();page.mouse.move(b['x']+b['width']/2,b['y']+b['height']/2);page.mouse.down();page.wait_for_timeout(410);page.locator('#circle').dispatch_event('pointercancel');page.mouse.up();assert page.evaluate('state.captures.length')==before
    passed('pointer cancellation does not submit')
    page.locator('[data-nav=settings]').click();page.locator('[data-dir=up]').select_option('text');page.locator('.brand').click();gesture(0,-65);assert page.locator('#modal').is_visible();page.locator('#close').click()
    passed('customized swipe destination')
    page.locator('[data-nav=settings]').click();page.locator('[data-online]').click();page.locator('.brand').click();page.locator('.quick [data-nav=text]').click();page.locator('#capturetext').fill('مهمة تجريبية للاختبار');page.locator('#captureform .primary').click();assert page.evaluate('state.captures[0].status')=='queued';page.locator('[data-filter=queued]').click();assert page.locator('[data-capture]').count()==1
    page.locator('[data-capture]').first.click();assert page.locator('[data-retry]').is_disabled();page.locator('#close').click();page.locator('[data-nav=settings]').click();page.locator('[data-online]').click();page.locator('.brand').click();page.locator('.left').click();page.locator('[data-capture]').first.click();page.locator('[data-retry]').click();assert page.evaluate('state.captures[0].status')=='clarify'
    passed('offline queue and explicit retry')
    page.locator('[data-capture]').first.click();page.locator('#when').fill('2027-01-07T15:30');page.locator('#resolveform .primary').click();assert page.evaluate('state.records[0].month')==0;assert page.evaluate('state.records[0].year')==2027;page.locator('#toast [data-undo]').click();assert page.evaluate('state.captures[0].status')=='clarify';assert page.evaluate('state.records.length')==2
    passed('simulated save and targeted undo')
    page.locator('.brand').click();page.locator('.down').click();page.locator('[data-ask-example]').click();assert page.locator('[data-source]').count()==1;page.locator('[data-source]').click();assert page.locator('#modal').is_visible();page.locator('#close').click();page.locator('#question').fill('معلومات غير معروفة');page.locator('#askform button').click();assert 'لا توجد نتيجة موثوقة' in page.locator('#view').inner_text()
    passed('source-linked retrieval and unknown-answer guard')
    count=0
    for w,h in [(320,568),(390,844),(430,932),(740,360),(800,1000)]:
      page.set_viewport_size({'width':w,'height':h})
      for theme in ['light','dark']:
       for scale in [1,2]:
        for route in ['home','inbox','things','calendar','ask','settings']:
         page.evaluate('(v)=>{state.theme=v[0];document.documentElement.style.fontSize=(16*v[1])+"px";nav(v[2])}',[theme,scale,route]);
         assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(w,h,theme,scale,route)
         count+=1
    passed(f'{count} viewport/theme/text-size cases without page horizontal overflow')
    assert not errors,errors
    passed('no browser JavaScript errors')
    browser.close()
print(json.dumps({'status':'PASS','engine':'Chromium via Playwright','checks':results,'limitations':'Synthetic browser simulation only; no actual Flutter, backend, OS accessibility, native audio or persistence.'},ensure_ascii=False))
