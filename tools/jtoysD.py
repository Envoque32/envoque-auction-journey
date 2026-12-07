"""Toy test, Stage D.
HAMMER: entering After the hammer falls from above fires exactly one hit (counter +1, pin gets is-hit, the butter pulse copy shows, then fades to 0 within 2.5s);
 scrolling inside the chapter adds none; leaving upward and re-entering adds one more. Reduced motion: the counter still moves but no animation class and no butter line.
BREATHE: off by default (aria-pressed false, no phase). Click: pressed, phase 'in' and the printed 'In through the nose,' takes butter; the ring grows during the in-breath;
 by 5s the phase is 'out' and 'out through the mouth.' takes butter; after 7s the pulse reads at least 2 BPM under the chapter's resting value; click again stops and clears;
 Space toggles from the keyboard; scrolling to the next beat stops it. The ring sits inside the page pad, below the header, above the foot row, and touches no text but its own
 label. Reduced motion: phases still alternate, the ring does not scale.
LOOKUP: 40 terms, count '40 / 40'. Search and letter results are compared with the printed term data (qa/lingo_data.json), singly and combined; a miss shows the message and
 hides both lists; clearing restores 40. LADDER: each of six terms lights its own part in butter, one at a time, click or Enter; pressing again clears it.
LAYOUT of the lookup at five widths: no sideways scroll, every visible term inside the page pad, no two term cards overlap, the bar stays stuck under the header, and on
 phones the ladder is still on screen when the last auction term is centred. --break strips the handlers."""
import asyncio,sys,json
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
D=json.load(open('qa/lingo_data.json')); ALL=[(t,d) for t,d in D['gen']]+[(t,d) for t,d,_ in D['auc']]
def K(t): return t[0].lower() if t[0].isalpha() else '#'
def expect(letter,q): return [t for t,d in ALL if (not letter or K(t)==letter) and (not q or q in (t+' '+d).lower())]
LIT={'reserve':('.rv','borderTopColor'),'vendor':('.vb','backgroundColor'),'passed':('.zl','backgroundColor'),'market':('.zh','backgroundColor'),'inc':('.inc','borderTopColor'),'hammer':('.hm','backgroundColor')}
async def main():
    bad=0;n=0
    def chk(ok,msg):
        nonlocal bad,n; n+=1
        if not ok: bad+=1; print('FAIL',msg)
    async with async_playwright() as p:
        b=await p.chromium.launch()
        async def top(pg,sid,frac=None,off=0):
            if frac is None: await pg.evaluate("([s,o])=>scrollTo(0,document.getElementById(s).offsetTop+o)",[sid,off])
            else: await pg.evaluate("([s,f])=>{const e=document.getElementById(s);scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*f)}",[sid,frac])
        # ---------- HAMMER ----------
        pg=await b.new_page(viewport=dict(width=1440,height=900)); await pg.goto(URL); await pg.wait_for_timeout(1300)
        if BRK: await pg.evaluate("(()=>{document.querySelectorAll('.bbtn,.laz button,.lt dt button,#lq').forEach(b=>b.replaceWith(b.cloneNode(true)));window.__brk=1})()")
        H="()=>({hits:window.__pulse.hits,cls:document.querySelector('#aftermath .pin').classList.contains('is-hit'),op:parseFloat(document.getElementById('pl2').style.opacity||0),kick:window.__pulse.kick})"
        await top(pg,'types',0.5); await pg.wait_for_timeout(500); h0=await pg.evaluate(H)
        await top(pg,'aftermath',off=4); await pg.wait_for_timeout(250); h1=await pg.evaluate(H)
        chk(h1['hits']==h0['hits']+1 and h1['cls'] and h1['op']>0.3,f'hammer fires once on entry {h0} {h1}')
        await pg.wait_for_timeout(2500); h2=await pg.evaluate(H); chk(h2['hits']==h1['hits'] and h2['op']==0 and h2['kick']==0,f'hammer settles {h2}')
        for f in (0.3,0.6,0.9,0.2):
            await top(pg,'aftermath',f); await pg.wait_for_timeout(250)
        h3=await pg.evaluate(H); chk(h3['hits']==h1['hits'],f'no hit while inside the chapter {h3}')
        await top(pg,'types',0.5); await pg.wait_for_timeout(400); await top(pg,'aftermath',off=4); await pg.wait_for_timeout(250); h4=await pg.evaluate(H)
        chk(h4['hits']==h1['hits']+1,f're-entry fires once more {h4}')
        await pg.goto(URL); await pg.wait_for_timeout(1200); await top(pg,'survival',0.5); await pg.wait_for_timeout(300); await top(pg,'aftermath',0.9); await pg.wait_for_timeout(300); h5=await pg.evaluate(H)
        chk(h5['hits']==0 and not h5['cls'],f'skipping past then entering from below does not fire {h5}')
        await pg.goto(URL); await pg.wait_for_timeout(1200); await top(pg,'aftermath',0.5); await pg.wait_for_timeout(300); h6=await pg.evaluate(H)
        chk(h6['hits']==0 and not h6['cls'],f'landing mid-chapter does not fire {h6}')
        await pg.close()
        ctx=await b.new_context(viewport=dict(width=1440,height=900),reduced_motion='reduce'); pg=await ctx.new_page(); await pg.goto(URL); await pg.wait_for_timeout(1200)
        await top(pg,'types',0.5); await pg.wait_for_timeout(300); await top(pg,'aftermath',off=4); await pg.wait_for_timeout(300); h=await pg.evaluate(H)
        chk(h['hits']==1 and not h['cls'] and h['op']==0,f'reduced motion hammer {h}')
        # reduced motion breathe
        await top(pg,'survival',3.5/8); await pg.wait_for_timeout(700); await pg.click('#survival .bbtn'); await pg.wait_for_timeout(1500)
        r1=await pg.evaluate("(()=>{const B=document.querySelector('.beat.brth');return [B.dataset.phase,document.querySelector('.bdisc').style.getPropertyValue('--bs'),document.querySelector('.bbtn').getAttribute('aria-pressed')]})()")
        await pg.wait_for_timeout(3600); r2=await pg.evaluate("document.querySelector('.beat.brth').dataset.phase")
        chk(r1==['in','','true'] and r2=='out',f'reduced motion breathe {r1} {r2}'); await ctx.close()
        # ---------- BREATHE ----------
        BS="""()=>{const B=document.querySelector('.beat.brth');const btn=B.querySelector('.bbtn');const s=document.getElementById('survival');
          return {pressed:btn.getAttribute('aria-pressed'),phase:B.dataset.phase||'',bs:parseFloat(B.querySelector('.bdisc').style.getPropertyValue('--bs')||0),cin:getComputedStyle(B.querySelector('.bin')).color,cout:getComputedStyle(B.querySelector('.bout')).color,
           shown:window.__pulse.shown,rest:window.__pulse.bpmAt(scrollY+innerHeight*.5),on:B.classList.contains('is-on')}}"""
        BUT='rgb(248, 223, 124)'
        pg=await b.new_page(viewport=dict(width=1440,height=900)); await pg.goto(URL); await pg.wait_for_timeout(1200)
        if BRK: await pg.evaluate("document.querySelectorAll('.bbtn').forEach(b=>b.replaceWith(b.cloneNode(true)))")
        await top(pg,'survival',3.5/8); await pg.wait_for_timeout(1500); s0=await pg.evaluate(BS)
        chk(s0['on'] and s0['pressed']=='false' and s0['phase']=='' and s0['bs']==0 and s0['cin']!=BUT,f'breathe off by default {s0}')
        await pg.click('#survival .bbtn'); await pg.wait_for_timeout(1000); a=await pg.evaluate(BS); await pg.wait_for_timeout(2000); c=await pg.evaluate(BS)
        chk(a['pressed']=='true' and a['phase']=='in' and a['cin']==BUT and a['cout']!=BUT and c['phase']=='in' and c['bs']>a['bs']>0.62,f'in-breath grows {a} {c}')
        await pg.wait_for_timeout(2200); d=await pg.evaluate(BS); await pg.wait_for_timeout(2200); e=await pg.evaluate(BS)
        chk(d['phase']=='out' and d['cout']==BUT and d['cin']!=BUT and e['phase']=='out' and e['bs']<d['bs'],f'out-breath shrinks {d} {e}')
        chk(e['shown']<=e['rest']-2,f"pulse eases down while breathing: shown {round(e['shown'],1)} rest {round(e['rest'],1)}")
        await pg.click('#survival .bbtn'); await pg.wait_for_timeout(300); f=await pg.evaluate(BS); chk(f['pressed']=='false' and f['phase']=='' and f['bs']==0 and f['cout']!=BUT,f'click stops {f}')
        await pg.focus('#survival .bbtn'); await pg.keyboard.press('Space'); await pg.wait_for_timeout(400); g=await pg.evaluate(BS); chk(g['pressed']=='true' and g['phase']=='in',f'Space starts {g}')
        await top(pg,'survival',4.5/8); await pg.wait_for_timeout(600); g2=await pg.evaluate(BS); chk(g2['pressed']=='false' and g2['phase']=='' and not g2['on'],f'leaving the beat stops it {g2}')
        await pg.close()
        RING="""()=>{const s=document.getElementById('survival');const B=s.querySelector('.beat.brth');const r=B.querySelector('.bring').getBoundingClientRect();const runs=[];const w=document.createTreeWalker(B,NodeFilter.SHOW_TEXT);let n;
          while(n=w.nextNode()){if(!n.textContent.trim()||n.parentElement.closest('.bring'))continue;const g=document.createRange();g.selectNodeContents(n);for(const q of g.getClientRects())if(q.width>1)runs.push([q.left,q.top,q.right,q.bottom])}
          const lb=B.querySelector('.bbtn');const g=document.createRange();g.selectNodeContents(lb);const lr=g.getBoundingClientRect();
          return {r:[r.left,r.top,r.right,r.bottom],runs,foot:s.querySelector('.mfoot').getBoundingClientRect().top,pad:parseFloat(getComputedStyle(s.querySelector('.pin')).paddingLeft),vw:innerWidth,on:B.classList.contains('is-on'),label:[lr.left,lr.top,lr.right,lr.bottom]}}"""
        for w,h in ((1920,1080),(1440,900),(1280,720),(1024,768),(768,1024),(390,844),(360,740),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1100); await top(pg,'survival',3.5/8); await pg.wait_for_timeout(1300)
            r=await pg.evaluate(RING); l,t,rt,bt=r['r']; iss=[]
            if not r['on']: iss.append('beat not active')
            if l<r['pad']-1 or rt>r['vw']-r['pad']+1: iss.append(f'outside pad {round(l)}..{round(rt)}')
            if t<60: iss.append(f'under header {round(t)}')
            if bt>r['foot']-4: iss.append(f'into foot row {round(bt)} foot {round(r["foot"])}')
            if rt-l<96: iss.append(f'ring under 96px {round(rt-l)}')
            for x in r['runs']:
                if min(rt,x[2])-max(l,x[0])>1 and min(bt,x[3])-max(t,x[1])>1: iss.append('ring touches text')
            lb=r['label']
            if not (lb[0]>=l and lb[2]<=rt and lb[1]>=t and lb[3]<=bt): iss.append('label outside ring')
            chk(not iss,f'{w} ring {iss[:3]} {[round(v) for v in r["r"]]}'); print(f'{w}x{h}: ring {round(rt-l)}px, gap to foot row {round(r["foot"]-bt)}px'); await pg.close()
        # ---------- LOOKUP + LADDER ----------
        ST="""()=>{const L=document.getElementById('lingo');return {shown:[...L.querySelectorAll('.lt')].filter(c=>!c.hidden).map(c=>c.querySelector('dt').textContent),count:L.querySelector('.lcount').textContent,none:!L.querySelector('.lnone').hidden,
          gen:!document.getElementById('lgen').hidden,auc:!document.getElementById('lauc').hidden,pressed:[...L.querySelectorAll('.laz button')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.k),total:L.querySelectorAll('.lt').length}}"""
        pg=await b.new_page(viewport=dict(width=1440,height=900)); await pg.goto(URL); await pg.wait_for_timeout(1200)
        if BRK: await pg.evaluate("document.querySelectorAll('.laz button,.lt dt button,#lq').forEach(b=>b.replaceWith(b.cloneNode(true)))")
        await top(pg,'lingo',off=0); await pg.wait_for_timeout(500)
        s=await pg.evaluate(ST); chk(s['total']==40 and s['shown']==[t for t,_ in ALL] and s['count']=='40 / 40' and not s['none'] and s['pressed']==[''],f'lookup start {s["count"]} {len(s["shown"])} {s["pressed"]}')
        name=await pg.evaluate("document.getElementById('lq').getAttribute('aria-label')"); chk(bool(name),'search has a name')
        for q in ('gazump','deposit','reserve','COOLING','settlement','0.25%','zzz'):
            await pg.fill('#lq',q); await pg.wait_for_timeout(150); s=await pg.evaluate(ST); ex=expect('',q.lower())
            chk(s['shown']==ex and s['count']==f'{len(ex)} / 40' and s['none']==(len(ex)==0) and (len(ex)>0 or (not s['gen'] and not s['auc'])),f'search {q!r}: got {len(s["shown"])} want {len(ex)} count {s["count"]} none {s["none"]}')
        await pg.fill('#lq',''); await pg.wait_for_timeout(150)
        for k in D['letters']:
            await pg.click(f'#lingo .laz button[data-k="{k}"]'); await pg.wait_for_timeout(120); s=await pg.evaluate(ST); ex=expect(k,'')
            chk(s['shown']==ex and len(ex)>0 and s['count']==f'{len(ex)} / 40' and s['pressed']==[k],f'letter {k}: got {s["shown"]} want {ex}')
        await pg.click('#lingo .laz button[data-k="s"]'); await pg.fill('#lq','period'); await pg.wait_for_timeout(150); s=await pg.evaluate(ST)
        chk(s['shown']==expect('s','period')==['Settlement period'],f'letter + search {s["shown"]}')
        await pg.fill('#lq',''); await pg.click('#lingo .laz button[data-k="s"]'); await pg.wait_for_timeout(150); s=await pg.evaluate(ST); chk(len(s['shown'])==40 and s['pressed']==[''],f'tap again clears the letter {len(s["shown"])}')
        await pg.click('#lingo .laz button[data-k="p"]'); await pg.click('#lingo .laz button[data-k=""]'); await pg.wait_for_timeout(150); s=await pg.evaluate(ST); chk(len(s['shown'])==40 and s['pressed']==[''],'All restores 40')
        LD="""()=>{const L=document.querySelector('#lingo .ladder');const o={lit:L.dataset.lit,pressed:[...document.querySelectorAll('#lauc .lt dt button')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.lit)};
          for(const [k,sel,prop] of %s){o[k]=getComputedStyle(L.querySelector(sel))[prop]}return o}""" % json.dumps([[k,v[0],v[1]] for k,v in LIT.items()])
        keys=[l for _,_,l in D['auc'] if l]; chk(keys==list(LIT.keys()),f'six ladder terms {keys}')
        base=await pg.evaluate(LD); chk(base['lit']=='' and base['pressed']==[] and all('248, 223, 124' not in base[k] or base[k].endswith(', 0)') for k in LIT),f'ladder unlit by default {base}')
        for i,k in enumerate(keys):
            sel=f'#lauc .lt dt button[data-lit="{k}"]'
            if i%2: await pg.focus(sel); await pg.keyboard.press('Enter')
            else: await pg.click(sel)
            await pg.wait_for_timeout(150); r=await pg.evaluate(LD)
            others=[x for x in keys if x!=k and r[x]!=base[x]]
            chk(r['lit']==k and r['pressed']==[k] and '248, 223, 124' in r[k] and r[k]!=base[k] and not others,f'ladder {k}: lit {r["lit"]} pressed {r["pressed"]} colour {r[k]} others changed {others}')
        await pg.click(f'#lauc .lt dt button[data-lit="{keys[-1]}"]'); await pg.wait_for_timeout(150); r=await pg.evaluate(LD); chk(r['lit']=='' and r['pressed']==[],f'pressing again clears the ladder {r["lit"]}')
        await pg.close()
        LAY="""()=>{const L=document.getElementById('lingo');const pad=parseFloat(getComputedStyle(L).paddingLeft);const vis=[...L.querySelectorAll('.lt')].filter(c=>!c.hidden);const bar=L.querySelector('.lbar').getBoundingClientRect();
          const boxes=vis.map(c=>{const r=c.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]});let out=0,ov=0;
          vis.forEach(c=>{const w=document.createTreeWalker(c,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.textContent.trim())continue;const g=document.createRange();g.selectNodeContents(n);for(const q of g.getClientRects())if(q.width>1&&(q.left<pad-1||q.right>innerWidth-pad+1))out++}});
          for(let i=0;i<boxes.length;i++)for(let j=i+1;j<boxes.length;j++){const a=boxes[i],b=boxes[j];if(Math.min(a[2],b[2])-Math.max(a[0],b[0])>1&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>1)ov++}
          const lad=L.querySelector('.ladder').getBoundingClientRect();const lab=L.querySelector('.ladder small').getBoundingClientRect();const az=[...L.querySelectorAll('.laz button')].map(b=>b.getBoundingClientRect());
          const lg=document.createRange();lg.selectNodeContents(L.querySelector('.ladder small'));const li=lg.getBoundingClientRect();
          return {lab:[li.left,li.right],cardsLeft:L.querySelector('.lsplit .lgrid').getBoundingClientRect().left,sw:document.documentElement.scrollWidth,vw:innerWidth,vh:innerHeight,out,ov,n:vis.length,barTop:bar.top,barH:bar.height,lad:[lad.left,lad.top,lad.right,lad.bottom],labBottom:lab.bottom,pad,minBtn:Math.min(...az.map(r=>Math.min(r.width,r.height)))}}"""
        for w,h in ((1440,900),(1024,768),(768,1024),(390,844),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1100); res=[]
            for f in (0.0,0.3,0.6,0.85,1.0):
                await top(pg,'lingo',f); await pg.wait_for_timeout(350); res.append(await pg.evaluate(LAY))
            r0=res[0]; chk(all(x['sw']<=x['vw'] for x in res) and all(x['out']==0 and x['ov']==0 and x['n']==40 for x in res),f'{w} lookup layout: sideways {max(x["sw"]-x["vw"] for x in res)} outside pad {max(x["out"] for x in res)} overlaps {max(x["ov"] for x in res)}')
            chk(all(abs(x['barTop']-50)<=1 for x in res[1:4]) and r0['barH']<=0.45*h and r0['minBtn']>=40,f'{w} bar: tops {[round(x["barTop"]) for x in res]} height {round(r0["barH"])} smallest button {round(r0["minBtn"])}')
            await pg.evaluate("document.querySelector('#lauc .lt dt button[data-lit=hammer]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(400); x=await pg.evaluate(LAY)
            chk(x['lab'][0]>=0 and x['lab'][1]<=x['cardsLeft']-2,f'{w} ladder label ink {[round(v) for v in x["lab"]]} must end before the terms at {round(x["cardsLeft"])}')
            chk(x['lad'][1]>=x['barTop']+x['barH']-1 and x['labBottom']<=x['vh']-46 and x['lad'][0]>=x['pad']-1,f'{w} ladder in view at the Hammer falls term: top {round(x["lad"][1])} bar bottom {round(x["barTop"]+x["barH"])} label bottom {round(x["labBottom"])} of {x["vh"]}')
            bk=await pg.evaluate("(()=>{scrollTo(0,document.getElementById('lingo').offsetTop+300);return new Promise(r=>setTimeout(()=>r([document.getElementById('pulse').classList.contains('is-backed'),document.getElementById('chapname').textContent]),300))})()")
            chk(bk[0] and bk[1]=='Jargon',f'{w} pulse backed and chapter name in the lookup {bk}')
            print(f'{w}x{h}: lookup 40 terms, bar {round(r0["barH"])}px, ladder {round(x["lad"][2]-x["lad"][0])}x{round(x["lad"][3]-x["lad"][1])}'); await pg.close()
        await b.close()
    print('TOY CHECKS',n,'ISSUES',bad)
asyncio.run(main())
