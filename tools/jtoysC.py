"""Toy test, Stage C. MYTHS: each of the nine cards shows the printed myth with the answer hidden before the middle of its beat, and the printed answer (that card's,
one only) after it; click and Enter each toggle the card; the closed front sits inside the page pad, below the header and above the foot row. POWER BAR: eight segments
follow the eight moves and the move's printed heading shows. CHECKLIST: seven boxes with the printed labels; ticking each raises the ring count to k of 7, is-full only at 7,
unticking drops it, Space works from the keyboard, each row is at least 40px tall, and a reload leaves nothing ticked (nothing stored). TYPES: icon strip hidden on the title,
icon k lit on type k with the printed name and a 'Pro tip:' label, tapping each icon lands on it, strip inside the pad, below the header and 8px or more above the text.
--break strips the handlers and swaps two myth answers."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
M=[("“I can pull out later”","Contracts are exchanged on the spot"),("“Pre-approval = guaranteed loan”","Only if funds & paperwork are ready."),("“I’ll get a better deal if I wait until after the auction.”","That strategy’s like waiting"),("“Vendor bids mean no one’s interested”","Not true, it’s part of the auction dance."),("“The highest bid always wins.”","Only if the reserve is met."),("“The guide price is the real price.”","It’s the vibe, not the verdict."),("“I can bring my mate to bid for me without registering.”","Unless your mate is psychic"),("“I can just tweak the contract on the day.”","Not at auction you can’t."),("“Auctions are rigged.”","That’s a Netflix plot, not real estate.")]
P=["Do two inspections","Watch live auctions","Pre-register","Build rapport","Bring a calm supporter","Confirm your deposit transfer process in advance","Watch body language, not just numbers","Have your legal team on speed dial"]
C=["Pre-approval ready","ID & registration","Deposit sorted (and raised your transfer limit)","Lawyer briefed","Strategy set","Game face on","Champagne chilling"]
T=["On-site auction","In-room auction","Boardroom auction","Private auction","Online auction","Timed auction"]
TOP="""(on)=>{const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,top=1e9;while(n=w.nextNode()){if(!n.textContent.trim()||n.parentElement.closest('[hidden]'))continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1)top=Math.min(top,q.top)}return top}"""
MY="""()=>{const s=document.getElementById('myths');const on=s.querySelector('.beat.is-on');const b=on.querySelector('.mbtn');if(!b)return {beat:[...s.querySelectorAll('.beat')].indexOf(on),none:1};
 const open=[...s.querySelectorAll('.mans')].filter(a=>!a.hidden&&a.closest('.beat.is-on')).map(a=>a.textContent);const r=document.createRange();r.selectNodeContents(b);const q=[...r.getClientRects()].filter(x=>x.width>1);
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),exp:b.getAttribute('aria-expanded'),q:b.textContent,open,l:Math.min(...q.map(x=>x.left)),r:Math.max(...q.map(x=>x.right)),t:Math.min(...q.map(x=>x.top)),b:Math.max(...q.map(x=>x.bottom)),
  foot:s.querySelector('.mfoot').getBoundingClientRect().top,pad:parseFloat(getComputedStyle(s.querySelector('.pin')).paddingLeft),vw:innerWidth}}"""
RAIL="""(sid)=>{const s=document.getElementById(sid);const on=s.querySelector('.beat.is-on');const st=s.querySelector('.fbar,.htabs');const t=[...st.querySelectorAll('li')];
 const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,top=1e9;while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1)top=Math.min(top,q.top)}
 let rb=0,rt=1e9,rr=0;t.forEach(li=>{const q=(li.firstElementChild||li).getBoundingClientRect();rb=Math.max(rb,q.bottom);rt=Math.min(rt,q.top);rr=Math.max(rr,q.right)});
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),show:st.classList.contains('is-show'),here:t.map((l,i)=>l.classList.contains('is-here')?i:-1).filter(i=>i>=0),done:t.filter(l=>l.classList.contains('is-done')).length,
  eb:(on.querySelector('.eyebrow,.tname')||{}).textContent,tip:(on.querySelector('.ttip b')||{}).textContent,top:rt,bottom:rb,right:rr,textTop:top,vw:innerWidth,pad:parseFloat(getComputedStyle(s.querySelector('.pin')).paddingLeft)}}"""
CL="""()=>{const c=document.querySelector('#power .beat.cl');const bx=[...c.querySelectorAll('input')];return {labels:bx.map(b=>b.nextElementSibling.textContent),checked:bx.filter(b=>b.checked).length,num:c.querySelector('.ring b').textContent,k:parseFloat(c.querySelector('.ring').style.getPropertyValue('--k')),full:c.classList.contains('is-full'),done:+c.dataset.done,minH:Math.min(...bx.map(b=>b.parentElement.getBoundingClientRect().height)),on:c.classList.contains('is-on')}}"""
async def go(pg,sid,frac):
    await pg.evaluate("([sid,f])=>{const s=document.getElementById(sid);scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*f)}",[sid,frac]); await pg.wait_for_timeout(650)
async def main():
    bad=0;n=0
    def chk(ok,msg):
        nonlocal bad,n; n+=1
        if not ok: bad+=1; print('FAIL',msg)
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1440,900),(1280,720),(768,1024),(390,844),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1300)
            if BRK: await pg.evaluate("(()=>{document.querySelectorAll('.mbtn,.ticks input,.ticons button').forEach(b=>b.replaceWith(b.cloneNode(true)));const a=document.querySelectorAll('.mans');const t=a[0].textContent;a[0].textContent=a[8].textContent;a[8].textContent=t})()")
            for k in range(9):
                await go(pg,'myths',(3+k+.2)/12); r=await pg.evaluate(MY)
                chk(r.get('beat')==3+k and r['exp']=='false' and r['open']==[] and r['q']==M[k][0] and r['l']>=r['pad']-2 and r['r']<=r['vw']-r['pad']+2 and r['t']>=60 and r['b']<=r['foot']-4,f'{w} myth {k+1} front {r}')
                await go(pg,'myths',(3+k+.7)/12); r=await pg.evaluate(MY)
                chk(r.get('beat')==3+k and r['exp']=='true' and len(r['open'])==1 and r['open'][0].startswith(M[k][1]) and r['q']==M[k][0],f'{w} myth {k+1} back {str(r)[:200]}')
                if k in (0,4,8):
                    await pg.click('#myths .beat.is-on .mbtn'); await pg.wait_for_timeout(200); r1=await pg.evaluate(MY)
                    await pg.focus('#myths .beat.is-on .mbtn'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200); r2=await pg.evaluate(MY)
                    chk(r1['exp']=='false' and r1['open']==[] and r2['exp']=='true' and len(r2['open'])==1,f'{w} myth {k+1} click/Enter toggle {r1["exp"]} {r2["exp"]}')
            mingap=1e9
            for k in range(11):
                await go(pg,'power',(k+.5)/11); r=await pg.evaluate(RAIL,'power'); st=k-2
                if k<2: ok=r['beat']==k and not r['show']
                elif k<10: ok=r['beat']==k and r['show'] and r['here']==[st] and r['done']==st and r['eb']==P[st]
                else: ok=r['beat']==10 and r['here']==[] and r['done']==8
                if k>=2:
                    gap=r['textTop']-r['bottom']; mingap=min(mingap,gap); ok=ok and gap>=8 and r['top']>=60
                chk(ok,f'{w} power beat {k} {r}')
            await go(pg,'power',10.5/11); c0=await pg.evaluate(CL)
            chk(c0['on'] and c0['labels']==C and c0['checked']==0 and c0['num']=='0' and not c0['full'] and c0['minH']>=40,f'{w} checklist start {c0}')
            for k in range(7):
                if k==3: await pg.focus(f'#power .ticks li:nth-child({k+1}) input'); await pg.keyboard.press('Space')
                else: await pg.click(f'#power .ticks li:nth-child({k+1}) label')
                await pg.wait_for_timeout(120); c=await pg.evaluate(CL)
                chk(c['checked']==k+1 and c['num']==str(k+1) and abs(c['k']-(k+1)/7)<0.001 and c['done']==k+1 and c['full']==(k==6),f'{w} checklist tick {k+1} {c}')
            await pg.click('#power .ticks li:nth-child(2) label'); await pg.wait_for_timeout(120); c=await pg.evaluate(CL)
            chk(c['checked']==6 and c['num']=='6' and not c['full'],f'{w} checklist untick {c}')
            await pg.reload(); await pg.wait_for_timeout(1200); c=await pg.evaluate(CL); ls=await pg.evaluate("localStorage.length+sessionStorage.length+document.cookie.length")
            chk(c['checked']==0 and c['num']=='0' and ls==0,f'{w} checklist after reload {c} storage {ls}')
            tgap=1e9
            for k in range(7):
                await go(pg,'types',(k+.5)/7); r=await pg.evaluate(RAIL,'types'); st=k-1
                if k==0: ok=r['beat']==0 and not r['show']
                else:
                    gap=r['textTop']-r['bottom']; tgap=min(tgap,gap)
                    ok=r['beat']==k and r['show'] and r['here']==[st] and r['done']==st and r['eb']==T[st] and r['tip']=='Pro tip:' and gap>=8 and r['top']>=60 and r['right']<=r['vw']-r['pad']+1
                chk(ok,f'{w} types beat {k} {r}')
            for k in range(6):
                await pg.click(f'#types .htabs li:nth-child({k+1}) button'); await pg.wait_for_timeout(1400); r=await pg.evaluate(RAIL,'types')
                chk(r['beat']==k+1 and r['eb']==T[k],f'{w} types tap {k+1} landed {r["beat"]} {r["eb"]}')
            print(f'{w}x{h}: myths 9 cards, power 11 beats, checklist, types; gap bar to text {round(mingap)}px, icon strip to text {round(tgap)}px'); await pg.close()
        await b.close()
    print('TOY CHECKS',n,'ISSUES',bad)
asyncio.run(main())
