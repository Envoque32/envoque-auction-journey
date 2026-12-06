"""Toy test, Chapter 7 (fundamentals readiness bar). Beats 0 and 1 (title, intro): bar hidden. Beats 2..6: bar shown, segment k-2 is-here, k-2 segments done, and the
visible beat's label is the printed fundamental. Beat 7 (pro tip): five done, none here. At each width the bar sits below the 60px header and at least 8px above the
first glyph of the active beat. --break shifts the here-segment by one."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
H=["Know your budget","Get legal advice early","Inspect twice","Plan your bidding strategy","Organise deposit transfer"]
JS="""()=>{const s=document.getElementById('fundamentals');const on=s.querySelector('.beat.is-on');const bar=s.querySelector('.fbar');const t=[...bar.querySelectorAll('li')];
 const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,top=1e9;while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1)top=Math.min(top,q.top)}
 let rb=0,rt=1e9;t.forEach(li=>{const q=li.getBoundingClientRect();rb=Math.max(rb,q.bottom);rt=Math.min(rt,q.top)});
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),show:bar.classList.contains('is-show'),here:t.map((l,i)=>l.classList.contains('is-here')?i:-1).filter(i=>i>=0),done:t.filter(l=>l.classList.contains('is-done')).length,
  eb:(on.querySelector('.eyebrow')||{}).textContent,barTop:rt,barBottom:rb,textTop:top}}"""
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1920,1080),(1440,900),(1280,720),(1024,768),(768,1024),(390,844),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1400); mingap=1e9
            for k in range(8):
                await pg.evaluate("(k)=>{const s=document.getElementById('fundamentals');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*((k+.5)/8))}",k); await pg.wait_for_timeout(1100)
                r=await pg.evaluate(JS); n+=1; st=k-2
                if BRK and r['here']: r['here']=[r['here'][0]+1]
                if k<2: ok=r['beat']==k and not r['show'] and r['here']==[]
                elif k<7: ok=r['beat']==k and r['show'] and r['here']==[st] and r['done']==st and r['eb']==H[st]
                else: ok=r['beat']==7 and r['show'] and r['here']==[] and r['done']==5 and r['eb']=='Pro tip:'
                if k>=2:
                    gap=r['textTop']-r['barBottom']; mingap=min(mingap,gap)
                    if gap<8 or r['barTop']<60: ok=False
                if not ok: bad+=1; print('FAIL',w,'beat',k,r)
            print(f'{w}x{h}: 8 beats checked, smallest gap bar to text {round(mingap)}px'); await pg.close()
        await b.close()
    print('BAR CHECKS',n,'ISSUES',bad)
asyncio.run(main())
