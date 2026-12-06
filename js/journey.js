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
      trioBeat: beats.findIndex(b => $(".trio", b)) };
  });
  /* which beats show the photographic backdrop */
  const BG = { meaning: [1, 3], welcome: [1, 4] };
  const bgSet = id => BG[id] || [];
  /* the ground colour per beat travels the print's value ramp: pink = hero word, night = quiet, wine = reading, rose = energy, wine2 = authority */
  const GROUND = {
    meaning: ["pinkdeep", "wine2", "night", "wine", "rose", "wine2"],
    welcome: ["pinkdeep", "wine", "rose", "wine2", "night", "pinkdeep"],
    different: ["wine2", "night", "rose", "wine"],
    expect: ["night", "wine2", "wine", "rose", "night"]
  };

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
      }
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
