"""Click every visible button on every page (desktop and phone) and report JS errors."""
import asyncio, os
from playwright.async_api import async_playwright
import sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B=(sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8765/')
pages=sorted(f for f in os.listdir(ROOT) if f.endswith('.html'))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in (1280,390):
            ctx=await b.new_context(viewport={'width':w,'height':900}); pg=await ctx.new_page()
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
            total=0
            for page in pages:
                await pg.goto(B+page); await pg.wait_for_timeout(400)
                n=await pg.eval_on_selector_all('button','e=>e.length')
                for i in range(n):
                    await pg.goto(B+page); await pg.wait_for_timeout(300)
                    btns=await pg.query_selector_all('button')
                    if i>=len(btns): continue
                    bt=btns[i]
                    if not await bt.is_visible(): continue
                    label=(await bt.inner_text()).strip()[:30]
                    errs.clear()
                    try: await bt.click(timeout=2000)
                    except Exception as e: print(w,page,'CLICKFAIL',label,str(e)[:80]); continue
                    await pg.wait_for_timeout(250); total+=1
                    if errs: print(w,page,'ERR',label,errs[:2])
            print(w,'clicked',total)
            await ctx.close()
        await b.close()
asyncio.run(main())
