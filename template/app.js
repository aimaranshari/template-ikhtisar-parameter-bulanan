/* Template animasi "Ikhtisar Parameter Iklim".
 * Semua isi (angka, lokasi, teks) berasal dari window.__DATA__ (lihat core.py).
 * Animasi murni fungsi waktu: window.renderAt(t) -> sehingga bisa dirender frame demi frame.
 */
(function () {
 function main() {
  const D = window.__DATA__;
  const $ = (s) => document.querySelector(s);
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const E = {
    lin: (t) => t,
    out: (t) => 1 - Math.pow(1 - t, 3),
    out5: (t) => 1 - Math.pow(1 - t, 5),
    in: (t) => t * t * t,
    io: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    back: (t) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
  };
  // progres 0..1 antara a dan b
  const seg = (t, a, b, e = E.out) => e(clamp((t - a) / (b - a)));
  // jendela masuk-keluar: 1 di tengah
  const win = (t, a, b, fi = 0.5, fo = 0.5) => Math.min(seg(t, a, a + fi, E.out), 1 - seg(t, b - fo, b, E.io));
  function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  function show(el, o) {
    if (o <= 0.002) { if (el.style.display !== 'none') el.style.display = 'none'; return false; }
    if (el.style.display === 'none') el.style.display = '';
    el.style.opacity = o > 1 ? 1 : o;
    return true;
  }
  function fit(el, maxW, minPx = 20) {
    const w0 = el.style.width, d0 = el.style.display; el.style.width = 'auto'; el.style.display = 'inline-block';
    let fs = parseFloat(getComputedStyle(el).fontSize);
    while (el.offsetWidth > maxW && fs > minPx) { fs -= 2; el.style.fontSize = fs + 'px'; }
    el.style.width = w0; el.style.display = d0;
  }
  const SHORT_M = { Januari: 'Jan', Februari: 'Feb', Maret: 'Mar', April: 'Apr', Mei: 'Mei', Juni: 'Jun', Juli: 'Jul', Agustus: 'Agu', September: 'Sep', Oktober: 'Okt', November: 'Nov', Desember: 'Des' };
  const shortDate = (s) => s.replace(/[A-Za-z]+/g, (m) => SHORT_M[m] || m);
  const fmt = (v, dec) => v.toFixed(dec);

  // ------------------------------------------------------------------ jadwal
  const du = Object.assign({ intro: 2.5, title: 3.3, info: 4.0, titik: 7.0, param: 7.8, rang: 8.5, outro: 8.2 }, D.durasi || {});
  if (!D.infografis) du.info = 0;
  const S = {}; let acc = 0;
  const add = (k, d) => { S[k] = [acc, acc + d]; acc += d; };
  add('intro', du.intro); add('title', du.title); add('info', du.info); add('titik', du.titik);
  S.p = []; for (let i = 0; i < D.params.length; i++) { S.p.push([acc, acc + du.param]); acc += du.param; }
  add('rang', du.rang); add('outro', du.outro);
  const TOTAL = acc;
  window.__TOTAL__ = TOTAL; window.__SCHEDULE__ = S;

  const MAP = D.map, W = MAP.w, H = MAP.h, PAD = MAP.pad;
  const P = D.params;

  // ------------------------------------------------------------------ latar
  const rd = rng(7);
  const dotsEl = $('#dots'); const dots = [];
  for (let i = 0; i < 70; i++) {
    const d = document.createElement('i'); const sz = 2 + rd() * 5;
    Object.assign(d.style, { left: rd() * 1080 + 'px', top: rd() * 1920 + 'px', width: sz + 'px', height: sz + 'px' });
    dotsEl.appendChild(d); dots.push({ el: d, ph: rd() * 6.28, sp: 0.4 + rd() * 1.2, base: 0.15 + rd() * 0.5, vy: 6 + rd() * 14, y0: parseFloat(d.style.top) });
  }
  $('#mapimg').src = MAP.url; $('#mapimg').style.left = -PAD + 'px'; $('#mapimg').style.top = -PAD + 'px';
  $('#mapimg').style.width = (W + 2 * PAD) + 'px'; $('#mapimg').style.height = (H + 2 * PAD) + 'px';
  $('#logoBig').src = D.assets.logo; $('#logoSmall').src = D.assets.logo; $('#oLogo').src = D.assets.logo;
  if (D.infografis) $('#iImg').src = D.infografis;

  // efek per parameter
  const fxEls = { rain: $('#rain'), bubbles: $('#bubbles'), winds: $('#winds'), snow: $('#snow') };
  const rr = rng(21);
  const rain = [], bub = [], wnd = [], snow = [];
  for (let i = 0; i < 46; i++) { const e = document.createElement('i'); fxEls.rain.appendChild(e); rain.push({ el: e, x: rr() * 1300 - 100, off: rr(), sp: 1100 + rr() * 900, h: 90 + rr() * 110, o: 0.25 + rr() * 0.5 }); e.style.height = rain[i].h + 'px'; e.style.transform = 'rotate(14deg)'; }
  for (let i = 0; i < 20; i++) { const e = document.createElement('i'); const s = 24 + rr() * 70; e.style.width = e.style.height = s + 'px'; fxEls.bubbles.appendChild(e); bub.push({ el: e, x: rr() * 1000 + 40, off: rr(), sp: 90 + rr() * 140, w: rr() * 6, s }); }
  for (let i = 0; i < 16; i++) { const e = document.createElement('i'); const w = 240 + rr() * 380; e.style.width = w + 'px'; fxEls.winds.appendChild(e); wnd.push({ el: e, y: 260 + rr() * 1200, off: rr(), sp: 500 + rr() * 700, w, a: 8 + rr() * 22, ph: rr() * 6 }); }
  for (let i = 0; i < 40; i++) { const e = document.createElement('i'); const s = 4 + rr() * 8; e.style.width = e.style.height = s + 'px'; fxEls.snow.appendChild(e); snow.push({ el: e, x: rr() * 1100, off: rr(), sp: 40 + rr() * 90, w: rr() * 6 }); }

  // ------------------------------------------------------------------ header / footer / teks tetap
  $('#hBalai').textContent = D.balai; $('#hTim').textContent = D.tim;
  $('#f1').textContent = D.footer[0]; $('#f2').textContent = D.footer[1]; $('#f3').textContent = D.footer[2];
  $('#tWil').textContent = D.wilayah; $('#tBlnTxt').textContent = D.periode.bulan + ' ' + D.periode.tahun;
  $('#iSub').textContent = D.wilayah_judul + ' · ' + D.periode.bulan + ' ' + D.periode.tahun;
  $('#kSub').textContent = 'Parameter iklim ekstrem · ' + D.periode.bulan_judul + ' ' + D.periode.tahun;
  $('#kCap1').textContent = D.tagline_peta[0]; $('#kCap2').textContent = D.tagline_peta[1];
  $('#rSub').textContent = 'IKTHISAR PARAMETER IKLIM · ' + D.wilayah_judul;
  $('#rSrc').innerHTML = D.sumber.map((x) => '<div>' + x + '</div>').join('');
  $('#o1').textContent = D.penutup.baris1; $('#o2').textContent = D.penutup.baris2; $('#o3').textContent = D.penutup.baris3;
  $('#oInfo').textContent = D.penutup.info; $('#oSrc').innerHTML = D.sumber.map((x) => '<div>' + x + '</div>').join('');
  const globe = '<svg viewBox="0 0 24 24" fill="none" stroke="#14225f" stroke-width="2"><circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4" ry="9.5"/><path d="M2.5 12h19"/></svg>';
  const insta = '<svg viewBox="0 0 24 24" fill="none" stroke="#14225f" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5.5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.2" cy="6.8" r="1.2" fill="#14225f"/></svg>';
  $('#oWeb').innerHTML = globe + D.penutup.web; $('#oSos').innerHTML = insta + D.penutup.sosmed;
  ['#o1', '#o2', '#o3'].forEach((id) => fit($(id), 940, 50));
  ['#oWeb', '#oSos'].forEach((id) => { const e = $(id); e.style.left = ((1080 - e.offsetWidth) / 2) + 'px'; });
  ['#kCap1', '#kCap2'].forEach((id) => fit($(id), 980, 40));
  fit($('#kTitle'), 1000, 50);

  // ------------------------------------------------------------------ kartu & caption per parameter
  const cardsEl = $('#cards'), capsEl = $('#captions'), pinsEl = $('#pins'), rowsEl = $('#rRows'), progEl = $('#progress');
  const pinSVG = (c) => '<svg viewBox="0 0 60 80"><path d="M30 78C30 78 4 48 4 28a26 26 0 1 1 52 0c0 20-26 50-26 50z" fill="' + c + '" stroke="#fff" stroke-width="4"/><circle cx="30" cy="28" r="14" fill="#fff"/></svg>';
  const cards = [], caps = [], rows = [], segs_ = [];
  P.forEach((p, i) => {
    const c = document.createElement('div'); c.className = 'card'; c.style.borderColor = p.warna.border; c.style.setProperty('--glow', p.warna.border + '55');
    c.innerHTML = '<img class="ico" src="' + p.ikon + '"><div class="ttl">' + p.judul.join('<br>') + '</div><div class="rule"></div>' +
      '<div class="val" style="color:' + p.warna.angka + '"><span class="n">0</span><small>' + p.unit + '</small></div>' +
      '<div class="bar"><b style="background:linear-gradient(90deg,' + p.warna.border + '66,' + p.warna.angka + ')"></b><i style="background:' + p.warna.angka + '"></i></div>' +
      '<div class="sc" style="left:34px">' + p.skala_label[0] + '</div><div class="sc" style="right:56px">' + p.skala_label[1] + '</div>' +
      '<div class="tgl">' + p.tanggal + '</div><div class="lok">' + p.lokasi + '</div>';
    cardsEl.appendChild(c); fit(c.querySelector('.lok'), 800, 18); fit(c.querySelector('.tgl'), 800, 18);
    cards.push({ el: c, n: c.querySelector('.n'), bar: c.querySelector('.bar b'), dot: c.querySelector('.bar i') });

    const cp = document.createElement('div'); cp.className = 'cap';
    cp.innerHTML = '<div class="cap1">' + p.caption[0] + '</div><div class="cap2" style="color:' + p.warna.aksen + '">' + p.caption[1] + '</div>';
    capsEl.appendChild(cp); fit(cp.querySelector('.cap1'), 1000, 40); fit(cp.querySelector('.cap2'), 1000, 40);
    caps.push({ el: cp, c1: cp.querySelector('.cap1'), c2: cp.querySelector('.cap2') });

    const r = document.createElement('div'); r.className = 'row'; r.style.borderColor = p.warna.border; r.style.top = (i * 214) + 'px';
    r.innerHTML = '<img src="' + p.ikon + '"><div class="a">' + p.judul.join(' ') + '</div><div class="b">' + p.lokasi.split(',')[0] + ' · ' + shortDate(p.tanggal) + '</div>' +
      '<div class="v" style="color:' + p.warna.angka + '">' + p.tampil + '<small>' + p.unit + '</small></div>';
    rowsEl.appendChild(r); fit(r.querySelector('.b'), 520, 16); fit(r.querySelector('.a'), 520, 22);
    rows.push(r);

    const s = document.createElement('i'); const b = document.createElement('b'); b.style.background = p.warna.aksen; s.appendChild(b); progEl.appendChild(s); segs_.push({ el: s, fill: b });
  });
  // pin aktif (adegan parameter)
  const pinA = document.createElement('div'); pinA.className = 'pin'; pinsEl.appendChild(pinA);
  const rip = document.createElement('div'); rip.className = 'ripple'; pinsEl.appendChild(rip);
  const chipA = document.createElement('div'); chipA.className = 'chip'; pinsEl.appendChild(chipA);
  // pin ikhtisar 5 titik
  const ov = P.map((p, i) => {
    const el = document.createElement('div'); el.className = 'pin';
    el.innerHTML = pinSVG(p.warna.border) + '<b>' + (i + 1) + '</b>'; el.querySelector('b').style.color = p.warna.border;
    pinsEl.appendChild(el);
    const chip = document.createElement('div'); chip.className = 'chip'; chip.textContent = p.pin.pendek; pinsEl.appendChild(chip);
    return { el, chip, w: 0 };
  });

  // ------------------------------------------------------------------ kamera
  const OVER = { cx: W * 0.5, cy: H * 0.52, k: 0.27, ay: 1010 };
  const segsCam = [];
  let cur = OVER;
  const goto = (t0, t1, to, dip = 0) => { segsCam.push({ t0, t1, from: cur, to, dip }); cur = to; };
  goto(S.intro[0], S.title[1], { cx: W * 0.47, cy: H * 0.5, k: 0.34, ay: 1000 });
  // kamera 5 titik: muat semua pin
  const xs = P.map((p) => p.pin.x), ys = P.map((p) => p.pin.y);
  const bx0 = Math.min(...xs), bx1 = Math.max(...xs), by0 = Math.min(...ys), by1 = Math.max(...ys);
  const fitK = clamp(Math.min(740 / Math.max(bx1 - bx0, 80), 760 / Math.max(by1 - by0, 80)), 0.2, 0.46);
  const FIT = { cx: (bx0 + bx1) / 2, cy: (by0 + by1) / 2, k: fitK, ay: 960 };
  goto(S.titik[0], S.titik[0] + 1.6, FIT, 0.1);
  const ZK = 0.9;
  P.forEach((p, i) => {
    const prev = i === 0 ? FIT : { cx: P[i - 1].pin.x, cy: P[i - 1].pin.y };
    const dist = Math.hypot(p.pin.x - prev.cx, p.pin.y - prev.cy);
    goto(S.p[i][0], S.p[i][0] + 1.7, { cx: p.pin.x, cy: p.pin.y, k: ZK, ay: 958 }, clamp(dist / 1300, 0.25, 1.0));
  });
  goto(S.rang[0], S.rang[0] + 1.8, { cx: W * 0.5, cy: H * 0.52, k: 0.3, ay: 1010 }, 0.55);
  goto(S.outro[0], S.outro[1], { cx: W * 0.5, cy: H * 0.5, k: 0.34, ay: 1000 });

  function camAt(t) {
    let s = null;
    for (const x of segsCam) if (t >= x.t0) s = x;
    if (!s) return segsCam[0].from;
    if (t >= s.t1) return s.to;
    const p = E.io((t - s.t0) / (s.t1 - s.t0));
    const lk = lerp(Math.log(s.from.k), Math.log(s.to.k), p) - s.dip * Math.sin(Math.PI * p);
    return { cx: lerp(s.from.cx, s.to.cx, p), cy: lerp(s.from.cy, s.to.cy, p), k: Math.exp(lk), ay: lerp(s.from.ay, s.to.ay, p) };
  }
  const toScr = (c, x, y) => [(x - c.cx) * c.k + 540, (y - c.cy) * c.k + c.ay];

  // chip ikhtisar: posisi relatif pin pada kamera FIT (hindari tabrakan)
  const fitScr = ov.map((o, i) => toScr(FIT, P[i].pin.x, P[i].pin.y));
  ov.forEach((o) => { o.w = o.chip.offsetWidth; });
  const placed = [];
  ov.forEach((o, i) => {
    const [sx, sy] = fitScr[i];
    let side = sx < 540 ? -1 : 1, dy = -34;
    const rect = (sd, d) => ({ x0: sd > 0 ? sx + 30 : sx - 30 - o.w, y0: sy + d - 26, w: o.w, h: 44 });
    const hit = (a, b) => a.x0 < b.x0 + b.w + 8 && b.x0 < a.x0 + a.w + 8 && a.y0 < b.y0 + b.h + 8 && b.y0 < a.y0 + a.h + 8;
    let r = rect(side, dy), guard = 0;
    while (placed.some((q) => hit(r, q)) && guard++ < 30) { dy += 50; r = rect(side, dy); }
    placed.push(r); o.dx = side > 0 ? 30 : -30 - o.w; o.dy = dy - 26 + 0;
  });

  // ------------------------------------------------------------------ jejak putus-putus
  const trailPath = $('#trailPath'), trailDot = $('#trailDot');
  function setTrail(c, a, b, prog, opacity, bend) {
    if (prog <= 0.001 || opacity <= 0.002) { $('#trail').style.display = 'none'; return; }
    $('#trail').style.display = ''; $('#trail').style.opacity = opacity;
    const mx = (a.x + b.x) / 2 + (b.y - a.y) * bend, my = (a.y + b.y) / 2 - (b.x - a.x) * bend;
    const n = 60, pts = [];
    for (let i = 0; i <= n * prog; i++) {
      const u = i / n, x = (1 - u) * (1 - u) * a.x + 2 * (1 - u) * u * mx + u * u * b.x, y = (1 - u) * (1 - u) * a.y + 2 * (1 - u) * u * my + u * u * b.y;
      pts.push(toScr(c, x, y));
    }
    if (pts.length < 2) { $('#trail').style.display = 'none'; return; }
    trailPath.setAttribute('d', 'M' + pts.map((q) => q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join('L'));
    const last = pts[pts.length - 1]; trailDot.setAttribute('cx', last[0]); trailDot.setAttribute('cy', last[1]);
  }

  // ------------------------------------------------------------------ pin helper
  function placePin(el, x, y, scale, o) {
    if (!show(el, o)) return;
    el.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px) scale(' + scale.toFixed(3) + ')';
  }

  // ------------------------------------------------------------------ progress dots
  function drawProgress(t) {
    const vis = win(t, S.p[0][0] + 0.2, S.rang[0] + 0.6, 0.5, 0.5);
    if (!show(progEl, vis)) return;
    const idx = P.findIndex((_, i) => t < S.p[i][1]);
    const cur = idx < 0 ? P.length : idx;
    const widths = P.map((_, i) => (i === cur ? 120 : i < cur ? 44 : 28));
    const gap = 14, total = widths.reduce((a, b) => a + b, 0) + gap * (P.length - 1);
    let x = (1080 - total) / 2;
    P.forEach((p, i) => {
      const s = segs_[i]; s.el.style.left = x.toFixed(1) + 'px'; s.el.style.width = widths[i] + 'px';
      const f = i < cur ? 1 : i === cur ? clamp((t - S.p[i][0]) / du.param) : 0;
      s.fill.style.width = (f * 100) + '%'; x += widths[i] + gap;
    });
  }

  // ------------------------------------------------------------------ render
  let lastCard = -1;
  window.renderAt = function (t) {
    t = clamp(t, 0, TOTAL);
    const c = camAt(t);
    const k = c.k;
    $('#map').style.transform = 'translate(' + (540 - c.cx * k).toFixed(2) + 'px,' + (c.ay - c.cy * k).toFixed(2) + 'px) scale(' + k.toFixed(5) + ')';

    // opasitas peta
    let mo = 1;
    if (t < S.title[0]) mo = lerp(0, 0.85, seg(t, 0.1, 1.4));
    else if (t < S.info[0] || du.info === 0 && t < S.titik[0]) mo = lerp(0.85, 0.5, seg(t, S.title[0], S.title[0] + 1));
    else if (t < S.titik[0]) mo = 0.22;
    else if (t < S.titik[0] + 1.2) mo = lerp(du.info ? 0.22 : 0.5, 1, seg(t, S.titik[0], S.titik[0] + 1.2));
    else if (t < S.rang[0]) mo = 1;
    else if (t < S.outro[0]) mo = lerp(1, 0.4, seg(t, S.rang[0] + 0.2, S.rang[0] + 1.6));
    else mo = lerp(0.4, 0.5, seg(t, S.outro[0], S.outro[0] + 1));
    $('#map').style.opacity = mo;

    // titik-titik latar
    dots.forEach((d) => { d.el.style.opacity = (d.base * (0.55 + 0.45 * Math.sin(t * d.sp + d.ph))).toFixed(3); d.el.style.transform = 'translateY(' + ((-t * d.vy) % 1920).toFixed(1) + 'px)'; });

    // ---------- header + intro + judul
    const tEnd = du.info ? S.info[0] : S.titik[0];
    const hv = Math.min(seg(t, 0.05, 0.7), 1 - seg(t, tEnd - 0.5, tEnd, E.io));
    if (show($('#header'), hv)) $('#header').style.transform = 'translateY(' + ((1 - hv) * -170) + 'px)';
    const lg = Math.min(seg(t, 0.25, 1.1, E.back), 1 - seg(t, tEnd - 0.6, tEnd, E.io));
    const lgo = Math.min(seg(t, 0.25, 0.9), 1 - seg(t, tEnd - 0.6, tEnd, E.io));
    const logoY = 560 - 113;
    if (show($('#logoBig'), lgo)) {
      $('#logoBig').style.left = '427px'; $('#logoBig').style.top = (logoY - seg(t, tEnd - 0.6, tEnd, E.io) * 40) + 'px';
      $('#logoBig').style.transform = 'scale(' + (0.55 + 0.45 * clamp(lg, 0, 1.15)).toFixed(3) + ')';
    }
    const pulse = 1 + 0.05 * Math.sin(t * 2.4);
    [['#ring1', 360, 1.0], ['#ring2', 520, 0.55]].forEach(([id, d, a]) => {
      const e = $(id); const o = lgo * a * 0.9;
      if (show(e, o)) { e.style.width = e.style.height = d + 'px'; e.style.left = (540 - d / 2) + 'px'; e.style.top = (560 - d / 2) + 'px'; e.style.transform = 'scale(' + (pulse * (0.8 + 0.2 * seg(t, 0.3, 1.6))).toFixed(3) + ')'; }
    });
    const ts = S.title[0] - 0.2;
    const tOut = 1 - seg(t, tEnd - 0.55, tEnd, E.io);
    const tw = (id, a, ay, sc0) => {
      const e = $(id), p = seg(t, ts + a, ts + a + 0.7, E.out5); const o = p * tOut;
      if (show(e, o)) e.style.transform = 'translateY(' + ((1 - p) * ay).toFixed(1) + 'px) scale(' + lerp(sc0, 1, p).toFixed(3) + ')';
    };
    tw('#tIk', 0.15, 60, 1.18); tw('#tPar', 0.45, 60, 1.1); tw('#tBln', 1.0, 40, 1);
    {
      const e = $('#tPill'), p = seg(t, ts + 0.8, ts + 1.4, E.out5), o = clamp(p * 3) * tOut;
      if (show(e, o)) e.style.transform = 'scaleX(' + (0.3 + 0.7 * p).toFixed(3) + ')';
    }
    $('#title').style.display = (t < tEnd + 0.01) ? '' : 'none';

    // ---------- infografis
    if (du.info) {
      const a = S.info[0], b = S.info[1];
      const o = win(t, a + 0.1, b, 0.7, 0.7);
      if (show($('#infoScene'), o)) {
        const p = seg(t, a + 0.1, a + 1.1, E.out5);
        $('#iCard').style.transform = 'translateY(' + ((1 - p) * 90).toFixed(1) + 'px) scale(' + (lerp(0.9, 1, p) + 0.03 * clamp((t - a) / du.info)).toFixed(4) + ')';
        $('#iTitle').style.transform = 'translateY(' + ((1 - p) * -30).toFixed(1) + 'px)';
      }
    } else $('#infoScene').style.display = 'none';

    // ---------- lima titik
    {
      const a = S.titik[0], b = S.titik[1];
      const o = win(t, a + 0.2, b, 0.8, 0.6);
      const sc = $('#titikScene');
      if (show(sc, o)) {
        const p = seg(t, a + 0.3, a + 1.2, E.out5);
        $('#kTitle').style.transform = 'translateY(' + ((1 - p) * -24).toFixed(1) + 'px)';
        $('#kSub').style.opacity = seg(t, a + 0.6, a + 1.4);
        const q = seg(t, a + 2.2, a + 3.0, E.out5);
        $('#kCap').style.opacity = q; $('#kCap').style.transform = 'translateY(' + ((1 - q) * 40).toFixed(1) + 'px)';
      }
      const lo = seg(t, a + 0.3, a + 1.0) * (1 - seg(t, S.outro[0] - 0.4, S.outro[0] + 0.1, E.io));
      if (show($('#logoSmall'), clamp(lo))) $('#logoSmall').style.transform = 'scale(' + (0.7 + 0.3 * clamp(lo)).toFixed(3) + ')';
    }

    // pin ikhtisar + jejak
    const inTitik = t >= S.titik[0] + 1.2 && t < S.p[0][0] + 0.6;
    const ovOut = 1 - seg(t, S.p[0][0] - 0.1, S.p[0][0] + 0.5, E.io);
    let trailDone = false;
    if (inTitik) {
      const popT = (i) => S.titik[0] + 2.0 + i * 0.75;
      ov.forEach((o, i) => {
        const [sx, sy] = toScr(c, P[i].pin.x, P[i].pin.y);
        const p = seg(t, popT(i), popT(i) + 0.55, E.back);
        placePin(o.el, sx, sy, clamp(p, 0, 1.2), clamp(p * 3) * ovOut);
        const cp = seg(t, popT(i) + 0.25, popT(i) + 0.7, E.out);
        if (show(o.chip, cp * ovOut)) o.chip.style.transform = 'translate(' + (sx + o.dx).toFixed(1) + 'px,' + (sy + o.dy).toFixed(1) + 'px) scale(' + lerp(0.7, 1, cp).toFixed(3) + ')';
      });
      // jejak melalui pin berurutan
      const nSeg = P.length - 1;
      const prog = clamp((t - popT(1) + 0.4) / ((nSeg - 0.0) * 0.75));
      let upto = prog * nSeg, i = Math.min(Math.floor(upto), nSeg - 1), f = upto - i;
      if (upto > 0.001) {
        // gambar jejak gabungan: segmen penuh sebelumnya + segmen berjalan
        const pts = [];
        for (let s = 0; s <= i; s++) {
          const A = P[s].pin, B = P[s + 1].pin, last = s === i, pr = last ? f : 1;
          const mx = (A.x + B.x) / 2 + (B.y - A.y) * 0.14, my = (A.y + B.y) / 2 - (B.x - A.x) * 0.14, n = 24;
          for (let q = 0; q <= n * pr; q++) { const u = q / n; pts.push(toScr(c, (1 - u) * (1 - u) * A.x + 2 * (1 - u) * u * mx + u * u * B.x, (1 - u) * (1 - u) * A.y + 2 * (1 - u) * u * my + u * u * B.y)); }
        }
        if (pts.length > 1) {
          $('#trail').style.display = ''; $('#trail').style.opacity = ovOut * 0.95;
          trailPath.setAttribute('d', 'M' + pts.map((q) => q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join('L'));
          const lp = pts[pts.length - 1]; trailDot.setAttribute('cx', lp[0]); trailDot.setAttribute('cy', lp[1]); trailDone = true;
        }
      }
    } else ov.forEach((o) => { show(o.el, 0); show(o.chip, 0); });

    // ---------- adegan parameter
    const idx = P.findIndex((_, i) => t >= S.p[i][0] && t < S.p[i][1]);
    cards.forEach((cd, i) => { if (i !== idx) cd.el.style.display = 'none'; });
    caps.forEach((cp, i) => { if (i !== idx) cp.el.style.display = 'none'; });
    show(pinA, 0); show(rip, 0); show(chipA, 0); $('#connector').style.display = 'none';
    ['#fx-cold', '#fx-heat', '#fx-green', '#fx-orange', '#fx-wind'].forEach((s) => ($(s).style.opacity = 0));
    Object.values(fxEls).forEach((e) => (e.style.display = 'none'));

    if (idx >= 0) {
      const p = P[idx], [a, b] = S.p[idx], lt = t - a;
      const [sx, sy] = toScr(c, p.pin.x, p.pin.y);
      const exit = 1 - seg(t, b - 0.75, b - 0.05, E.io);
      // jejak dari parameter sebelumnya
      if (idx > 0) {
        const tp = seg(t, a, a + 1.5, E.io);
        setTrail(c, P[idx - 1].pin, p.pin, tp, 1 - seg(t, a + 1.5, a + 2.3), 0.16);
      } else if (!trailDone) $('#trail').style.display = 'none';

      // pin
      const pp = seg(t, a + 1.0, a + 1.6, E.back);
      const pcol = p.warna.border;
      if (!pinA.dataset.i || +pinA.dataset.i !== idx) { pinA.innerHTML = pinSVG(pcol); pinA.dataset.i = idx; rip.style.color = pcol; chipA.textContent = p.lokasi.split(',')[0].toUpperCase(); }
      placePin(pinA, sx, sy, clamp(pp, 0, 1.2), clamp(pp * 3) * exit);
      // riak
      const rp = ((lt - 1.2) % 1.8) / 1.8;
      if (lt > 1.2 && show(rip, 0.8 * (1 - rp) * exit)) rip.style.transform = 'translate(' + sx.toFixed(1) + 'px,' + (sy - 10).toFixed(1) + 'px) scale(' + (0.3 + rp * 0.9).toFixed(3) + ')';
      // chip lokasi
      const cpp = seg(t, a + 1.4, a + 1.9);
      if (show(chipA, cpp * exit)) { const w = chipA.offsetWidth; chipA.style.transform = 'translate(' + (sx - w / 2).toFixed(1) + 'px,' + (sy + 22).toFixed(1) + 'px) scale(' + lerp(0.8, 1, cpp).toFixed(3) + ')'; }
      // konektor kartu -> pin
      const cn = seg(t, a + 1.2, a + 1.8) * exit;
      if (cn > 0.01) { const cEl = $('#connector'); cEl.style.display = ''; cEl.style.opacity = cn; cEl.style.background = pcol; const top = 760, bot = sy - 86 - 6; cEl.style.top = top + 'px'; cEl.style.height = Math.max(0, bot - top) * cn + 'px'; cEl.style.transformOrigin = '50% 0'; }

      // kartu
      const cd = cards[idx]; const cin = seg(t, a + 0.9, a + 1.7, E.out5);
      if (show(cd.el, cin * exit)) {
        cd.el.style.transform = 'translateY(' + ((1 - cin) * -60 + (1 - exit) * -40).toFixed(1) + 'px) scale(' + lerp(0.93, 1, cin).toFixed(3) + ')';
        const cp = seg(t, a + 1.9, a + 3.7, E.out);
        const v = p.nilai * cp;
        cd.n.textContent = fmt(v, p.desimal);
        const fr = clamp((v - p.skala[0]) / (p.skala[1] - p.skala[0]));
        cd.bar.style.width = (fr * 100) + '%'; cd.dot.style.left = (fr * 100) + '%';
      }
      // caption
      const cap = caps[idx];
      if (show(cap.el, exit)) {
        const c1 = seg(t, a + 0.6, a + 1.3, E.out5), c2 = seg(t, a + 2.2, a + 2.9, E.out5);
        cap.c1.style.opacity = c1; cap.c1.style.transform = 'translateY(' + ((1 - c1) * 40).toFixed(1) + 'px)';
        cap.c2.style.opacity = c2; cap.c2.style.transform = 'translateY(' + ((1 - c2) * 40).toFixed(1) + 'px)';
      }
      // efek
      const fxo = win(t, a + 0.2, b, 1.0, 0.8);
      const fxMap = { suhu_min: ['#fx-cold', 'snow'], hujan: ['#fx-green', 'rain'], suhu_max: ['#fx-heat', null], kelembaban: ['#fx-orange', 'bubbles'], angin: ['#fx-wind', 'winds'] };
      const f = fxMap[p.id];
      if (f) {
        $(f[0]).style.opacity = fxo * (p.id === 'suhu_max' ? 0.75 + 0.25 * Math.sin(t * 2.2) : 1);
        if (f[1] && fxo > 0.01) {
          const el = fxEls[f[1]]; el.style.display = ''; el.style.opacity = fxo;
          if (f[1] === 'rain') rain.forEach((r) => { const y = ((r.off * 2300 + t * r.sp) % 2300) - 200; r.el.style.transform = 'translate(' + (r.x - y * 0.25).toFixed(1) + 'px,' + y.toFixed(1) + 'px) rotate(14deg)'; r.el.style.opacity = r.o; });
          if (f[1] === 'bubbles') bub.forEach((r) => { const y = 2000 - ((r.off * 2000 + t * r.sp) % 2000); r.el.style.transform = 'translate(' + (r.x + Math.sin(t * 1.3 + r.w) * 26).toFixed(1) + 'px,' + y.toFixed(1) + 'px)'; });
          if (f[1] === 'winds') wnd.forEach((r) => { const x = ((r.off * 1700 + t * r.sp) % 1700) - r.w - 100; r.el.style.transform = 'translate(' + x.toFixed(1) + 'px,' + (r.y + Math.sin(t * 2 + r.ph) * r.a).toFixed(1) + 'px)'; });
          if (f[1] === 'snow') snow.forEach((r) => { const y = ((r.off * 2000 + t * r.sp) % 2000) - 40; r.el.style.transform = 'translate(' + (r.x + Math.sin(t + r.w) * 30).toFixed(1) + 'px,' + y.toFixed(1) + 'px)'; });
        }
      }
    } else if (!trailDone) $('#trail').style.display = 'none';

    {
      let so = 0;
      if (idx >= 0) so = win(t, S.p[idx][0] + 0.3, S.p[idx][1], 0.8, 0.8);
      const tk = win(t, S.titik[0] + 1.5, S.titik[1], 1.0, 0.7);
      $('#shade').style.opacity = Math.max(so, tk * 0.9);
      if (so < 0.01 && tk < 0.01) $('#shade').style.opacity = 0;
    }
    drawProgress(t);

    // ---------- rangkuman
    {
      const a = S.rang[0], b = S.rang[1];
      const o = win(t, a + 0.9, b, 0.7, 0.6);
      if (show($('#rang'), o)) {
        const tp = seg(t, a + 1.0, a + 1.8, E.out5);
        $('#rTitle').style.transform = 'translateY(' + ((1 - tp) * -30) + 'px) scale(' + lerp(1.1, 1, tp).toFixed(3) + ')';
        $('#rLine').style.transform = 'scaleX(' + seg(t, a + 1.5, a + 2.3).toFixed(3) + ')';
        $('#rSub').style.opacity = seg(t, a + 1.4, a + 2.1);
        rows.forEach((r, i) => { const q = seg(t, a + 2.0 + i * 0.28, a + 2.8 + i * 0.28, E.out5); r.style.opacity = q; r.style.transform = 'translateX(' + ((1 - q) * 160) + 'px)'; });
        $('#rSrc').style.opacity = seg(t, a + 4.4, a + 5.2);
      }
    }
    // ---------- penutup
    {
      const a = S.outro[0], b = S.outro[1];
      if (show($('#outro'), seg(t, a, a + 0.4))) {
        const q = (d, o2) => seg(t, a + d, a + d + 0.7, E.out5);
        [['#oLogo', 0.2, 30], ['#o1', 0.55, 50], ['#o2', 0.85, 50], ['#o3', 1.15, 50], ['#oInfo', 1.9, 20], ['#oWeb', 2.2, 30], ['#oSos', 2.5, 30], ['#oSrc', 3.0, 10]].forEach(([id, d, dy]) => {
          const e = $(id), p = q(d); e.style.opacity = p; e.style.transform = 'translateY(' + ((1 - p) * dy).toFixed(1) + 'px)';
        });
      }
      const hvO = Math.min(seg(t, a, a + 0.6), 1 - seg(t, b - 0.01, b));
      if (t >= a) { if (show($('#header'), seg(t, a, a + 0.6))) $('#header').style.transform = 'translateY(' + ((1 - seg(t, a, a + 0.6)) * -170) + 'px)'; }
    }
    // ---------- footer
    const fo = Math.min(seg(t, (du.info ? S.info[0] : S.titik[0]) - 0.2, (du.info ? S.info[0] : S.titik[0]) + 0.6), 1 - seg(t, S.outro[0] - 0.4, S.outro[0] + 0.2, E.io));
    if (show($('#footer'), fo)) $('#footer').style.transform = 'translateY(' + ((1 - fo) * 70) + 'px)';
  };

  // ------------------------------------------------------------------ siap
  Promise.all([document.fonts.ready, ...Array.from(document.images).map((i) => i.decode ? i.decode().catch(() => {}) : Promise.resolve())]).then(() => {
    window.renderAt(0);
    window.__ready = true;
    if (/[?&]play=1/.test(location.search)) { const t0 = performance.now(); const loop = () => { window.renderAt(((performance.now() - t0) / 1000) % TOTAL); requestAnimationFrame(loop); }; loop(); }
  });
}
  Promise.all([
    document.fonts.load('100px Bebas'), document.fonts.load('400 20px Poppins'), document.fonts.load('500 20px Poppins'),
    document.fonts.load('600 20px Poppins'), document.fonts.load('700 20px Poppins'),
  ]).catch(() => {}).then(main);
})();
