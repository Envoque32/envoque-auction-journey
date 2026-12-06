"""Toy test, Chapter 6 (process rail). For each beat: title beat -> rail hidden, no stop. Stops 1..10 -> rail shown, exactly tick k is-here, k-1 ticks done,
marker fraction (k-1)/9, data-stop k, and the visible beat carries the printed heading and line for that stop. Tip beat -> all ten ticks done, none here.
At every width the rail's bottom edge is above the first glyph of the active beat (gap printed, must be >= 8px) and the rail is below the 60px header.
--break shifts the tick mapping by one so the here-tick must mismatch."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
S=[("Arrange finance","Pre-Approval"),("Due diligence","Pest/Building Reports, Contract Review"),("Register to bid","ID Ready"),("Auction day","Bid with Confidence"),("Pay deposit","10% On the Spot"),("Exchange contracts","No Cooling-Off"),("Unconditional","4–6 Weeks, Arrange Removalists"),("Pre-settlement inspection","Last Minute Quality Check"),("Settlement day","Legal and Funds Transfer"),("Key collection","Celebrate!")]
JS="""()=>{const s=document.getElementById('process');const on=s.querySelector('.beat.is-on');const rail=s.querySelector('.prail');const t=[...rail.querySelectorAll('li')];
 const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,top=1e9;while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1)top=Math.min(top,q.top)}
 const rr=rail.getBoundingClientRect();let rb=rr.bottom,rt=rr.top;t.forEach(li=>{const q=li.firstElementChild.getBoundingClientRect();rb=Math.max(rb,q.bottom);rt=Math.min(rt,q.top)});
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),show:rail.classList.contains('is-show'),op:getComputedStyle(rail).opacity,here:t.map((l,i)=>l.classList.contains('is-here')?i:-1).filter(i=>i>=0),done:t.filter(l=>l.classList.contains('is-done')).length,
  pm:parseFloat(rail.style.getPropertyValue('--pm')),stop:+s.dataset.stop,h:(on.querySelector('.b-step')||{}).textContent,l:(on.querySelector('.pline')||{}).textContent,railTop:rt,railBottom:rb,textTop:top}}"""
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1920,1080),(1440,900),(1280,720),(1024,768),(768,1024),(390,844),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1400); mingap=1e9
            for k in range(12):
                await pg.evaluate("(k)=>{const s=document.getElementById('process');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*((k+.5)/12))}",k); await pg.wait_for_timeout(1100)
                r=await pg.evaluate(JS); n+=1; st=k-1
                if BRK and r['here']: r['here']=[r['here'][0]+1]
                if k==0: ok=r['beat']==0 and not r['show'] and r['here']==[] and r['stop']==0
                elif k<=10: ok=r['beat']==k and r['show'] and r['op']=='1' and r['here']==[st] and r['done']==st and abs(r['pm']-st/9)<0.001 and r['stop']==k and r['h']==S[st][0] and r['l']==S[st][1]
                else: ok=r['beat']==11 and r['show'] and r['here']==[] and r['done']==10 and r['stop']==0
                if k>=1:
                    gap=r['textTop']-r['railBottom']; mingap=min(mingap,gap)
                    if gap<8 or r['railTop']<60: ok=False
                if not ok: bad+=1; print('FAIL',w,'beat',k,{x:r[x] for x in ('beat','show','here','done','pm','stop','h','l','railTop','railBottom','textTop')})
            print(f'{w}x{h}: 12 beats checked, smallest gap rail to text {round(mingap)}px'); await pg.close()
        await b.close()
    print('RAIL CHECKS',n,'ISSUES',bad)
asyncio.run(main())
