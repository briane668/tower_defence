import asyncio,json,sys
from playwright.async_api import async_playwright
MATTER=open('node_modules/matter-js/build/matter.min.js').read()
ACC=float(sys.argv[1]) if len(sys.argv)>1 else .04
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':900,'height':500})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/matter.min.js',lambda r:r.fulfill(body=MATTER,content_type='application/javascript'))
        await pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
        await pg.goto('http://localhost:8765/v.html');await pg.wait_for_timeout(1200)
        await pg.evaluate('code=>__t.ev(code)',open('bot.js').read())
        E=lambda c:pg.evaluate("__t.ev(%r)"%c)
        await pg.click('#newBtn');await pg.wait_for_timeout(500)
        await pg.evaluate("botCards()")
        await pg.evaluate("window.requestAnimationFrame=()=>0")  # stop render loop
        for n in range(30):
            r=await pg.evaluate(f"botNight({ACC})")
            await pg.evaluate("botCards();botShop()")
            print(json.dumps(r),flush=True)
            if r['over']:break
        print('ERR',errs[:3]);await b.close()
asyncio.run(main())
