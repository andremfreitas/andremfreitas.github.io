// Tracers in a synthetic turbulent flow, drawn behind the name on the about page.
//
// The velocity field is a kinematic simulation: a sum of random Fourier modes of a
// streamfunction (so the flow is incompressible), with amplitudes following a
// Kolmogorov k^(-5/3) energy spectrum. Moving the pointer through it stirs the flow.

(() => {
  const hero = document.querySelector("[data-flow]");
  if (!hero) return;
  const canvas = hero.querySelector("canvas");
  const ctx = canvas && canvas.getContext("2d");
  if (!ctx) return;

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const MODES = 32; // number of Fourier modes
  const U_RMS = 42; // rms velocity, px/s
  const TRAIL = 40; // trail length, in simulation steps
  const DT = 1 / 60; // simulation time step, s
  const FAST = 1.6; // tracers faster than FAST * U_RMS get the accent color
  const STIR_RADIUS = 55; // px
  const LIFE_MIN = 2;
  const LIFE_MAX = 6; // s
  const BAND = 5; // trail segments drawn per alpha level
  const N_MIN = 150; // fewest tracers kept when the machine is too slow
  const BUDGET = 12; // ms of work per frame the flow may use before it thins itself out
  const SLOW_FRAME = 40; // ms between frames above which the browser is struggling

  let W = 0;
  let H = 0;
  let modes = [];
  let n = 0;
  let px, py, life, trail, speed;
  let head = 0;
  let t = 0;
  let colors = { base: "#0f6b61", fast: "#8f4f28", alpha: 0.55 };
  let fade = null;
  const stir = { x: 0, y: 0, vx: 0, vy: 0, lastT: 0 };

  const buildModes = () => {
    const L = Math.max(W, H, 400);
    const kmin = (2 * Math.PI) / (0.6 * L);
    const kmax = (2 * Math.PI) / 18;
    const r = Math.pow(kmax / kmin, 1 / (MODES - 1));
    let energy = 0;
    modes = [];
    for (let i = 0; i < MODES; i++) {
      const k = kmin * Math.pow(r, i);
      const theta = Math.random() * 2 * Math.PI;
      // log-spaced shells: E(k) dk ~ k^(-5/3) * k, so the mode velocity scales as k^(-1/3)
      const u = Math.pow(k, -1 / 3);
      energy += (u * u) / 2;
      modes.push({ kx: k * Math.cos(theta), ky: k * Math.sin(theta), k, u, phase: Math.random() * 2 * Math.PI });
    }
    const scale = U_RMS / Math.sqrt(energy);
    for (const m of modes) {
      m.u *= scale;
      m.a = m.u / m.k; // streamfunction amplitude
      m.w = 0.5 * m.k * m.u * (Math.random() < 0.5 ? 1 : -1); // ~ inverse eddy turnover time
    }
  };

  // u = d(psi)/dy, v = -d(psi)/dx, with psi = sum a sin(k.x + phase + w t)
  const velocity = (x, y, time, out) => {
    let u = 0;
    let v = 0;
    for (let i = 0; i < modes.length; i++) {
      const m = modes[i];
      const c = m.a * Math.cos(m.kx * x + m.ky * y + m.phase + m.w * time);
      u += m.ky * c;
      v -= m.kx * c;
    }
    const sx = x - stir.x;
    const sy = y - stir.y;
    const g = Math.exp(-(sx * sx + sy * sy) / (2 * STIR_RADIUS * STIR_RADIUS));
    out[0] = u + stir.vx * g;
    out[1] = v + stir.vy * g;
  };

  const respawn = (i, x, y) => {
    px[i] = x;
    py[i] = y;
    for (let j = 0; j < TRAIL; j++) {
      trail[(i * TRAIL + j) * 2] = x;
      trail[(i * TRAIL + j) * 2 + 1] = y;
    }
  };

  const buildParticles = () => {
    n = Math.max(N_MIN, Math.min(500, Math.round((W * H) / 1200)));
    px = new Float32Array(n);
    py = new Float32Array(n);
    life = new Float32Array(n);
    speed = new Float32Array(n);
    trail = new Float32Array(n * TRAIL * 2);
    for (let i = 0; i < n; i++) {
      respawn(i, Math.random() * W, Math.random() * H);
      life[i] = LIFE_MIN + Math.random() * (LIFE_MAX - LIFE_MIN);
    }
  };

  const k1 = [0, 0];
  const k2 = [0, 0];
  const step = () => {
    head = (head + 1) % TRAIL;
    for (let i = 0; i < n; i++) {
      // midpoint (RK2) step
      velocity(px[i], py[i], t, k1);
      velocity(px[i] + 0.5 * DT * k1[0], py[i] + 0.5 * DT * k1[1], t + 0.5 * DT, k2);
      let x = px[i] + DT * k2[0];
      let y = py[i] + DT * k2[1];
      speed[i] = Math.hypot(k2[0], k2[1]);
      life[i] -= DT;
      if (life[i] < 0) {
        life[i] = LIFE_MIN + Math.random() * (LIFE_MAX - LIFE_MIN);
        respawn(i, Math.random() * W, Math.random() * H);
        continue;
      }
      if (x < 0 || x >= W || y < 0 || y >= H) {
        // periodic domain; restart the trail so it does not streak across the canvas
        respawn(i, ((x % W) + W) % W, ((y % H) + H) % H);
        continue;
      }
      px[i] = x;
      py[i] = y;
      trail[(i * TRAIL + head) * 2] = x;
      trail[(i * TRAIL + head) * 2 + 1] = y;
    }
    t += DT;
    const decay = Math.exp(-3 * DT);
    stir.vx *= decay;
    stir.vy *= decay;
  };

  const drawGroup = (fast, color) => {
    ctx.strokeStyle = color;
    // Oldest part of the trail first, fading in towards its head. Each band of BAND
    // segments is one polyline per tracer, all stroked together at one alpha.
    for (let j0 = 1; j0 < TRAIL; j0 += BAND) {
      const j1 = Math.min(j0 + BAND, TRAIL);
      ctx.globalAlpha = colors.alpha * Math.pow((j0 + j1) / (2 * TRAIL), 1.5);
      ctx.beginPath();
      for (let i = 0; i < n; i++) {
        if (speed[i] > FAST * U_RMS !== fast) continue;
        let a = (i * TRAIL + ((head + j0) % TRAIL)) * 2;
        ctx.moveTo(trail[a], trail[a + 1]);
        for (let j = j0 + 1; j <= j1; j++) {
          a = (i * TRAIL + ((head + j) % TRAIL)) * 2;
          ctx.lineTo(trail[a], trail[a + 1]);
        }
      }
      ctx.stroke();
    }
  };

  const draw = () => {
    ctx.globalCompositeOperation = "source-over";
    ctx.clearRect(0, 0, W, H);
    ctx.lineWidth = 1.1;
    ctx.lineCap = "butt"; // zero-length segments of freshly spawned tracers stay invisible
    ctx.lineJoin = "round";
    drawGroup(false, colors.base);
    drawGroup(true, colors.fast);
    // fade the flow out towards the bottom, where the name sits
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = "destination-out";
    ctx.fillStyle = fade;
    ctx.fillRect(0, 0, W, H);
    ctx.globalCompositeOperation = "source-over";
  };

  const readColors = () => {
    const style = getComputedStyle(document.documentElement);
    const dark = document.documentElement.getAttribute("data-theme") === "dark";
    colors = {
      base: style.getPropertyValue("--global-theme-color").trim() || colors.base,
      fast: style.getPropertyValue("--global-hover-color").trim() || colors.fast,
      alpha: dark ? 0.7 : 0.55,
    };
  };

  const resize = () => {
    const rect = canvas.getBoundingClientRect();
    const w = Math.round(rect.width);
    const h = Math.round(rect.height);
    if (w === W && h === H) return false;
    W = w;
    H = h;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    fade = ctx.createLinearGradient(0, 0, 0, H);
    fade.addColorStop(0, "rgba(0, 0, 0, 0)");
    fade.addColorStop(0.35, "rgba(0, 0, 0, 0)");
    fade.addColorStop(0.88, "rgba(0, 0, 0, 1)");
    fade.addColorStop(1, "rgba(0, 0, 0, 1)");
    buildModes();
    buildParticles();
    // fill the trails before the first frame so the streaks are there right away
    for (let i = 0; i < TRAIL; i++) step();
    return true;
  };

  // Animation loop, paused while the canvas is off screen or the tab is hidden.
  let visible = true;
  let running = false;
  let last = 0;
  let acc = 0;
  let work = 0; // time spent drawing, summed over the last few frames, ms
  let gaps = 0; // time between frames, summed over the last few frames, ms
  let frames = 0;

  const frame = (now) => {
    if (!visible || document.hidden) {
      running = false;
      return;
    }
    // the first timestamp can be slightly older than the one taken in start()
    const elapsed = Math.max(now - last, 0);
    acc += Math.min(elapsed / 1000, 0.1);
    last = now;
    const t0 = performance.now();
    let steps = 0;
    while (acc >= DT && steps < 3) {
      step();
      acc -= DT;
      steps++;
    }
    if (steps === 3) acc = 0;
    draw();
    // On slow machines drop tracers until a frame fits, rather than letting the flow
    // crawl along at a few frames per second. Some browsers rasterize the canvas off
    // the main thread, so slow drawing can show up as long gaps between frames instead.
    work += performance.now() - t0;
    gaps += Math.min(elapsed, 250);
    if (++frames === 10) {
      const load = Math.max(work / frames / BUDGET, gaps / frames / SLOW_FRAME);
      if (load > 1 && n > N_MIN) n = Math.max(N_MIN, Math.floor(n / Math.min(load, 2.5)));
      work = 0;
      gaps = 0;
      frames = 0;
    }
    requestAnimationFrame(frame);
  };

  const start = () => {
    if (running || reduceMotion) return;
    running = true;
    last = performance.now();
    requestAnimationFrame(frame);
  };

  // With reduced motion, settle the flow for a few seconds and show a still frame.
  const still = () => {
    for (let i = 0; i < 3 * TRAIL; i++) step();
    draw();
  };

  resize();
  readColors();
  if (reduceMotion) still();
  else draw();

  new ResizeObserver(() => {
    if (!resize()) return;
    if (reduceMotion) still();
    else draw();
  }).observe(canvas);

  new MutationObserver(() => {
    readColors();
    if (reduceMotion) draw();
  }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  new IntersectionObserver((entries) => {
    visible = entries[0].isIntersecting;
    if (visible) start();
  }).observe(canvas);

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) start();
  });

  hero.addEventListener("pointermove", (e) => {
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    const dt = (e.timeStamp - stir.lastT) / 1000;
    if (stir.lastT && dt > 0 && dt < 0.1) {
      const limit = 600;
      stir.vx = Math.max(-limit, Math.min(limit, 0.6 * stir.vx + 0.4 * ((x - stir.x) / dt)));
      stir.vy = Math.max(-limit, Math.min(limit, 0.6 * stir.vy + 0.4 * ((y - stir.y) / dt)));
    }
    stir.x = x;
    stir.y = y;
    stir.lastT = e.timeStamp;
  });

  hero.addEventListener("pointerleave", () => {
    stir.lastT = 0;
  });

  start();
})();
