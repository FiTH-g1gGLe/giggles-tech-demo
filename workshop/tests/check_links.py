"""Check every link, image, anchor, JS error and sideways scroll on every page, desktop and phone.
Serve the repo root first: python3 -m http.server 8765"""
import asyncio, os, json
from playwright.async_api import async_playwright
import sys
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B=(sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8765/')
pages=sorted(f for f in os.listdir(ROOT) if f.endswith('.html'))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in [(1280,900),(390,844)]:
            ctx=await b.new_context(viewport={'width':w,'height':h}); pg=await ctx.new_page()
            errs=[]; pg.on('console', lambda m: m.type=='error' and errs.append(m.text)); pg.on('pageerror', lambda e: errs.append(str(e)))
            report={}
            for page in pages:
                errs.clear()
                await pg.goto(B+page); await pg.wait_for_timeout(700)
                links=await pg.eval_on_selector_all('a','e=>e.map(a=>[a.getAttribute("href"),a.innerText.trim().slice(0,30)])')
                imgs=await pg.eval_on_selector_all('img','e=>e.filter(i=>i.complete&&i.naturalWidth==0).map(i=>i.getAttribute("src"))')
                ids=await pg.eval_on_selector_all('[id]','e=>e.map(x=>x.id)')
                over=await pg.evaluate('document.documentElement.scrollWidth>innerWidth+1')
                bad=[]
                for href,txt in links:
                    if href is None or href=='' : bad.append(('NOHREF',txt)); continue
                    if href.startswith(('http','mailto','tel')): bad.append(('EXT',href,txt)); continue
                    if href=='#': bad.append(('HASH',txt)); continue
                    path,_,frag=href.partition('#')
                    report.setdefault('_targets',set()).add((page,href,txt))
                    if path:
                        r=await pg.request.get(B+path.split('?')[0])
                        if r.status!=200: bad.append((r.status,href,txt))
                    elif frag and frag not in ids: bad.append(('NOANCHOR',href,txt))
                report[page]={'bad':bad,'brokenimg':imgs,'errors':list(errs),'hscroll':over}
            print('=====',w)
            for k,v in report.items():
                if k=='_targets': continue
                if any([v['bad'],v['brokenimg'],v['errors'],v['hscroll']]): print(k, json.dumps(v)[:900])
            # anchors on other pages
            if w==1280:
                for page,href,txt in sorted(report['_targets']):
                    path,_,frag=href.partition('#')
                    if path and frag:
                        await pg.goto(B+path); await pg.wait_for_timeout(500)
                        if not await pg.query_selector('#'+frag): print('MISSING ANCHOR',page,href,txt)
            await ctx.close()
        await b.close()
asyncio.run(main())
