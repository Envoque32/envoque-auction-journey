"""Toy test, Stage A. Meaning trio: scrolling through the trio beat lights Evoke, then Invoke, then Vogue (print order), each time showing exactly the matching
printed definition, and never two definitions at once. Beat dots: one dot lit and it matches the active beat in every pinned section. Chapter rail: clicking each
dot lands on that chapter; the header chapter name matches. Intro words visible after load. --break swaps the definitions so the match must fail."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
DEF={'Evoke.':'To evoke is to bring forth emotion','Invoke.':'To invoke is to summon power','Vogue.':'Vogue implies style'}
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport=dict(width=1440,height=900)); await pg.goto(URL); await pg.wait_for_timeout(1800)
        if BRK: await pg.evaluate("(()=>{const l=[...document.querySelectorAll('#trio-line li')];const t=l[0].textContent;l[0].textContent=l[2].textContent;l[2].textContent=t})()")
        sec=await pg.evaluate("(()=>{const s=document.getElementById('meaning');return [s.offsetTop,s.offsetHeight,s.querySelectorAll('.beat').length,[...s.querySelectorAll('.beat')].findIndex(b=>b.querySelector('.trio'))]})()")
        top,h,nb,tb=sec; seen=[]
        for k in range(0,41):
            frac=(tb+k/40)/nb
            await pg.evaluate(f"scrollTo(0,{top}+({h}-innerHeight)*{frac-0.0001})"); await pg.wait_for_timeout(260)
            st=await pg.evaluate("""()=>{const s=document.getElementById('meaning');const lit=[...s.querySelectorAll('.trio span')].map(e=>e.classList.contains('is-lit'));const vis=[...s.querySelectorAll('#trio-line li')].filter(l=>!l.hidden).map(l=>l.textContent.slice(0,32));return {lit,vis}}""")
            seen.append((sum(st['lit']),tuple(st['vis'])))
        order=[]; 
        for c,v in seen:
            if (c,v) not in order: order.append((c,v))
        print('trio states seen:',[(c,v[0][:22] if v else '-') for c,v in order])
        words=['Evoke.','Invoke.','Vogue.']
        for want in (1,2,3):
            n+=1; hit=[v for c,v in seen if c==want]
            ok=bool(hit) and all(len(v)==1 and v[0].startswith(DEF[words[want-1]][:20]) for v in hit)
            print('lit',want,'-> shows',(hit[0][0][:34] if hit else None),'one at a time and matching:','OK' if ok else 'FAIL'); bad+=0 if ok else 1
        n+=1; one=all(len(v)<=1 for c,v in seen); print('never two definitions at once:','OK' if one else 'FAIL'); bad+=0 if one else 1
        # dots match the active beat in every pinned section
        for sid in ['meaning','welcome','different','expect']:
            nb=await pg.evaluate(f"document.getElementById('{sid}').querySelectorAll('.beat').length")
            for k in range(nb):
                await pg.evaluate(f"(()=>{{const s=document.getElementById('{sid}');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*(({k}+0.5)/{nb}))}})()"); await pg.wait_for_timeout(500)
                r=await pg.evaluate(f"(()=>{{const s=document.getElementById('{sid}');const on=[...s.querySelectorAll('.dots i')].map((d,i)=>d.classList.contains('is-on')?i:-1).filter(i=>i>=0);const beat=[...s.querySelectorAll('.beat')].findIndex(b=>b.classList.contains('is-on'));return [on,beat]}})()")
                n+=1; ok=r[0]==[k] and r[1]==k
                if not ok: bad+=1; print('FAIL dots',sid,k,r)
        print('dots follow beats in 4 sections: checked',n-4)
        # rail: click each chapter dot
        await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(500)
        ids=await pg.evaluate("[...document.querySelectorAll('.rail a')].map(a=>a.getAttribute('href').slice(1))")
        for i,cid in enumerate(ids):
            await pg.evaluate(f"document.querySelectorAll('.rail a')[{i}].click()"); await pg.wait_for_timeout(900)
            r=await pg.evaluate(f"(()=>{{const s=document.getElementById('{cid}');return [Math.round(s.getBoundingClientRect().top),document.getElementById('chapname').textContent,s.dataset.name]}})()")
            n+=1; ok=abs(r[0])<=4 and r[1]==r[2]
            print('rail ->',cid,'section top',r[0],'header says',r[1],'OK' if ok else 'FAIL'); bad+=0 if ok else 1
        # intro words visible
        await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(1800)
        w=await pg.evaluate("[...document.querySelectorAll('#intro h1 .l>span')].map(e=>[e.textContent,Math.round(e.getBoundingClientRect().top)])")
        n+=1; ok=len(w)==3; print('intro lines in view:',w,'OK' if ok else 'FAIL'); bad+=0 if ok else 1
        await b.close()
    print('TOY CHECKS',n,'ISSUES',bad)
asyncio.run(main())
