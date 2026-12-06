"""Toy test, Chapter 5 (journey path) and the pro tip drawer. (1) Scrolling through the chapter lights step 1..5 in order, one at a time, each showing its printed
heading and line; earlier steps get is-done. (2) On desktop the point of light's top moves DOWN with each step and sits within the active step's row. (3) The
pro tip drawer: closed by default and the text hidden; click opens (aria-expanded true, text visible and equals the print); click again closes; keyboard Enter and Space work.
(4) The drawer text is the printed Pro Tip 1. --break makes the drawer ignore clicks."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
STEPS=[("Define what matters:","Your needs, dreams, lifestyle"),("Explore curated properties:","Homes worth your time"),("Join the Buyers Club:","Early access to off-market gems"),("Navigate with confidence:","We’ll guide your prep & strategy"),("Celebrate settlement:","Welcome to the Ènvoque family")]
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1440,900),(390,844)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1500)
            if BRK: await pg.evaluate("document.querySelectorAll('.tipbtn').forEach(b=>b.replaceWith(b.cloneNode(true)))")
            tops=[]
            for k in range(5):
                await pg.evaluate("(k)=>{const s=document.getElementById('journey');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*((k+.5)/5))}",k); await pg.wait_for_timeout(900)
                r=await pg.evaluate("""()=>{const s=document.getElementById('journey');const lis=[...s.querySelectorAll('#jpath li')];const on=lis.map((l,i)=>l.classList.contains('is-on')?i:-1).filter(i=>i>=0);const done=lis.filter(l=>l.classList.contains('is-done')).length;
                  const li=lis[on[0]];const lr=li?li.getBoundingClientRect():null;const lt=document.getElementById('jlight').getBoundingClientRect();
                  return {on,done,h3:li?li.querySelector('h3').textContent:'',p:li?li.querySelector('p').textContent:'',rowTop:lr?lr.top:0,rowBot:lr?lr.bottom:0,lightTop:lt.top,lightVisible:getComputedStyle(document.getElementById('jlight')).display!=='none'}}""")
                n+=1; ok=r['on']==[k] and r['done']==k and r['h3']==STEPS[k][0] and r['p']==STEPS[k][1]
                if w>=900: ok=ok and r['lightVisible'] and r['rowTop']-6<=r['lightTop']<=r['rowBot']; tops.append(round(r['lightTop']))
                if not ok: bad+=1; print('FAIL',w,'step',k+1,r)
            if w>=900:
                n+=1; mono=all(tops[i]<tops[i+1] for i in range(4)); print(w,'light tops',tops,'strictly down:',mono); bad+=0 if mono else 1
            print(w,'steps lit in order with matching printed text:',5,'checked')
            # drawer
            await pg.evaluate("(()=>{const s=document.getElementById('journey');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*.5)})()"); await pg.wait_for_timeout(700)
            st=lambda: pg.evaluate("(()=>{const b=document.querySelector('#journey .tipbtn');const t=document.getElementById('tip1');return [b.getAttribute('aria-expanded'),t.hidden,t.textContent.trim(),t.getBoundingClientRect().height>0]})()")
            s0=await st(); await pg.click('#journey .tipbtn'); await pg.wait_for_timeout(300); s1=await st(); await pg.click('#journey .tipbtn'); await pg.wait_for_timeout(300); s2=await st()
            await pg.focus('#journey .tipbtn'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300); s3=await st(); await pg.keyboard.press('Space'); await pg.wait_for_timeout(300); s4=await st()
            checks={'closed by default':s0[0]=='false' and s0[1] and not s0[3],'click opens, text is printed Pro Tip 1':s1[0]=='true' and not s1[1] and s1[3] and s1[2]=='Clarity upfront = swagger under the hammer.','click closes':s2[0]=='false' and s2[1],'Enter opens':s3[0]=='true' and not s3[1],'Space closes':s4[0]=='false' and s4[1]}
            for k,v in checks.items():
                n+=1; print(w,'drawer:',k,'OK' if v else 'FAIL'); bad+=0 if v else 1
            await pg.close()
        await b.close()
    print('TOY CHECKS',n,'ISSUES',bad)
asyncio.run(main())
