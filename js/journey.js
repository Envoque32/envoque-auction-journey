/* ÈNVOQUE AUCTION GUIDE: THE JOURNEY (scroll engine)
   Pinned-beat routine carried from the Seller journey. New here: the pulse (one thin line whose BPM follows the chapter). */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

  /* ---------- chapter rail ---------- */
  const secs = $$("main > section[data-name]");
  const rail = $(".rail");
  rail.innerHTML = secs.map(s => `<a href="#${s.id}" aria-label="${s.dataset.title}"><span>${s.dataset.name}</span></a>`).join("");
  const railA = $$("a", rail);

  /* ---------- intro: reveal and pointer parallax ---------- */
  const intro = $("#intro");
  addEventListener("load", () => setTimeout(() => intro.classList.add("go"), 150));
  setTimeout(() => intro.classList.add("go"), 900);
  if (!reduce && matchMedia("(pointer:fine)").matches) {
    let tx = 0, ty = 0, cx = 0, cy = 0;
    intro.addEventListener("pointermove", e => {
      const r = intro.getBoundingClientRect();
      tx = ((e.clientX - r.left) / r.width - .5) * -34; ty = ((e.clientY - r.top) / r.height - .5) * -24;
    });
    (function loop() { cx += (tx - cx) * .06; cy += (ty - cy) * .06; intro.style.setProperty("--mx", cx.toFixed(1) + "px"); intro.style.setProperty("--my", cy.toFixed(1) + "px"); requestAnimationFrame(loop); })();
  }

  /* ---------- the pulse ----------
     bpmFor(): the chapter's resting BPM (data-bpm on each section) eased toward by scroll position. The hammer chapter sets data-spike.
     Pure functions below (waveform, bpmAt) are exposed on window.__pulse so the QA tools can test them without a screenshot. */
  const plEl = $("#pl"), pl2 = $("#pl2"), bpmEl = $("#bpm"), pulseBox = $("#pulse");
  const W = 600, H = 60, MID = 30;
  /* one heartbeat cycle as points (x 0..1 along a beat, y -1..1): flat, small p wave, sharp QRS, t wave, flat */
  const BEAT = [[0, 0], [.10, 0], [.16, -.12], [.22, 0], [.30, 0], [.34, .18], [.38, -.95], [.43, .9], [.47, -.22], [.52, 0], [.64, 0], [.72, -.28], [.80, 0], [1, 0]];
  function waveform(bpm, phase, amp) {
    /* a fixed time window of 3 seconds is drawn across W units; beats in the window = bpm * 3 / 60 */
    const beats = bpm * 3 / 60, pts = [];
    const n = Math.ceil(beats) + 2;
    for (let b = -1; b < n; b++) {
      for (const [bx, by] of BEAT) {
        const x = ((b + bx) / beats) * W - (phase % 1) * (W / beats);
        if (x < -20 || x > W + 20) continue;
        pts.push([x, MID + by * amp * (H / 2 - 4)]);
      }
    }
    pts.sort((a, b) => a[0] - b[0]);
    return pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
  }
  function bpmAt(y) {
    /* ease between the resting BPMs of neighbouring chapters by scroll position (midpoints of each chapter) */
    const pts = secs.map(s => { const t = s.offsetTop, h = s.offsetHeight; return { mid: t + h / 2, bpm: +s.dataset.bpm || 80 }; });
    if (y <= pts[0].mid) return pts[0].bpm;
    for (let i = 1; i < pts.length; i++) if (y <= pts[i].mid) { const a = pts[i - 1], b = pts[i]; const k = (y - a.mid) / (b.mid - a.mid); const e = k * k * (3 - 2 * k); return a.bpm + (b.bpm - a.bpm) * e; }
    return pts[pts.length - 1].bpm;
  }
  let bpmShown = 112, phase = 0, last = performance.now(), calm = false;
  function drawPulse(now) {
    const dt = Math.min(.1, (now - last) / 1000); last = now;
    const target = bpmAt(scrollY + innerHeight * .5);
    bpmShown += (target - bpmShown) * Math.min(1, dt * 3);
    if (!reduce) phase += dt * bpmShown / 60;               /* beats advanced this frame (bpm/60 beats per second) */
    plEl.setAttribute("d", waveform(bpmShown, reduce ? 0 : phase, 1));
    bpmEl.textContent = String(Math.round(bpmShown));
    if (!reduce) requestAnimationFrame(drawPulse);
  }
  window.__pulse = { waveform, bpmAt, get shown() { return bpmShown; } };
  if (reduce) { /* a still, calm line at the chapter's BPM, redrawn on scroll only */
    drawPulse(performance.now());
  } else requestAnimationFrame(drawPulse);

  /* ---------- pinned beat sections ---------- */
  const pinned = $$("section").filter(s => $(".pin .beat", s)).map(sec => {
    const beats = $$(".beat", sec), dots = $(".dots", sec), bg = $(".bgimg", sec);
    beats.forEach(() => dots.appendChild(document.createElement("i")));
    return { sec, beats, dotEls: $$("i", dots), bg, last: -1, trio: $$(".trio span", sec), trioLine: $$("#trio-line li", sec), lastTrio: -1,
      trioBeat: beats.findIndex(b => $(".trio", b)), rail: $(".prail, .fbar, .htabs", sec), ticks: $$(".prail li, .fbar li, .htabs li", sec), flips: beats.map(b => $(".mbtn", b)), lastFlip: "" };
  });
  /* which beats show the photographic backdrop */
  const BG = { meaning: [1, 3], welcome: [1, 4] };
  const bgSet = id => BG[id] || [];
  /* the ground colour per beat travels the print's value ramp: pink = hero word, night = quiet, wine = reading, rose = energy, wine2 = authority */
  const GROUND = {
    meaning: ["pinkdeep", "wine2", "night", "wine", "rose", "wine2"],
    welcome: ["pinkdeep", "wine", "rose", "wine2", "night", "pinkdeep"],
    different: ["wine2", "night", "rose", "wine"],
    expect: ["night", "wine2", "wine", "rose", "night"],
    tools: ["wine2", "night", "wine", "wine2", "rose", "wine", "wine2", "night", "pinkdeep"],
    myths: ["wine", "night", "wine2", "wine", "wine2", "night", "wine", "wine2", "night", "wine", "wine2", "night"],
    power: ["wine", "night", "wine2", "wine", "wine2", "night", "wine", "wine2", "night", "wine", "wine2"],
    types: ["wine2", "wine", "night", "wine2", "wine", "night", "wine2"],
    howtobuy: ["wine", "night", "wine2", "rose", "wine", "wine2", "night", "wine", "pinkdeep"],
    dealing: ["wine2", "wine", "night", "rose"],
    fundamentals: ["wine2", "night", "wine", "wine2", "rose", "wine", "wine2", "night"],
    process: ["wine", "wine2", "wine2", "wine2", "rose", "wine", "wine", "wine", "wine2", "wine2", "pinkdeep", "night"]
  };


  /* ---------- pro tip drawers (every chapter that carries one) ---------- */
  $$(".tipbtn").forEach(btn => {
    const body = document.getElementById(btn.getAttribute("aria-controls"));
    btn.addEventListener("click", () => { const open = btn.getAttribute("aria-expanded") !== "true"; btn.setAttribute("aria-expanded", open); body.hidden = !open; });
  });

  $$(".dots", $("#journey")).forEach(d => { for (let k = 0; k < 5; k++) d.appendChild(document.createElement("i")); });
  /* ---------- 5 journey path: five steps lit in turn, the point of light walks to the active step ---------- */
  const JS5 = $("#journey"), jItems = $$("#jpath li"), jLight = $("#jlight");
  const stepsOf = ul => $$("li", ul);
  function updatePath(prog) {
    const n = jItems.length, idx = Math.min(n - 1, Math.floor(prog * n * .999));
    jItems.forEach((li, k) => { li.classList.toggle("is-on", k === idx); li.classList.toggle("is-done", k < idx); });
    const pin = $(".jpin", JS5), pr = pin.getBoundingClientRect(), li = jItems[idx], lr = li.getBoundingClientRect();
    /* the light sits in the gutter just left of the active numeral, centred on it. It was pinned to the page's left pad, which put it over the heading. */
    const nr = $(".jn", li).getBoundingClientRect(), jr = $("#jpath").getBoundingClientRect();
    jLight.style.setProperty("--jtop", (nr.top + nr.height / 2 - 8 - pr.top).toFixed(1) + "px");
    jLight.style.setProperty("--jleft", (jr.left - pr.left - 30).toFixed(1) + "px");
    JS5.dataset.step = idx + 1;
    const dots = $$(".dots i", JS5); dots.forEach((d, k) => d.classList.toggle("is-on", k === idx));
  }

  /* ---------- button strip: tapping a number scrolls to that beat (scroll position stays the single source of truth) ---------- */
  $$(".htabs").forEach(strip => { const sec = strip.closest("section"), off = +strip.dataset.off || 1, n = $$(".beat", sec).length;
    $$("button", strip).forEach((btn, k) => btn.addEventListener("click", () => scrollTo({ top: sec.offsetTop + (sec.offsetHeight - innerHeight) * ((k + off + .5) / n), behavior: reduce ? "auto" : "smooth" }))); });
  /* ---------- card deck: one card open at a time ---------- */
  $$(".deck").forEach(deck => { const btns = $$(".dbtn", deck);
    btns.forEach(btn => btn.addEventListener("click", () => btns.forEach(b => { const open = b === btn; b.setAttribute("aria-expanded", open); document.getElementById(b.getAttribute("aria-controls")).hidden = !open; }))); });

  /* ---------- flip cards (myths): tap, Enter or Space flips a card ---------- */
  function setFlip(btn, open) { btn.setAttribute("aria-expanded", open); document.getElementById(btn.getAttribute("aria-controls")).hidden = !open; }
  $$(".mbtn").forEach(btn => btn.addEventListener("click", () => setFlip(btn, btn.getAttribute("aria-expanded") !== "true")));
  /* ---------- checklist: tick the seven boxes, the ring fills. Nothing is stored or sent. ---------- */
  $$(".beat.cl").forEach(cl => { const boxes = $$("input[type=checkbox]", cl), ring = $(".ring", cl), num = $(".ring b", cl);
    const upd = () => { const k = boxes.filter(b => b.checked).length; ring.style.setProperty("--k", (k / boxes.length).toFixed(4)); num.textContent = k; cl.classList.toggle("is-full", k === boxes.length); cl.dataset.done = k; };
    boxes.forEach(b => b.addEventListener("change", upd)); upd(); });

  /* ---------- scroll loop ---------- */
  let ticking = false;
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  function frame() {
    ticking = false;
    const vh = innerHeight, y = scrollY, H2 = document.documentElement.scrollHeight - vh;
    document.documentElement.style.setProperty("--sp", H2 > 0 ? (y / H2).toFixed(4) : 0);
    pulseBox.classList.toggle("is-on", y > 40);

    pinned.forEach(p => {
      const r = p.sec.getBoundingClientRect();
      if (!(r.top < vh && r.bottom > 0)) return;
      const prog = clamp(-r.top / (r.height - vh));
      const n = p.beats.length;
      const i = Math.min(n - 1, Math.floor(prog * n));
      if (i !== p.last) {
        p.last = i;
        p.beats.forEach((b, k) => b.classList.toggle("is-on", k === i));
        p.dotEls.forEach((d, k) => d.classList.toggle("is-on", k === i));
        if (p.bg) p.bg.style.opacity = bgSet(p.sec.id).includes(i) ? 1 : 0;
        const g = (GROUND[p.sec.id] || [])[i]; if (g) $(".pin", p.sec).dataset.g = g;
        /* a rail of stops (process): beat 0 is the title, beats 1..n are stops, anything after is past the last stop */
        if (p.rail) { const n2 = p.ticks.length, st = i - (+p.rail.dataset.off || 1); p.rail.classList.toggle("is-show", st >= 0);
          p.ticks.forEach((t, k) => { t.classList.toggle("is-here", k === st); t.classList.toggle("is-done", k < st); });
          p.rail.style.setProperty("--pm", clamp(st / (n2 - 1)).toFixed(4)); p.sec.dataset.stop = st >= 0 && st < n2 ? st + 1 : 0; }
      }
      /* flip cards: passing the middle of a card's beat flips it (edge-triggered, so a tap still wins until the next crossing) */
      { const fb = p.flips[i]; if (fb) { const half = (prog * n - i) >= .45, key = i + ":" + half; if (key !== p.lastFlip) { p.lastFlip = key; setFlip(fb, half); } } }
      if (p.trio.length && i === p.trioBeat) {
        const local = clamp((prog * n - i));
        const lit = Math.min(3, Math.floor(local * 3.6));
        if (lit !== p.lastTrio) {
          p.lastTrio = lit;
          p.trio.forEach((s, k) => s.classList.toggle("is-lit", k < lit));
          p.trioLine.forEach((li, k) => { li.hidden = k !== lit - 1; });
        }
      }
    });

    { const r = JS5.getBoundingClientRect(); if (r.top < vh && r.bottom > 0) updatePath(clamp(-r.top / (r.height - vh))); }
    let cur = 0;
    secs.forEach((s, k) => { const r = s.getBoundingClientRect(); if (r.top <= vh * .5) cur = k; });
    railA.forEach((a, k) => a.classList.toggle("is-on", k === cur));
    $("#chapname").textContent = secs[cur].dataset.name;
    const cr = secs[cur].getBoundingClientRect();
    $(".chapnow b i").style.setProperty("--p", clamp(-cr.top / Math.max(1, cr.height - vh)).toFixed(3));
    if (reduce) drawPulse(performance.now());
  }
  addEventListener("scroll", req, { passive: true });
  addEventListener("resize", req);
  addEventListener("load", req);
  req();
})();
