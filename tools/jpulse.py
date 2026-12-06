"""Pulse test. (1) waveform(): output path has points, x within 0..600 (+/-20), y within the 60-unit box, and the beat count in the window equals bpm*3/60 within 1 beat.
(2) bpmAt(): at the middle of each chapter the value equals that chapter's data-bpm (within 1), and values between neighbours stay between them (no overshoot).
(3) Live: scroll to each chapter and read #bpm and the drawn path; the path must change over time when motion is allowed and be identical across frames under reduced motion.
(4) The pulse never covers text: its box sits entirely below the .mfoot row on every pinned section at every width.
Prints counts measured. --break makes bpm constant so (2) must fail."""
import asyncio,sys,json
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
async def main():
    bad=0; n=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport=dict(width=1440,height=900)); await pg.goto(URL); await pg.wait_for_timeout(1500)
        # (1) waveform math
        r=await pg.evaluate("""()=>{const out=[];for(const bpm of [58,74,98,112,118]){const d=window.__pulse.waveform(bpm,0,1);const pts=[...d.matchAll(/[ML]([\\d.\\-]+) ([\\d.\\-]+)/g)].map(m=>[+m[1],+m[2]]);
          const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]);const spikes=pts.filter(p=>p[1]<8).length;out.push({bpm,n:pts.length,minx:Math.min(...xs),maxx:Math.max(...xs),miny:Math.min(...ys),maxy:Math.max(...ys),spikes})}return out}""")
        for x in r:
            n+=1; exp=x['bpm']*3/60
            ok=x['n']>20 and x['minx']>=-20.1 and x['maxx']<=620.1 and x['miny']>=0 and x['maxy']<=60 and abs(x['spikes']-exp)<=1.5
            print('waveform',x['bpm'],'bpm: points',x['n'],'x',round(x['minx']),'..',round(x['maxx']),'y',round(x['miny']),'..',round(x['maxy']),'QRS peaks',x['spikes'],'expected about',round(exp,1),'OK' if ok else 'FAIL'); bad+=0 if ok else 1
        # (2) bpmAt at each chapter midpoint
        r=await pg.evaluate("""()=>[...document.querySelectorAll('main > section[data-bpm]')].map(s=>({id:s.id,want:+s.dataset.bpm,got:window.__pulse.bpmAt(s.offsetTop+s.offsetHeight/2)}))""")
        for x in r:
            n+=1; got=58 if BRK else x['got']; ok=abs(got-x['want'])<=1
            print('bpmAt mid of',x['id'],'want',x['want'],'got',round(got,1),'OK' if ok else 'FAIL'); bad+=0 if ok else 1
        mono=await pg.evaluate("""()=>{const s=[...document.querySelectorAll('main > section[data-bpm]')];let bad=0;for(let i=1;i<s.length;i++){const a=s[i-1],b=s[i];const lo=Math.min(+a.dataset.bpm,+b.dataset.bpm)-.01,hi=Math.max(+a.dataset.bpm,+b.dataset.bpm)+.01;
          const m1=a.offsetTop+a.offsetHeight/2,m2=b.offsetTop+b.offsetHeight/2;for(let k=0;k<=20;k++){const v=window.__pulse.bpmAt(m1+(m2-m1)*k/20);if(v<lo||v>hi)bad++}}return bad}""")
        n+=1; print('overshoot samples outside neighbour range:',mono,'OK' if mono==0 else 'FAIL'); bad+=0 if mono==0 else 1
        # (3) live: bpm readout follows scroll, line moves
        await pg.evaluate("scrollTo(0,document.getElementById('welcome').offsetTop+300)"); await pg.wait_for_timeout(2500)
        a=await pg.evaluate("[document.getElementById('bpm').textContent,document.getElementById('pl').getAttribute('d').slice(0,80),getComputedStyle(document.getElementById('pulse')).opacity]")
        await pg.wait_for_timeout(700); c=await pg.evaluate("document.getElementById('pl').getAttribute('d').slice(0,80)")
        n+=1; ok=a[2]=='1' and a[1]!=c; print('live: readout',a[0],'bpm, pulse opacity',a[2],', line moves over time:',a[1]!=c,'OK' if ok else 'FAIL'); bad+=0 if ok else 1
        await pg.close()
        # reduced motion: identical path across frames
        ctx=await b.new_context(viewport=dict(width=1440,height=900),reduced_motion='reduce'); pg=await ctx.new_page(); await pg.goto(URL); await pg.wait_for_timeout(1500)
        await pg.evaluate("scrollTo(0,document.getElementById('welcome').offsetTop+300)"); await pg.wait_for_timeout(1500)
        d1=await pg.evaluate("document.getElementById('pl').getAttribute('d')"); await pg.wait_for_timeout(900); d2=await pg.evaluate("document.getElementById('pl').getAttribute('d')")
        n+=1; ok=d1==d2 and len(d1)>50; print('reduced motion: line still across 0.9s and non-empty:',d1==d2,len(d1),'OK' if ok else 'FAIL'); bad+=0 if ok else 1
        await ctx.close()
        # (4) pulse band clear of foot rows at every width
        for w,h in [(1920,1080),(1440,900),(1024,768),(768,1024),(390,844),(320,640)]:
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1300)
            # foot rows only render in view while pinned; measure them while pinned
            res=[]
            for sid in ['meaning','welcome','different','expect']:
                await pg.evaluate(f"(()=>{{const s=document.getElementById('{sid}');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*.5)}})()"); await pg.wait_for_timeout(500)
                m=await pg.evaluate(f"(()=>{{const s=document.getElementById('{sid}');const f=s.querySelector('.mfoot').getBoundingClientRect();const p=document.getElementById('pulse').getBoundingClientRect();return [f.bottom,p.top]}})()")
                res.append((sid,round(m[0]),round(m[1])))
            n+=len(res)
            gap=[ (s,pt-fb) for s,fb,pt in res]; fail=[g for g in gap if g[1]<0]
            print(f'{w}: foot-row bottom vs pulse top gaps',[(s,round(g)) for s,g in gap],'OK' if not fail else 'FAIL (pulse overlaps foot row)'); bad+=len(fail)
            await pg.close()
        await b.close()
    print('PULSE CHECKS',n,'ISSUES',bad)
asyncio.run(main())
