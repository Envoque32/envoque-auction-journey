"""Ink fit: for every heading line, the rendered glyph run (Range rect) must lie inside the line's own box (the mask) and inside the viewport. Prints slack in px."""
import asyncio,json,sys
from playwright.async_api import async_playwright
JS="""(sel)=>[...document.querySelectorAll(sel)].map(e=>{const r=document.createRange();r.selectNodeContents(e);const g=r.getBoundingClientRect();const b=(e.closest('.l')||e).getBoundingClientRect();
 return {t:e.textContent.trim().slice(0,22),inkW:Math.round(g.width),boxW:Math.round(b.width),slackL:Math.round(g.left-b.left),slackR:Math.round(b.right-g.right),vwSlack:Math.round(innerWidth-g.right)}})"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); bad=0
        for tag,(w,h) in {'1920':(1920,1080),'1440':(1440,900),'1024':(1024,768),'768':(768,1024),'390':(390,844),'320':(320,640)}.items():
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto('http://localhost:8851/'); await pg.wait_for_timeout(2300)
            r=await pg.evaluate(JS,'#intro h1 .l>span')
            for x in r:
                ok=x['slackR']>=0 and x['slackL']>=-1 and x['vwSlack']>=0
                if not ok: bad+=1
                print(tag,x['t'],'ink',x['inkW'],'box',x['boxW'],'slack L/R',x['slackL'],x['slackR'],'to viewport',x['vwSlack'],'OK' if ok else 'FAIL')
            await pg.close()
        print('ISSUES',bad); await b.close()
asyncio.run(main())
