import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1500,'height':900})
        errs=[]; pg.on('pageerror',lambda e:errs.append('PE:'+str(e)+' | '+(e.stack or '')[:300]))
        await pg.goto('file://'+sys.argv[1]); await pg.wait_for_timeout(5000)
        ids=await pg.evaluate("[...document.querySelectorAll('section[id^=sec-]')].map(s=>s.id)")
        empty=await pg.evaluate("[...document.querySelectorAll('section[id^=sec-]')].filter(s=>s.innerText.trim().length<40).map(s=>s.id)")
        print('sections',len(ids),'empty',empty)
        print('\n'.join(errs) or 'NO PAGE ERRORS')
        await b.close()
asyncio.run(main())
