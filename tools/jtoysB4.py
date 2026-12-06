"""Toy test, Chapters 8 and 9. Strip (How to buy): beats 0,1 strip hidden; beats 2..7 button k-2 is-here, k-2 done, visible beat label is the printed move; beat 8 six done.
Strip sits below the 60px header and 8px or more above the active beat's first glyph, inside the page pad. Tapping each button (and Enter on it) lands on that move.
Deck (Dealing): first card open by default; clicking or pressing Enter on each card opens it alone and shows its printed text. --break strips the click handlers."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
H=["Be contract ready early","Bid confidently","Start strong or hold steady","Watch body language","Stay calm","Respect the reserve"]
D=[("Build rapport early","Connection is currency. Charm the agent, and you’ll unlock insider intel, but never the reserve. You gotta finish the game for that one."),("Ask smart questions","Show you’re switched on; it earns respect and often, the inside edge."),("Know if pre-auction offers are welcome","Play the game before the game: sometimes, the win happens before auction day.")]
JS="""()=>{const s=document.getElementById('howtobuy');const on=s.querySelector('.beat.is-on');const st=s.querySelector('.htabs');const t=[...st.querySelectorAll('li')];
 const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,top=1e9;while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1)top=Math.min(top,q.top)}
 let rb=0,rt=1e9,rr=0;t.forEach(li=>{const q=li.firstElementChild.getBoundingClientRect();rb=Math.max(rb,q.bottom);rt=Math.min(rt,q.top);rr=Math.max(rr,q.right)});
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),vis:getComputedStyle(st).visibility,here:t.map((l,i)=>l.classList.contains('is-here')?i:-1).filter(i=>i>=0),done:t.filter(l=>l.classList.contains('is-done')).length,
  eb:(on.querySelector('.eyebrow')||{}).textContent,top:rt,bottom:rb,right:rr,textTop:top,vw:innerWidth,pad:parseFloat(getComputedStyle(s.querySelector('.pin')).paddingLeft)}}"""
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1920,1080),(1440,900),(1280,720),(768,1024),(390,844),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1300); mingap=1e9
            if BRK: await pg.evaluate("document.querySelectorAll('.htabs button,.dbtn').forEach(b=>b.replaceWith(b.cloneNode(true)))")
            for k in range(9):
                await pg.evaluate("(k)=>{const s=document.getElementById('howtobuy');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*((k+.5)/9))}",k); await pg.wait_for_timeout(900)
                r=await pg.evaluate(JS); n+=1; st=k-2
                if k<2: ok=r['beat']==k and r['vis']=='hidden'
                elif k<8: ok=r['beat']==k and r['vis']=='visible' and r['here']==[st] and r['done']==st and r['eb']==H[st]
                else: ok=r['beat']==8 and r['here']==[] and r['done']==6 and r['eb']=='Pro tip:'
                if k>=2:
                    gap=r['textTop']-r['bottom']; mingap=min(mingap,gap)
                    if gap<8 or r['top']<60 or r['right']>r['vw']-r['pad']+1: ok=False
                if not ok: bad+=1; print('FAIL strip',w,'beat',k,r)
            for k in range(6):
                if k%2: 
                    await pg.focus(f'#howtobuy .htabs li:nth-child({k+1}) button'); await pg.keyboard.press('Enter')
                else: await pg.click(f'#howtobuy .htabs li:nth-child({k+1}) button')
                await pg.wait_for_timeout(1500)
                r=await pg.evaluate(JS); n+=1
                if not (r['beat']==k+2 and r['eb']==H[k]): bad+=1; print('FAIL tap',w,'button',k+1,'landed on beat',r['beat'],r['eb'])
            # deck
            await pg.evaluate("(()=>{const s=document.getElementById('dealing');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*(2.5/4))})()"); await pg.wait_for_timeout(1000)
            st=lambda: pg.evaluate("[...document.querySelectorAll('#dealing .dbtn')].map(b=>{const p=document.getElementById(b.getAttribute('aria-controls'));return [b.getAttribute('aria-expanded'),p.hidden,b.textContent,p.textContent,p.getBoundingClientRect().height>0]})")
            s0=await st(); n+=1
            if not (document_ok:=[x[0] for x in s0]==['true','false','false'] and s0[0][4]): bad+=1; print('FAIL deck default',w,s0)
            for k in (1,2,0):
                if k==2: await pg.focus(f'#dealing .deck li:nth-child({k+1}) .dbtn'); await pg.keyboard.press('Enter')
                else: await pg.click(f'#dealing .deck li:nth-child({k+1}) .dbtn')
                await pg.wait_for_timeout(300); s=await st(); n+=1
                ok=[x[0] for x in s]==['true' if i==k else 'false' for i in range(3)] and [x[1] for x in s]==[i!=k for i in range(3)] and s[k][4] and s[k][2]==D[k][0] and s[k][3]==D[k][1]
                if not ok: bad+=1; print('FAIL deck',w,'card',k+1,[(x[0],x[1]) for x in s])
            print(f'{w}x{h}: strip 9 beats, 6 taps, deck 4 states; smallest gap strip to text {round(mingap)}px'); await pg.close()
        await b.close()
    print('TOY CHECKS',n,'ISSUES',bad)
asyncio.run(main())
