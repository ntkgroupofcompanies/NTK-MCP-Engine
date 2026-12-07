/**
 * STICKMAN EXPLAINER — Deterministic Motion Engine (Zero external dependencies)
 * Seekable frame-by-frame via window.__SE_SEEK(t) for crisp 1080p/4K Playwright rendering.
 */
(function () {
  const SE = (window.SE = {});
  const P = new URLSearchParams(location.search);
  const W = +(window.__SE_W || P.get("w") || window.innerWidth || 1920);
  const H = +(window.__SE_H || P.get("h") || window.innerHeight || 1080);

  SE.W = W;
  SE.H = H;
  SE.portrait = H > W;
  const UNIT = SE.portrait ? W / 40 : Math.min(W, H) / 48;
  document.documentElement.style.fontSize = UNIT + "px";

  SE.cues = [];
  SE.duration = 5;
  SE.sfx = (name, t, gain = 0.55) => SE.cues.push({ name, t: +t.toFixed(3), gain });

  const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
  const lerp = (a, b, t) => a + (b - a) * t;

  const EASE = (SE.ease = {
    linear: (t) => t,
    outCubic: (t) => 1 - Math.pow(1 - t, 3),
    inCubic: (t) => t * t * t,
    inOutCubic: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    outExpo: (t) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)),
    outBack: (t, s = 1.75) => 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2),
    outElastic: (t) => {
      if (t <= 0 || t >= 1) return t;
      return Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * ((2 * Math.PI) / 3)) + 1;
    },
    outBounce: (t) => {
      const n1 = 7.5625, d1 = 2.75;
      if (t < 1 / d1) return n1 * t * t;
      if (t < 2 / d1) return n1 * (t -= 1.5 / d1) * t + 0.75;
      if (t < 2.5 / d1) return n1 * (t -= 2.25 / d1) * t + 0.9375;
      return n1 * (t -= 2.625 / d1) * t + 0.984375;
    },
  });

  SE.$ = (s) => (typeof s === "string" ? document.querySelector(s) : s);
  SE.$$ = (s) => (typeof s === "string" ? [...document.querySelectorAll(s)] : Array.isArray(s) ? s : [s]);

  // Frame-evaluated render callbacks
  const updaters = [];
  SE.onFrame = (fn) => updaters.push(fn);

  // Voiceover envelope & captions helpers
  let voMeta = null;
  function speechEnergyAt(t) {
    if (!voMeta || !voMeta.envelope || !voMeta.envelope.length) return 0;
    const fps = voMeta.envelope_fps || 15;
    const idx = Math.floor(t * fps);
    if (idx < 0 || idx >= voMeta.envelope.length) return 0;
    return voMeta.envelope[idx] || 0;
  }
  SE.speechEnergyAt = speechEnergyAt;

  // Beat visibility manager (snappy transitions with smooth fade/scale)
  SE.beat = function (selector, start, end, opts = {}) {
    const el = SE.$(selector);
    if (!el) return;
    const fadeIn = opts.fadeIn ?? 0.22;
    const fadeOut = opts.fadeOut ?? 0.22;
    SE.onFrame((t) => {
      if (t < start - 0.01 || t > end + fadeOut + 0.02) {
        el.style.opacity = "0";
        el.style.visibility = "hidden";
        return;
      }
      el.style.visibility = "visible";
      let op = 1;
      if (t < start + fadeIn && fadeIn > 0) op = EASE.outCubic(clamp01((t - start) / fadeIn));
      else if (t > end && fadeOut > 0) op = 1 - EASE.inCubic(clamp01((t - end) / fadeOut));
      el.style.opacity = op.toFixed(4);
    });
  };

  // Dynamic Camera Rig (zoom, pan, micro-shake)
  const camMoves = [];
  const camShakes = [];
  SE.cam = {
    zoom(t, scale, x = 0, y = 0, dur = 0.7) {
      camMoves.push({ t, scale, x, y, dur });
      return SE.cam;
    },
    shake(t, intensity = 0.7, dur = 0.28) {
      camShakes.push({ t, intensity, dur });
      return SE.cam;
    },
  };

  function setupCamera() {
    const cam = SE.$("#cam");
    const bg = SE.$("#stage-bg");
    if (!cam) return;
    camMoves.sort((a, b) => a.t - b.t);
    SE.onFrame((t) => {
      // Gentle cinematic life drift
      let scale = 1 + 0.025 * (t / Math.max(1, SE.duration));
      let cx = 0, cy = 0;

      // Apply sequential camera keyframes
      let prevScale = scale, prevX = 0, prevY = 0;
      for (const m of camMoves) {
        if (t < m.t) break;
        const p = EASE.inOutCubic(clamp01((t - m.t) / Math.max(0.01, m.dur)));
        scale = lerp(prevScale, m.scale, p);
        cx = lerp(prevX, m.x, p);
        cy = lerp(prevY, m.y, p);
        prevScale = scale; prevX = cx; prevY = cy;
      }

      // Apply camera micro-shakes
      let sx = 0, sy = 0;
      for (const sh of camShakes) {
        if (t >= sh.t && t <= sh.t + sh.dur) {
          const p = (t - sh.t) / sh.dur;
          const decay = 1 - p;
          sx += Math.sin(p * 42) * sh.intensity * decay;
          sy += Math.cos(p * 53) * sh.intensity * 0.7 * decay;
        }
      }

      cam.style.transform = `translate(${(cx + sx).toFixed(3)}rem, ${(cy + sy).toFixed(3)}rem) scale(${scale.toFixed(4)})`;
      if (bg) {
        bg.style.transform = `translate(${((-cx * 0.25) + Math.sin(t * 0.35) * 0.4).toFixed(3)}rem, ${((-cy * 0.25) + Math.cos(t * 0.28) * 0.3).toFixed(3)}rem)`;
      }
    });
  }

  // Living Stickman Character Controller
  SE.char = function (selector, opts = {}) {
    const wrap = SE.$(selector);
    if (!wrap) return null;
    const inner = wrap.querySelector(".se-char-inner") || wrap;
    const img = wrap.querySelector(".se-char-img");
    const shadow = wrap.querySelector(".se-shadow");

    const cfg = {
      idle: opts.idle !== false,
      talkSync: opts.talkSync !== false,
      enterAt: opts.enterAt ?? 0,
      enterType: opts.enterType ?? "pop", // pop | hop | slideLeft | slideRight | drop
      enterDur: opts.enterDur ?? 0.55,
      exitAt: opts.exitAt ?? null,
      exitTo: opts.exitTo ?? "down",
      exitDur: opts.exitDur ?? 0.35,
      flipX: !!opts.flipX,
      poses: opts.poses || {}, // Optional map: { welcome: "path.png", "point-left": "path2.png", ... }
      waistUp: !!opts.waistUp,
    };

    if (cfg.waistUp) wrap.classList.add("waist-up");

    // Preload all named pose images so mid-scene pose swaps have zero flicker
    Object.values(cfg.poses).forEach((src) => {
      if (src) {
        const pre = new Image();
        pre.src = src;
      }
    });

    const resolvePose = (nameOrSrc) => cfg.poses[nameOrSrc] || nameOrSrc;

    const actions = [];
    const poses = [];
    const flips = [];

    const api = {
      jump(t, height = 3.2, dur = 0.52) { actions.push({ type: "jump", t, height, dur }); return api; },
      nod(t, count = 2, dur = 0.65) { actions.push({ type: "nod", t, count, dur }); return api; },
      shake(t, dur = 0.5) { actions.push({ type: "shake", t, dur }); return api; },
      lean(t, deg = 8, dur = 0.9) { actions.push({ type: "lean", t, deg, dur }); return api; },
      pointPulse(t, dur = 0.45) { actions.push({ type: "pulse", t, dur }); return api; },
      moveTo(t, dx, dy, dur = 0.6) { actions.push({ type: "move", t, dx, dy, dur }); return api; },
      pose(t, nameOrSrc) {
        const src = resolvePose(nameOrSrc);
        const pre = new Image();
        pre.src = src;
        poses.push({ t, src });
        return api;
      },
      flip(t, flipped = true) { flips.push({ t, flipped }); return api; },
    };

    const defaultSrc = img ? img.getAttribute("src") : "";
    if (opts.initialPose && img) {
      const initSrc = resolvePose(opts.initialPose);
      img.setAttribute("src", initSrc);
    }
    const baseSrc = img ? img.getAttribute("src") : defaultSrc;

    SE.onFrame((t) => {
      // Visibility before enter / after exit
      if (t < cfg.enterAt) {
        wrap.style.opacity = "0";
        return;
      }

      let op = 1;
      let tx = 0, ty = 0, rot = 0, sx = 1, sy = 1;

      // 1. Entrance animation
      const te = t - cfg.enterAt;
      if (te < cfg.enterDur) {
        const p = clamp01(te / cfg.enterDur);
        if (cfg.enterType === "pop") {
          const s = EASE.outElastic(p);
          sx = lerp(0.2, 1, Math.min(1.15, s));
          sy = lerp(0.15, 1, s);
          ty = lerp(2.5, 0, EASE.outCubic(p));
          op = clamp01(p * 3);
        } else if (cfg.enterType === "hop") {
          const hops = 2.5;
          tx = lerp(-24, 0, EASE.outCubic(p));
          ty = -Math.abs(Math.sin(p * Math.PI * hops)) * 3.8 * (1 - p * 0.4);
          rot = Math.sin(p * Math.PI * hops * 2) * 7 * (1 - p);
          op = clamp01(p * 4);
        } else if (cfg.enterType === "slideLeft" || cfg.enterType === "slideRight") {
          const dir = cfg.enterType === "slideLeft" ? -1 : 1;
          tx = lerp(dir * 26, 0, EASE.outBack(p, 1.2));
          rot = dir * (1 - p) * 10;
          op = clamp01(p * 3);
        } else if (cfg.enterType === "drop") {
          ty = lerp(-26, 0, EASE.outBounce(p));
          if (p > 0.65 && p < 0.85) {
            const sq = Math.sin(((p - 0.65) / 0.2) * Math.PI);
            sx = 1 + 0.16 * sq;
            sy = 1 - 0.14 * sq;
          }
          op = clamp01(p * 4);
        }
      }

      // 2. Exit animation
      if (cfg.exitAt !== null && t >= cfg.exitAt) {
        const p = clamp01((t - cfg.exitAt) / cfg.exitDur);
        const ep = EASE.inCubic(p);
        op = 1 - ep;
        if (cfg.exitTo === "left") tx -= ep * 22;
        else if (cfg.exitTo === "right") tx += ep * 22;
        else ty += ep * 8;
        sx *= 1 - 0.2 * ep;
        sy *= 1 - 0.2 * ep;
      }

      // 3. Living idle breathing & gentle sway
      if (cfg.idle && op > 0.05) {
        sy *= 1 + Math.sin(t * 2.9) * 0.018;
        sx *= 1 - Math.sin(t * 2.9) * 0.01;
        rot += Math.sin(t * 1.45) * 1.3;
      }

      // 4. Speech-reactive talk-bounce synced to actual voiceover audio!
      if (cfg.talkSync && op > 0.05) {
        const e = speechEnergyAt(t);
        if (e > 0.05) {
          const beat = Math.abs(Math.sin(t * 15.5));
          ty -= e * (0.28 + 0.38 * beat);
          sy *= 1 + e * 0.032 * beat;
          sx *= 1 - e * 0.02 * beat;
          rot += Math.sin(t * 8.2) * e * 2.4;
        }
      }

      // 5. Choreographed Actions
      let accumDx = 0, accumDy = 0;
      for (const a of actions) {
        if (a.type === "move") {
          if (t >= a.t) {
            const p = EASE.inOutCubic(clamp01((t - a.t) / a.dur));
            accumDx += a.dx * p;
            accumDy += a.dy * p;
          }
          continue;
        }
        if (t < a.t || t > a.t + a.dur) continue;
        const p = (t - a.t) / a.dur;
        if (a.type === "jump") {
          if (p < 0.16) {
            const sp = p / 0.16;
            sy *= 1 - 0.14 * sp; sx *= 1 + 0.12 * sp;
          } else if (p < 0.84) {
            const jp = (p - 0.16) / 0.68;
            ty -= Math.sin(jp * Math.PI) * a.height;
            sy *= 1 + 0.08 * Math.sin(jp * Math.PI);
            sx *= 1 - 0.05 * Math.sin(jp * Math.PI);
          } else {
            const lp = (p - 0.84) / 0.16;
            const sq = Math.sin(lp * Math.PI);
            sy *= 1 - 0.15 * sq; sx *= 1 + 0.14 * sq;
          }
        } else if (a.type === "nod") {
          const w = Math.sin(p * Math.PI * 2 * a.count);
          ty += Math.max(0, w) * 0.65;
          sy *= 1 - Math.max(0, w) * 0.05;
          rot += w * 4.5;
        } else if (a.type === "shake") {
          const w = Math.sin(p * Math.PI * 6) * (1 - p);
          tx += w * 1.1;
          rot += w * 7;
        } else if (a.type === "lean") {
          const env = Math.sin(p * Math.PI);
          rot += a.deg * env;
          tx += (a.deg > 0 ? 0.8 : -0.8) * env;
        } else if (a.type === "pulse") {
          const env = Math.sin(p * Math.PI);
          sx *= 1 + 0.12 * env;
          sy *= 1 + 0.12 * env;
          ty -= 0.7 * env;
        }
      }

      // 6. Pose swaps with micro cartoon squish pop
      if (img && poses.length) {
        let curSrc = baseSrc;
        let lastSwapT = -999;
        for (const ps of poses) {
          if (t >= ps.t) { curSrc = ps.src; lastSwapT = ps.t; }
        }
        if (img.getAttribute("src") !== curSrc) img.setAttribute("src", curSrc);
        const dtSwap = t - lastSwapT;
        if (dtSwap >= 0 && dtSwap < 0.16) {
          const sp = Math.sin((dtSwap / 0.16) * Math.PI);
          sx *= 1 + 0.08 * sp;
          sy *= 1 - 0.06 * sp;
        }
      }

      // 7. Facing flip
      let flipped = cfg.flipX;
      for (const fl of flips) {
        if (t >= fl.t) flipped = fl.flipped;
      }
      const faceScale = flipped ? -1 : 1;

      wrap.style.opacity = clamp01(op).toFixed(4);
      wrap.style.transform = `translate(${(tx + accumDx).toFixed(3)}rem, ${accumDy.toFixed(3)}rem)`;
      inner.style.transform = `translateY(${ty.toFixed(3)}rem) rotate(${rot.toFixed(2)}deg) scale(${(sx * faceScale).toFixed(4)}, ${sy.toFixed(4)})`;

      if (shadow) {
        const lift = Math.max(0, -ty);
        const shScale = Math.max(0.45, 1 - lift * 0.09);
        shadow.style.transform = `scale(${shScale.toFixed(3)})`;
        shadow.style.opacity = (0.75 * shScale).toFixed(3);
      }
    });

    return api;
  };

  // Text & Graphic Motion Primitives
  SE.wordRise = function (selector, start, opts = {}) {
    const el = SE.$(selector);
    if (!el) return;
    if (!el.dataset.seSplit) {
      const wrapNode = (node) => {
        [...node.childNodes].forEach((n) => {
          if (n.nodeType === 3) {
            const parts = n.textContent.split(/(\s+)/);
            const frag = document.createDocumentFragment();
            parts.forEach((p) => {
              if (!p) return;
              if (/^\s+$/.test(p)) frag.appendChild(document.createTextNode(" "));
              else {
                const s = document.createElement("span");
                s.className = "se-word";
                s.textContent = p;
                frag.appendChild(s);
              }
            });
            n.replaceWith(frag);
          } else if (n.nodeType === 1) {
            wrapNode(n);
          }
        });
      };
      wrapNode(el);
      el.dataset.seSplit = "1";
    }
    const words = [...el.querySelectorAll(".se-word")];
    const hls = [...el.querySelectorAll(".hl")];
    const stagger = opts.stagger ?? 0.07;
    const dur = opts.dur ?? 0.42;
    const hlDelay = opts.hlDelay ?? words.length * stagger + 0.12;

    SE.onFrame((t) => {
      words.forEach((w, i) => {
        const p = clamp01((t - (start + i * stagger)) / dur);
        const e = EASE.outBack(p, 1.4);
        w.style.opacity = clamp01(p * 2.5).toFixed(3);
        w.style.transform = `translateY(${lerp(1.4, 0, e).toFixed(3)}rem)`;
      });
      hls.forEach((h, i) => {
        const hp = clamp01((t - (start + hlDelay + i * 0.12)) / 0.3);
        h.style.setProperty("--hl-p", EASE.outExpo(hp).toFixed(4));
      });
    });
  };

  SE.popIn = function (selector, start, opts = {}) {
    const els = SE.$$(selector);
    const stagger = opts.stagger ?? 0.12;
    const dur = opts.dur ?? 0.45;
    const fromY = opts.y ?? 1.8;
    const fromRot = opts.rot ?? -4;
    SE.onFrame((t) => {
      els.forEach((el, i) => {
        const p = clamp01((t - (start + i * stagger)) / dur);
        const e = EASE.outBack(p, 1.9);
        el.style.opacity = clamp01(p * 3).toFixed(3);
        el.style.transform = `translateY(${lerp(fromY, 0, e).toFixed(3)}rem) rotate(${lerp(fromRot, 0, e).toFixed(2)}deg) scale(${lerp(0.65, 1, e).toFixed(4)})`;
      });
    });
  };

  SE.stamp = function (selector, start, opts = {}) {
    const el = SE.$(selector);
    if (!el) return;
    const dur = opts.dur ?? 0.28;
    const rot = opts.rot ?? -5;
    SE.onFrame((t) => {
      const p = clamp01((t - start) / dur);
      if (p <= 0) { el.style.opacity = "0"; return; }
      const e = EASE.outExpo(p);
      el.style.opacity = clamp01(p * 4).toFixed(3);
      el.style.transform = `scale(${lerp(2.4, 1, e).toFixed(4)}) rotate(${rot}deg)`;
    });
  };

  SE.countUp = function (selector, from, to, start, dur = 1.2, opts = {}) {
    const el = SE.$(selector);
    if (!el) return;
    const pre = opts.prefix || "";
    const suf = opts.suffix || "";
    const dec = opts.decimals || 0;
    SE.onFrame((t) => {
      const p = EASE.outExpo(clamp01((t - start) / dur));
      const val = lerp(from, to, p);
      const txt = dec > 0 ? val.toFixed(dec) : Math.round(val).toLocaleString("en-US");
      el.textContent = pre + txt + suf;
    });
  };

  SE.drawPath = function (selector, start, dur = 0.55) {
    const paths = SE.$$(selector);
    const lengths = paths.map((p) => {
      const len = p.getTotalLength ? p.getTotalLength() : 400;
      p.style.strokeDasharray = `${len}`;
      p.style.strokeDashoffset = `${len}`;
      return len;
    });
    SE.onFrame((t) => {
      const e = EASE.outCubic(clamp01((t - start) / dur));
      paths.forEach((p, i) => {
        p.style.strokeDashoffset = ((1 - e) * lengths[i]).toFixed(2);
        p.style.opacity = e > 0.01 ? "1" : "0";
      });
    });
  };

  SE.barsIn = function (containerSel, start, opts = {}) {
    const bars = SE.$$(`${containerSel} .se-bar-fill`);
    const stagger = opts.stagger ?? 0.14;
    const dur = opts.dur ?? 0.65;
    SE.onFrame((t) => {
      bars.forEach((b, i) => {
        const p = EASE.outBack(clamp01((t - (start + i * stagger)) / dur), 1.2);
        b.style.transform = `scaleY(${Math.max(0.001, p).toFixed(4)})`;
      });
    });
  };

  function setupCaptions(enableCaptions) {
    if (!enableCaptions || !voMeta || !voMeta.words || !voMeta.words.length) return;
    let box = SE.$("#se-captions");
    if (!box) {
      box = document.createElement("div");
      box.id = "se-captions";
      SE.$("#stage").appendChild(box);
    }
    // Group words into punchy 4-5 word caption phrases
    const groups = [];
    let cur = [];
    for (const w of voMeta.words) {
      cur.push(w);
      if (cur.length >= 5 || /[.!?]$/.test(w.text)) {
        groups.push({ start: cur[0].start, end: cur[cur.length - 1].end, words: cur });
        cur = [];
      }
    }
    if (cur.length) groups.push({ start: cur[0].start, end: cur[cur.length - 1].end, words: cur });

    SE.onFrame((t) => {
      const g = groups.find((x) => t >= x.start - 0.04 && t <= x.end + 0.12);
      if (!g) { box.innerHTML = ""; return; }
      const html = g.words
        .map((w) => {
          const active = t >= w.start - 0.02 && t <= w.end + 0.06;
          return active ? `<span class="active-word">${w.text}</span>` : w.text;
        })
        .join(" ");
      box.innerHTML = `<span class="se-cap-pill">${html}</span>`;
    });
  }

  SE.scene = function (cfg) {
    document.body.classList.add(SE.portrait ? "portrait" : "landscape");
    voMeta = window.__SE_VO_META || cfg.voMeta || null;
    const baseDur = cfg.duration || 5;
    SE.duration = cfg.autoDuration !== false && voMeta && voMeta.duration ? Math.max(baseDur, +(voMeta.duration + 0.45).toFixed(2)) : baseDur;
    if (cfg.theme) document.body.setAttribute("data-theme", cfg.theme);

    // Ensure background layer exists
    const stage = SE.$("#stage");
    if (stage && !SE.$("#stage-bg")) {
      const bg = document.createElement("div");
      bg.id = "stage-bg";
      stage.prepend(bg);
    }

    if (typeof cfg.build === "function") cfg.build(SE);
    setupCamera();
    setupCaptions(cfg.captions !== false);

    window.__SE_META = { duration: SE.duration, cues: SE.cues };
    window.__SE_SEEK = function (t) {
      for (let i = 0; i < updaters.length; i++) updaters[i](t);
    };
    window.__SE_SEEK(0);
  };
})();
