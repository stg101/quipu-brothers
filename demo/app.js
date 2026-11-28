(function () {
  const D = window.QUIPU_DEMO_DATA;
  if (!D) {
    document.body.innerHTML = "<div style='padding:40px;font-family:sans-serif;'>Error cargando <code>demo/data/quipu_demo_bundle.js</code>. Ejecuta <code>python3 analisis/18_exportar_datos_demo.py</code>.</div>";
    return;
  }

  // State
  let auditMode = true; // true = Con auditoría Large + Nulos; false = Ingenuo
  let activeMirage = 0;
  let scatterFilter = "all";
  let showArtifactsInScatter = false;
  let activeSpecimenId = "QU0184";
  let activeHighlightIdx = 0;
  let compareHuanuco = false;
  let activeNetTab = "incahuasi";
  let grammarFilter = "all";

  document.getElementById("metaStamp").textContent =
    `Bundle derivado generado: ${D.meta.generated_at} · ${D.spectrum.summary.clean_evaluated} quipus evaluados + ${D.specimens.length} especímenes`;

  // ---------- THEME & PITCH GUIDE ----------
  const themeBtn = document.getElementById("themeBtn");
  themeBtn.addEventListener("click", () => {
    const isLight = document.body.classList.toggle("light");
    themeBtn.textContent = isLight ? "☾ Tema Oscuro" : "☀ Tema Claro (Proyector)";
  });

  const pitchWalkthrough = [
    { label: "1. Problema y Filtro", view: "auditor", hint: "Muestra el toggle 'Sin auditoría' vs 'Con auditoría': 9 falsos positivos de m10 desaparecen al abrir Large, y el espejismo Par/Impar (z=+55.8) cae a OR=1.03." },
    { label: "2. Benford + Top 5", view: "spectrum", hint: "Valida §4.4 de Alejo Rojas: 71.4% de museos de Lima e Ica son ejecución orgánica (Benford), mientras QU1001 está en percentil 99.6 junto a QU0184, QU0051 y QU0552." },
    { label: "3. Quipu en Vivo", view: "visualizer", hint: "Abre QU0184 (#2=23,500 suma 17 subs MB=23,204), QU0131 (7/8 cols exactas) o QU0552 (#26 W:KB=500) y compáralo lado a lado con Huánuco QU1001." },
    { label: "4. Puruchuco + Incahuasi", view: "networks", hint: "Redescubrimiento ciego de Puruchuco (3 niveles, 14/14) + NUEVA 2.ª cadena paralela de Incahuasi (QU0502→QU0487/QU0499 -47) + 24 pares que copian números, no colores." },
    { label: "5. Gramática Imperial", view: "grammar", hint: "Cierra con sintaxis pan-imperial (':' cierre, KB en L2/L3+, Color↔R/V, no_knots en bordes) y la brecha Sierra (95% R/V) vs Costa (21.8%)." },
  ];

  const pitchBar = document.getElementById("pitchBar");
  const pitchHint = document.getElementById("pitchHint");
  const pitchStepsEl = document.getElementById("pitchSteps");
  document.getElementById("pitchToggleBtn").addEventListener("click", (e) => {
    const open = pitchBar.classList.toggle("open");
    e.target.classList.toggle("active", open);
  });

  pitchWalkthrough.forEach((step, idx) => {
    const b = document.createElement("button");
    b.className = "pitch-chip" + (idx === 0 ? " active" : "");
    b.textContent = step.label;
    b.addEventListener("click", () => {
      pitchStepsEl.querySelectorAll(".pitch-chip").forEach((x, i) => x.classList.toggle("active", i === idx));
      pitchHint.textContent = step.hint;
      switchView(step.view);
    });
    pitchStepsEl.appendChild(b);
  });

  // ---------- MAIN TABS ----------
  const tabBtns = Array.from(document.querySelectorAll(".tab"));
  function switchView(viewId) {
    tabBtns.forEach((b) => b.classList.toggle("active", b.dataset.view === viewId));
    document.querySelectorAll(".view").forEach((v) => v.classList.toggle("active", v.id === "view-" + viewId));
  }
  tabBtns.forEach((b) => b.addEventListener("click", () => switchView(b.dataset.view)));
  document.addEventListener("keydown", (e) => {
    if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
    const map = { "1": "auditor", "2": "spectrum", "3": "visualizer", "4": "networks", "5": "grammar" };
    if (map[e.key]) switchView(map[e.key]);
  });

  // ---------- VIEW 1: AUDITOR ANTI-ESPEJISMOS ----------
  const btnNaive = document.getElementById("btnNaive");
  const btnAudit = document.getElementById("btnAudit");

  function renderAuditor() {
    btnNaive.className = auditMode ? "" : "active-naive";
    btnAudit.className = auditMode ? "active-audit" : "";

    const kpis = auditMode
      ? [
          { val: "356 / 587", lbl: "Universo íntegro limpio (sin rotos ni 9 artefactos)", col: "var(--jade)" },
          { val: "0 falsos m10", lbl: "Los 9 artefactos de rotura/NOTES/TF fueron expulsados", col: "var(--jade)" },
          { val: "FWER ≤ 0.05", lbl: "Controles nulos (500–10 000 perms) + NULL ≠ 0", col: "var(--gold)" },
          { val: "10+ espejismos", lbl: "Descartados honestamente con p-valores explícitos", col: "var(--blue)" },
        ]
      : [
          { val: "587 sin filtrar", lbl: "Mezcla quipus con 62%–90% de cuerdas rotas (B)", col: "var(--terra)" },
          { val: "9 falsos m10", lbl: "Contaminan el Top de planificación estatal (ej. QU0434)", col: "var(--terra)" },
          { val: "z = +55.8 (!)", lbl: "Espejismo Par/Impar↔S/Z sin controlar tipo de nudo", col: "var(--terra)" },
          { val: "80.9% azar", lbl: "QU0048 parece suma de subs, pero falla el control nulo", col: "var(--terra)" },
        ];

    document.getElementById("auditorKpis").innerHTML = kpis
      .map(
        (k) => `<div class="card"><div class="kpi-val" style="color:${k.col};">${k.val}</div><div class="kpi-lbl">${k.lbl}</div></div>`
      )
      .join("");

    document.getElementById("funnelBadge").className = auditMode ? "pill jade" : "pill terra";
    document.getElementById("funnelBadge").textContent = auditMode
      ? "AUDITORÍA ACTIVA · NULL ≠ 0"
      : "MODO INGENUO · SIN FILTRO LARGE";

    const maxC = 600;
    const colors = ["#64748b", "#5aa9e6", auditMode ? "#38b889" : "#e26d5a", "#e6b34a", "#a78bfa"];
    document.getElementById("funnelContainer").innerHTML = D.funnel.stages
      .map((st, i) => {
        const w = Math.max(8, Math.round((st.count / maxC) * 100));
        const dim = !auditMode && i >= 2 ? "opacity:0.4;" : "";
        return `
          <div class="funnel-row" style="${dim}">
            <div><strong style="font-size:13px;">${st.label}</strong><div class="small" style="font-size:11px;">${st.desc}</div></div>
            <div class="bar-bg"><div class="bar-fill" style="width:${w}%; background:${colors[i]};"></div></div>
            <div style="text-align:right; font-weight:800; font-size:15px;">${st.count}</div>
          </div>`;
      })
      .join("");

    document.getElementById("artifactsBody").innerHTML = D.funnel.artifacts
      .map((a) => {
        const typeBadge =
          a.type === "rotura"
            ? '<span class="pill terra">Rotura B</span>'
            : a.type === "notas_x10"
            ? '<span class="pill gold">NOTES ×10</span>'
            : '<span class="pill purple">Nudos TF</span>';
        return `<tr class="${auditMode ? "dimmed" : ""}">
          <td><code>${a.id}</code> <span class="small">(${a.alias})</span></td>
          <td>${a.frac_broken_pct}%</td>
          <td><strong>${a.m10_pct}%</strong></td>
          <td>${typeBadge}</td>
          <td class="small">${a.reason}</td>
        </tr>`;
      })
      .join("");
  }

  function renderMirages() {
    const listEl = document.getElementById("mirageList");
    listEl.innerHTML = D.mirages
      .map(
        (m, i) => `
        <button class="mirage-item ${i === activeMirage ? "active" : ""}" data-idx="${i}">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
            <strong style="font-size:13.5px;">${m.title}</strong>
            <span class="pill terra">${m.null_verdict.split("(")[0].trim()}</span>
          </div>
          <div class="small" style="margin-top:3px;">${m.naive_claim}</div>
        </button>`
      )
      .join("");

    listEl.querySelectorAll(".mirage-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeMirage = Number(btn.dataset.idx);
        renderMirages();
      });
    });

    const m = D.mirages[activeMirage];
    document.getElementById("mirageDetail").innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
        <h3 style="margin:0;">${m.title}</h3>
        <span class="pill terra">${m.null_verdict}</span>
      </div>
      <div style="margin-bottom:12px;">
        <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;">
          <span>Fuerza aparente SIN control nulo</span><strong>${m.naive_score}%</strong>
        </div>
        <div class="bar-bg" style="height:12px;"><div class="bar-fill" style="width:${m.naive_score}%; background:var(--terra);"></div></div>
        <div style="display:flex; justify-content:space-between; font-size:12px; margin:8px 0 4px;">
          <span>Sobrevivencia TRAS control nulo / auditoría</span><strong>${m.controlled_score}%</strong>
        </div>
        <div class="bar-bg" style="height:12px;"><div class="bar-fill" style="width:${Math.max(2, m.controlled_score)}%; background:var(--jade);"></div></div>
      </div>
      <p class="small" style="margin:0 0 8px; color:var(--ink);"><strong>Por qué cae:</strong> ${m.null_detail}</p>
      <p class="small" style="margin:0; padding:10px 12px; border-radius:9px; background:var(--jade-bg); color:var(--ink);">
        <strong style="color:var(--jade);">Contraste real verificado:</strong> ${m.real_contrast}
      </p>
    `;
  }

  btnNaive.addEventListener("click", () => { auditMode = false; renderAuditor(); });
  btnAudit.addEventListener("click", () => { auditMode = true; renderAuditor(); });

  // ---------- VIEW 2: SPECTRUM + TOP 5 ----------
  const filterDefs = [
    { id: "all", label: "Todos (282 + QU1001)" },
    { id: "lima_ica", label: "Museos Lima e Ica (71.4% orgánico)" },
    { id: "top5", label: "Top 5 + Huánuco" },
    { id: "sierra", label: "Sierra (Leymebamba)" },
    { id: "plan", label: "Planificación Fuerte" },
  ];

  const sfEl = document.getElementById("spectrumFilters");
  filterDefs.forEach((f) => {
    const b = document.createElement("button");
    b.className = "spec-pill" + (f.id === "all" ? " active" : "");
    b.textContent = f.label;
    b.dataset.fid = f.id;
    b.addEventListener("click", () => {
      scatterFilter = f.id;
      sfEl.querySelectorAll(".spec-pill").forEach((x) => x.classList.toggle("active", x.dataset.fid === f.id));
      renderScatter();
    });
    sfEl.appendChild(b);
  });

  const toggleArtBtn = document.getElementById("toggleArtifactsScatter");
  toggleArtBtn.addEventListener("click", () => {
    showArtifactsInScatter = !showArtifactsInScatter;
    toggleArtBtn.classList.toggle("active", showArtifactsInScatter);
    toggleArtBtn.textContent = showArtifactsInScatter
      ? "Ocultar los 9 artefactos H-002"
      : "Mostrar los 9 artefactos expulsados";
    renderScatter();
  });

  const showcaseIds = new Set(D.specimens.map((s) => s.id));

  function renderScatter() {
    const svg = document.getElementById("scatterSvg");
    const tip = document.getElementById("scatterTooltip");
    const W = 960, H = 390, padL = 62, padR = 26, padT = 24, padB = 46;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const pts = D.spectrum.points.filter((p) => {
      if (p.is_artifact && !showArtifactsInScatter) return false;
      if (scatterFilter === "lima_ica") return p.lima_ica || p.is_huanuco || (p.is_artifact && showArtifactsInScatter);
      if (scatterFilter === "top5") return p.is_top5 || p.is_huanuco;
      if (scatterFilter === "sierra") return p.region === "Sierra";
      if (scatterFilter === "plan") return p.regime === "Planificacion Fuerte" || p.is_huanuco || (p.is_artifact && showArtifactsInScatter);
      return true;
    });

    const nonPlan = pts.filter((p) => !p.is_artifact && !p.is_huanuco && !p.regime.startsWith("Planificacion")).length;
    const cleanN = pts.filter((p) => !p.is_artifact && !p.is_huanuco).length;
    document.getElementById("spectrumStats").innerHTML =
      `Mostrando <strong>${pts.length}</strong> fichas · No-planificación: <strong>${cleanN ? ((100 * nonPlan) / cleanN).toFixed(1) : "—"}%</strong>`;

    const sx = (m10) => padL + (Math.min(100, Math.max(0, m10)) / 100) * plotW;
    const sy = (ip) => padT + (1 - Math.min(1, Math.max(0, ip))) * plotH;

    let out = "";
    // Zones
    out += `<rect x="${padL}" y="${padT}" width="${plotW * 0.30}" height="${plotH}" fill="rgba(56,184,137,0.06)"/>`;
    out += `<rect x="${sx(50)}" y="${padT}" width="${plotW * 0.50}" height="${plotH * 0.55}" fill="rgba(230,179,74,0.07)"/>`;
    out += `<text x="${padL + 10}" y="${padT + 18}" fill="var(--jade)" font-size="11.5" font-weight="700">ZONA EJECUCIÓN ORGÁNICA (Benford)</text>`;
    out += `<text x="${W - padR - 10}" y="${padT + 18}" text-anchor="end" fill="var(--gold)" font-size="11.5" font-weight="700">ZONA PLANIFICACIÓN ESTATAL (Cuotas redondas)</text>`;

    // Gridlines
    for (let x = 0; x <= 100; x += 20) {
      const gx = sx(x);
      out += `<line x1="${gx}" y1="${padT}" x2="${gx}" y2="${H - padB}" stroke="var(--border)" stroke-dasharray="3 4"/>`;
      out += `<text x="${gx}" y="${H - padB + 18}" text-anchor="middle" fill="var(--muted)" font-size="11">${x}%</text>`;
    }
    for (let y = 0; y <= 1.001; y += 0.25) {
      const gy = sy(y);
      out += `<line x1="${padL}" y1="${gy}" x2="${W - padR}" y2="${gy}" stroke="var(--border)" stroke-dasharray="3 4"/>`;
      out += `<text x="${padL - 10}" y="${gy + 4}" text-anchor="end" fill="var(--muted)" font-size="11">${y.toFixed(2)}</text>`;
    }
    out += `<text x="${padL + plotW / 2}" y="${H - 8}" text-anchor="middle" fill="var(--muted)" font-size="12" font-weight="700">% de valores ≥ 10 que son múltiplos de 10 (m10)</text>`;
    out += `<text x="16" y="${padT + plotH / 2}" text-anchor="middle" fill="var(--muted)" font-size="12" font-weight="700" transform="rotate(-90 16 ${padT + plotH / 2})">Índice de Planificación (I_plan)</text>`;

    // Order so highlights render on top
    const ordered = [...pts].sort((a, b) => {
      const rank = (p) => (p.is_huanuco ? 4 : p.is_top5 ? 3 : p.is_artifact ? 2 : showcaseIds.has(p.id) ? 1 : 0);
      return rank(a) - rank(b);
    });

    ordered.forEach((p, idx) => {
      const cx = sx(p.m10);
      const cy = sy(p.i_plan);
      let fill = "#5aa9e6", r = 4.3, stroke = "none", sw = 0;
      if (p.regime.startsWith("Ejecucion") || p.regime.startsWith("Tally")) fill = "#38b889";
      else if (p.regime === "Planificacion Fuerte") fill = "#e6b34a";
      else if (p.regime === "Planificacion Moderada") fill = "#d99b43";

      if (p.is_artifact) { fill = "#e26d5a"; r = 6.2; stroke = "#fff"; sw = 1.4; }
      if (p.is_top5) { fill = "#e6b34a"; r = 7.2; stroke = "#fff"; sw = 1.8; }
      if (p.is_huanuco) { fill = "#e26d5a"; r = 9.5; stroke = "#ffd166"; sw = 2.6; }

      out += `<circle class="s-dot" data-idx="${idx}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r}" fill="${fill}" fill-opacity="${p.is_top5 || p.is_huanuco || p.is_artifact ? 0.96 : 0.72}" stroke="${stroke}" stroke-width="${sw}" style="cursor:${showcaseIds.has(p.id) ? "pointer" : "default"};"/>`;

      if (p.is_huanuco || p.is_top5 || p.id === "QU0131" || p.id === "QU0442" || (p.is_artifact && showArtifactsInScatter && (p.id === "QU0434" || p.id === "QU0568"))) {
        const dx = p.m10 > 85 ? -10 : 9;
        const anchor = p.m10 > 85 ? "end" : "start";
        const dy = p.id === "QU0184" ? 13 : -6;
        out += `<text x="${(cx + dx).toFixed(1)}" y="${(cy + dy).toFixed(1)}" text-anchor="${anchor}" fill="var(--ink)" font-size="11" font-weight="800">${p.id}${p.is_huanuco ? " ★" : ""}</text>`;
      }
    });

    svg.innerHTML = out;

    svg.querySelectorAll(".s-dot").forEach((el) => {
      const p = ordered[Number(el.dataset.idx)];
      el.addEventListener("mousemove", (ev) => {
        const rect = svg.parentElement.getBoundingClientRect();
        tip.style.display = "block";
        tip.style.left = Math.min(rect.width - 250, ev.clientX - rect.left + 14) + "px";
        tip.style.top = Math.max(8, ev.clientY - rect.top - 10) + "px";
        tip.innerHTML = `
          <div style="font-weight:800;"><code>${p.id}</code> · ${p.alias}</div>
          <div class="small">${p.site} (${p.region})</div>
          <div style="margin-top:5px;">
            I_plan: <strong>${p.i_plan}</strong> · m10: <strong>${p.m10}%</strong> · m20: <strong>${p.m20}%</strong><br/>
            Benford p: <strong>${p.p_benf}</strong> · n≥10: ${p.n_ge10}<br/>
            Régimen: <strong>${p.regime}</strong>
            ${showcaseIds.has(p.id) ? '<div style="color:var(--gold);margin-top:4px;font-weight:700;">Clic para abrir cuerda por cuerda →</div>' : ""}
          </div>`;
      });
      el.addEventListener("mouseleave", () => { tip.style.display = "none"; });
      if (showcaseIds.has(p.id)) {
        el.addEventListener("click", () => {
          activeSpecimenId = p.id;
          activeHighlightIdx = 0;
          renderVisualizer();
          switchView("visualizer");
        });
      }
    });
  }

  function renderTop5Cards() {
    const top5Specs = ["QU0552", "QU0184", "QU0242", "QU0051", "QU0032"].map((id) => D.specimens.find((s) => s.id === id));
    const badges = ["FWER 0.0127", "18/18 sens.", "18/18 · Sierra", "10/18 · m10 89%", "Triple cerradura"];
    document.getElementById("top5Cards").innerHTML = top5Specs
      .map(
        (s, i) => `
        <div class="card gold" style="display:flex; flex-direction:column; justify-content:space-between; gap:10px;">
          <div>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
              <strong>#${i + 1} <code>${s.id}</code></strong>
              <span class="pill gold">${badges[i]}</span>
            </div>
            <div class="small" style="margin-bottom:6px;">${s.alias} · ${s.site}</div>
            <p class="small" style="margin:0; color:var(--ink);">${s.summary}</p>
          </div>
          <button class="btn primary open-spec" data-id="${s.id}" style="width:100%;">Inspeccionar quipu →</button>
        </div>`
      )
      .join("");
    document.querySelectorAll(".open-spec").forEach((b) => {
      b.addEventListener("click", () => {
        activeSpecimenId = b.dataset.id;
        activeHighlightIdx = 0;
        renderVisualizer();
        switchView("visualizer");
      });
    });
  }

  // ---------- VIEW 3: VISUALIZADOR DE QUIPUS ----------
  function colorSwatch(code) {
    const c = (code || "").toUpperCase();
    if (!c || c === "?") return "#7a8291";
    if (c.includes(":")) return "url(#pat-barber)";
    if (c.includes("-")) return "url(#pat-mottled)";
    if (c.startsWith("W")) return "#f3eee0";
    if (c.startsWith("KB") || c.startsWith("DB")) return "#4d311f";
    if (c.startsWith("MB") || c.startsWith("B")) return "#8e5c36";
    if (c.startsWith("AB") || c.startsWith("LB") || c.startsWith("YB")) return "#c79e69";
    if (c.startsWith("BL")) return "#3c78b5";
    if (c.startsWith("GG") || c.startsWith("G")) return "#4c8559";
    if (c.startsWith("R")) return "#b94c3c";
    return "#9a8f80";
  }

  function renderSpecimenPills() {
    const el = document.getElementById("specimenPills");
    el.innerHTML = D.specimens
      .map(
        (s) => `<button class="spec-pill ${s.id === activeSpecimenId ? "active" : ""}" data-id="${s.id}">
          <code>${s.id}</code> · ${s.role.split("·")[0].trim()}
        </button>`
      )
      .join("");
    el.querySelectorAll(".spec-pill").forEach((b) => {
      b.addEventListener("click", () => {
        activeSpecimenId = b.dataset.id;
        activeHighlightIdx = 0;
        renderVisualizer();
      });
    });
  }

  function renderVisualizer() {
    renderSpecimenPills();
    const spec = D.specimens.find((s) => s.id === activeSpecimenId) || D.specimens[0];
    document.getElementById("specTitle").innerHTML = `<code>${spec.id}</code> (${spec.alias}) — ${spec.role}`;
    document.getElementById("specSubtitle").textContent = `${spec.site} (${spec.region}) · ${spec.summary}`;
    document.getElementById("specBadges").innerHTML = `
      <span class="pill blue">${spec.n_l1} cuerdas L1</span>
      <span class="pill purple">${spec.n_l2} subsidiarias L2</span>
    `;

    // Highlights bar
    const hlBar = document.getElementById("specHighlights");
    const hls = [{ label: "Ver todas las cuerdas", orders: [] }, ...(spec.highlights || [])];
    if (activeHighlightIdx >= hls.length) activeHighlightIdx = 0;
    hlBar.innerHTML = hls
      .map(
        (h, i) => `<button class="hl-btn ${i === activeHighlightIdx ? "active" : ""}" data-hi="${i}">${h.label}</button>`
      )
      .join("");
    hlBar.querySelectorAll(".hl-btn").forEach((b) => {
      b.addEventListener("click", () => {
        activeHighlightIdx = Number(b.dataset.hi);
        renderVisualizer();
      });
    });

    const activeOrders = new Set(hls[activeHighlightIdx].orders || []);
    const hasFilter = activeOrders.size > 0;

    // Build SVG quipu
    const cords = spec.cords;
    const maxVal = Math.max(10, ...cords.map((c) => c.v || 0));
    let x = 28;
    const positions = [];
    for (let i = 0; i < cords.length; i++) {
      const c = cords[i];
      if (i > 0 && cords[i - 1].g !== c.g) {
        const extra = cords[i - 1].sp && cords[i - 1].sp >= 3 ? 28 : 16;
        x += extra;
      }
      positions.push(x);
      x += 22;
    }
    const svgW = Math.max(760, x + 30);
    const svg = document.getElementById("quipuSvg");
    svg.setAttribute("width", svgW);
    svg.setAttribute("viewBox", `0 0 ${svgW} 310`);

    let out = `
      <defs>
        <pattern id="pat-barber" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="3" height="6" fill="#f3eee0"/>
          <rect x="3" width="3" height="6" fill="#4d311f"/>
        </pattern>
        <pattern id="pat-mottled" width="6" height="6" patternUnits="userSpaceOnUse">
          <rect width="6" height="6" fill="#c79e69"/>
          <circle cx="2" cy="2" r="1.4" fill="#4d311f"/>
          <circle cx="5" cy="5" r="1.2" fill="#f3eee0"/>
        </pattern>
      </defs>
      <line x1="14" y1="36" x2="${svgW - 14}" y2="36" stroke="#b99c72" stroke-width="5" stroke-linecap="round"/>
    `;

    // Group brackets
    let gStart = 0;
    for (let i = 0; i <= cords.length; i++) {
      if (i === cords.length || (i > 0 && cords[i].g !== cords[i - 1].g)) {
        const x1 = positions[gStart] - 6;
        const x2 = positions[i - 1] + 6;
        const gid = cords[gStart].g;
        const gSum = cords.slice(gStart, i).reduce((acc, c) => acc + (c.v || 0), 0);
        out += `<line x1="${x1}" y1="18" x2="${x2}" y2="18" stroke="var(--muted)" stroke-width="1"/>`;
        out += `<text x="${(x1 + x2) / 2}" y="13" text-anchor="middle" fill="var(--muted)" font-size="9.5" font-weight="700">G${gid} (${gSum})</text>`;
        gStart = i;
      }
    }

    cords.forEach((c, idx) => {
      const cx = positions[idx];
      const isHl = !hasFilter || activeOrders.has(c.o);
      const opacity = isHl ? 1 : 0.2;
      const len = c.v === null ? 75 : 58 + (Math.log10(Math.max(1, c.v) + 1) / Math.log10(maxVal + 1)) * 165;
      const fill = colorSwatch(c.c);
      const isBlank = c.v === null;

      out += `<g class="q-cord" data-idx="${idx}" opacity="${opacity}" style="cursor:pointer;">`;
      // Invisible wider hit area
      out += `<rect x="${cx - 9}" y="34" width="18" height="${len + 26}" fill="transparent"/>`;
      // Attachment dot (R=jade, V=blue, none=gold)
      const attCol = c.att === "R" ? "#38b889" : c.att === "V" ? "#5aa9e6" : "#b99c72";
      out += `<circle cx="${cx}" cy="36" r="4.2" fill="${attCol}" stroke="#111" stroke-width="0.8"/>`;

      if (isBlank) {
        out += `<line x1="${cx}" y1="40" x2="${cx}" y2="${40 + len}" stroke="#8d96a6" stroke-width="2.5" stroke-dasharray="4 4"/>`;
      } else {
        out += `<rect x="${cx - 3}" y="40" width="6" height="${len}" rx="3" fill="${fill}" stroke="${isHl && hasFilter ? "#ffd166" : "rgba(0,0,0,0.45)"}" stroke-width="${isHl && hasFilter ? 1.8 : 0.8}"/>`;
        // Decorative decimal knot bands
        const digits = String(c.v).length;
        for (let k = 0; k < Math.min(4, digits); k++) {
          const ky = 56 + ((len - 28) * (k + 1)) / (Math.min(4, digits) + 1);
          out += `<circle cx="${cx}" cy="${ky.toFixed(1)}" r="3.6" fill="#181512" stroke="#e6b34a" stroke-width="1"/>`;
        }
      }

      // Subsidiaries branching out
      if (c.subs && c.subs.length > 0) {
        const subCount = Math.min(c.subs.length, 4);
        for (let si = 0; si < subCount; si++) {
          const sy = 58 + si * 18;
          const sc = colorSwatch(c.subs[si].c);
          out += `<line x1="${cx + 3}" y1="${sy}" x2="${cx + 12}" y2="${sy + 14}" stroke="${sc.startsWith("url") ? "#e6b34a" : sc}" stroke-width="2.2"/>`;
        }
        out += `<circle cx="${cx + 10}" cy="52" r="5" fill="var(--purple)"/>`;
        out += `<text x="${cx + 10}" y="55" text-anchor="middle" fill="#fff" font-size="7.5" font-weight="800">${c.subs.length}</text>`;
      }

      // Value label below cord
      const lbl = c.v === null ? "∅" : c.v >= 10000 ? (c.v / 1000).toFixed(1) + "k" : String(c.v);
      out += `<text x="${cx}" y="${40 + len + 14}" text-anchor="middle" fill="var(--ink)" font-size="9" font-weight="700">${lbl}</text>`;
      out += `<text x="${cx}" y="${40 + len + 25}" text-anchor="middle" fill="var(--muted)" font-size="8">#${c.o}</text>`;
      out += `</g>`;
    });

    svg.innerHTML = out;

    function showCord(c) {
      const subsHtml =
        c.subs && c.subs.length
          ? `<div style="margin-top:10px;"><strong>Subsidiarias L2 (${c.subs.length}):</strong><div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:5px;">` +
            c.subs.map((s) => `<span class="pill purple">${s.v === null ? "NULL" : s.v} (${s.c})</span>`).join("") +
            `</div></div>`
          : `<div class="small" style="margin-top:8px;">Sin subsidiarias L2.</div>`;

      document.getElementById("cordInspector").innerHTML = `
        <div style="font-size:15px; font-weight:800; color:var(--ink); margin-bottom:6px;">
          Cuerda #${c.o} · Valor: <span style="color:var(--gold);">${c.v === null ? "NULL (no_knots)" : c.v.toLocaleString("es-PE")}</span>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; font-size:12.5px;">
          <div>Grupo OKR: <strong>G${c.g}</strong></div>
          <div>Color: <code>${c.c}</code></div>
          <div>Anclaje R/V: <strong>${c.att || "n/d"}</strong></div>
          <div>Dirección S/Z: <strong>${c.sz || "n/d"}</strong></div>
          <div>Terminación: <strong>${c.term || "intacta/nd"}</strong></div>
          <div>Gap grupo: <strong>${c.sp !== null ? c.sp + " cm" : "—"}</strong></div>
        </div>
        ${subsHtml}
      `;
    }

    svg.querySelectorAll(".q-cord").forEach((el) => {
      const c = cords[Number(el.dataset.idx)];
      el.addEventListener("mouseenter", () => showCord(c));
      el.addEventListener("click", () => showCord(c));
    });
    if (cords.length) {
      const firstHl = cords.find((c) => activeOrders.has(c.o)) || cords[0];
      showCord(firstHl);
    }

    // Compare Huánuco box
    const cmpBox = document.getElementById("huanucoCompareBox");
    if (compareHuanuco && spec.id !== "QU1001") {
      const h = D.specimens.find((s) => s.id === "QU1001");
      cmpBox.style.display = "block";
      cmpBox.innerHTML = `
        <h3 style="margin-bottom:6px; color:var(--gold);">Referencia Huánuco (<code>QU1001</code>)</h3>
        <div class="small">
          <strong>26 cuerdas L1 · 2 subs BL · 7 grupos · Suma 4,028</strong><br/>
          • Apertura: <code>#1=400 W</code>, <code>#2=400 W:KB</code><br/>
          • Pares simétricos: <code>150/150</code>, <code>200/200</code>, <code>40/40</code><br/>
          • Ratios: <code>120:60</code> (2:1), <code>400:40</code> (10:1)<br/>
          • Cierre: <code>#25=500 W</code>, <code>#26=500 W:KB</code>
        </div>`;
    } else {
      cmpBox.style.display = "none";
    }
  }

  document.getElementById("compareHuanucoBtn").addEventListener("click", (e) => {
    compareHuanuco = !compareHuanuco;
    e.target.classList.toggle("active", compareHuanuco);
    renderVisualizer();
  });

  // ---------- VIEW 4: NETWORKS, 24 PAIRS & 42 TEMPLATES ----------
  const netTabs = document.querySelectorAll("#networkSubtabs .spec-pill");
  netTabs.forEach((b) => {
    b.addEventListener("click", () => {
      activeNetTab = b.dataset.net;
      netTabs.forEach((x) => x.classList.toggle("active", x.dataset.net === activeNetTab));
      renderNetworkStage();
    });
  });

  function renderNetworkStage() {
    const stage = document.getElementById("networkStage");
    if (activeNetTab === "incahuasi") {
      const inc = D.networks.incahuasi;
      stage.innerHTML = `
        <div class="grid-2">
          <div class="card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
              <h2>${inc.title}</h2>
              <span class="pill purple">${inc.badge}</span>
            </div>
            <div style="display:flex; flex-direction:column; gap:12px; margin-top:12px;">
              ${inc.chains
                .map(
                  (ch, idx) => `
                <div class="card sub ${idx === 1 ? "gold" : ""}">
                  <h3 style="color:${idx === 1 ? "var(--gold)" : "var(--blue)"};">${ch.name}</h3>
                  <div class="small" style="margin-bottom:8px;"><strong>Libro de detalle (m=9):</strong> <code>${ch.source}</code></div>
                  ${ch.targets
                    .map(
                      (t) => `<div style="padding:7px 10px; border-left:3px solid ${idx === 1 ? "var(--jade)" : "var(--gold)"}; background:var(--surface); border-radius:0 8px 8px 0; margin-bottom:6px; font-size:12.5px;">
                        <strong>→ <code>${t.id}</code>:</strong> ${t.rel}
                      </div>`
                    )
                    .join("")}
                </div>`
                )
                .join("")}
            </div>
          </div>
          <div class="card">
            <h2>Impuestos / deducciones fijas verificadas (<code>a − d = c</code>)</h2>
            <p class="small" style="margin-top:0;">Exclusivas de Incahuasi en todo Open Quipu: <strong>6/29 (20.7%) vs 0/558 (0.0%)</strong> en el resto del corpus (Fisher <code>p = 8.58×10⁻⁹</code>).</p>
            <div class="table-wrap">
              <table>
                <thead><tr><th>Quipu</th><th>Deducción <code>d</code></th><th>Tripletas</th><th>p nulo</th><th>Ejemplos verificados</th></tr></thead>
                <tbody>
                  ${inc.deductions
                    .map(
                      (x) => `<tr>
                        <td><code>${x.id}</code></td>
                        <td><span class="pill terra">−${x.d}</span></td>
                        <td>${x.triples}</td>
                        <td><strong>${x.p}</strong></td>
                        <td class="small"><code>${x.example}</code></td>
                      </tr>`
                    )
                    .join("")}
                </tbody>
              </table>
            </div>
            <div style="margin-top:12px;">
              <button class="btn primary" id="jump488">Abrir QU0488 (−15) cuerda por cuerda →</button>
            </div>
          </div>
        </div>`;
      document.getElementById("jump488").addEventListener("click", () => {
        activeSpecimenId = "QU0488";
        activeHighlightIdx = 1;
        renderVisualizer();
        switchView("visualizer");
      });
    } else if (activeNetTab === "puruchuco") {
      const p = D.networks.puruchuco;
      stage.innerHTML = `
        <div class="card">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
            <h2>${p.title}</h2>
            <span class="pill jade">${p.badge}</span>
          </div>
          <p class="small" style="margin-top:0;">Validación ciega del algoritmo: sin etiquetar previamente los niveles de Urton &amp; Brezine (2005), el detector reconstruye los 3 niveles exactos y los 2 pares espejo horizontales.</p>
          <div class="grid-2" style="align-items:center;">
            <svg viewBox="0 0 520 260" style="width:100%; height:auto; background:var(--surface-2); border-radius:12px; padding:8px;">
              <defs>
                <marker id="pa" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="#e6b34a"/>
                </marker>
              </defs>
              <rect x="155" y="14" width="210" height="48" rx="10" fill="rgba(90,169,230,0.18)" stroke="#5aa9e6" stroke-width="1.6"/>
              <text x="260" y="34" text-anchor="middle" fill="var(--ink)" font-size="12.5" font-weight="800">Nivel I · QU0287 (UR063)</text>
              <text x="260" y="51" text-anchor="middle" fill="var(--muted)" font-size="11">6 secciones × 16 cuerdas</text>

              <line x1="215" y1="62" x2="145" y2="104" stroke="#e6b34a" stroke-width="1.8" marker-end="url(#pa)"/>
              <line x1="305" y1="62" x2="375" y2="104" stroke="#e6b34a" stroke-width="1.8" marker-end="url(#pa)"/>
              <text x="260" y="88" text-anchor="middle" fill="#e6b34a" font-size="10.5" font-weight="700">plegado 6→3 (9–10/14 cols exactas · p=0.001)</text>

              <rect x="24" y="108" width="205" height="48" rx="10" fill="rgba(230,179,74,0.18)" stroke="#e6b34a" stroke-width="1.6"/>
              <text x="126" y="128" text-anchor="middle" fill="var(--ink)" font-size="12.5" font-weight="800">Nivel II · QU0288 (UR064)</text>
              <text x="126" y="145" text-anchor="middle" fill="var(--muted)" font-size="11">3 secciones × 16 cuerdas</text>

              <rect x="291" y="108" width="205" height="48" rx="10" fill="rgba(230,179,74,0.18)" stroke="#e6b34a" stroke-width="1.6"/>
              <text x="393" y="128" text-anchor="middle" fill="var(--ink)" font-size="12.5" font-weight="800">Nivel II · QU0292 (UR068)</text>
              <text x="393" y="145" text-anchor="middle" fill="var(--muted)" font-size="11">3×16 · color 100% por col.</text>

              <line x1="229" y1="132" x2="291" y2="132" stroke="#e6b34a" stroke-dasharray="4 3" stroke-width="1.6"/>
              <text x="260" y="125" text-anchor="middle" fill="#e6b34a" font-size="10" font-weight="800">r = 1.00</text>

              <line x1="126" y1="156" x2="126" y2="196" stroke="#38b889" stroke-width="2" marker-end="url(#pa)"/>
              <line x1="393" y1="156" x2="393" y2="196" stroke="#38b889" stroke-width="2" marker-end="url(#pa)"/>
              <text x="260" y="182" text-anchor="middle" fill="#38b889" font-size="11" font-weight="800">14 / 14 (100%) columnas exactas · 5.2× máx nulo</text>

              <rect x="24" y="200" width="205" height="48" rx="10" fill="rgba(56,184,137,0.18)" stroke="#38b889" stroke-width="1.6"/>
              <text x="126" y="220" text-anchor="middle" fill="var(--ink)" font-size="12.5" font-weight="800">Nivel III · QU0290 (UR066)</text>
              <text x="126" y="237" text-anchor="middle" fill="var(--muted)" font-size="11">Consolidado (Σ = 3,325)</text>

              <rect x="291" y="200" width="205" height="48" rx="10" fill="rgba(56,184,137,0.18)" stroke="#38b889" stroke-width="1.6"/>
              <text x="393" y="220" text-anchor="middle" fill="var(--ink)" font-size="12.5" font-weight="800">Nivel III · QU0291 (UR067)</text>
              <text x="393" y="237" text-anchor="middle" fill="var(--muted)" font-size="11">Consolidado (Σ = 3,481)</text>

              <line x1="229" y1="224" x2="291" y2="224" stroke="#38b889" stroke-dasharray="4 3" stroke-width="1.6"/>
              <text x="260" y="217" text-anchor="middle" fill="#38b889" font-size="10" font-weight="800">16/16 exactos</text>
            </svg>
            <div class="table-wrap" style="margin:0;">
              <table>
                <thead><tr><th>Vínculo</th><th>Tipo</th><th>Evidencia (control nulo)</th></tr></thead>
                <tbody>
                  ${p.edges
                    .map(
                      (e) => `<tr>
                        <td><code>${e.from} → ${e.to}</code></td>
                        <td><span class="pill ${e.kind === "fold" ? "jade" : "gold"}">${e.kind === "fold" ? "Plegado suma" : "Espejo"}</span></td>
                        <td class="small">${e.label}</td>
                      </tr>`
                    )
                    .join("")}
                </tbody>
              </table>
            </div>
          </div>
        </div>`;
    } else if (activeNetTab === "pairs") {
      const pr = D.networks.pairs;
      stage.innerHTML = `
        <div class="card">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px;">
            <h2>Red de ${pr.total_verified} Pares Físicos Duplicados ("Checks &amp; Balances")</h2>
            <div style="display:flex; gap:6px; flex-wrap:wrap;">
              <span class="pill jade">RR intra-sitio = ${pr.rr_intrasite}× (p = ${pr.p_perm})</span>
              <span class="pill blue">Acuerdo de color: ${pr.color_agreement_range}</span>
            </div>
          </div>
          <p class="small" style="margin-top:0;"><strong>Descubrimiento clave (H-010):</strong> las copias paralelas reproducen fielmente los <strong>NÚMEROS</strong> (sin invertir <code>R/V</code> ni <code>S/Z</code>), pero <strong>casi no preservan el color (0%–31%)</strong> — prueba empírica de §4.1 de la presentación.</p>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Par físico</th><th>Alcance</th><th>Museos / Procedencia</th><th>r</th><th>Coincidencia</th><th>Color</th><th>Hallazgo forense</th></tr></thead>
              <tbody>
                ${pr.items
                  .map(
                    (it) => `<tr>
                      <td><code>${it.pair}</code></td>
                      <td><span class="pill ${it.scope.includes("Nuevo") ? "purple" : it.scope.includes("Trans") ? "gold" : "blue"}">${it.scope}</span></td>
                      <td>${it.museums}</td>
                      <td><strong>${it.r.toFixed(4)}</strong></td>
                      <td class="small">${it.exact}</td>
                      <td><strong>${it.color_match}</strong></td>
                      <td class="small">${it.note}</td>
                    </tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>`;
    } else {
      const t42 = D.networks.templates42;
      stage.innerHTML = `
        <div class="card">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
            <h2>Anatomía operativa de las 42 Plantillas Proporcionales Repetidas (H-009 + H-012)</h2>
            <span class="pill jade">42 / 119 fichas · FWER = 0.0062 (Top 10)</span>
          </div>
          <p class="small" style="margin-top:0;">En el 35.3% de las fichas evaluables, los grupos internos repiten la misma plantilla proporcional posicional (manteniendo fija la suma de cada grupo en el nulo). Además 16/42 tienen seriado cromático estricto por columna (<code>p ≤ 0.01</code>).</p>
          <div style="margin-top:14px;">
            ${t42
              .map(
                (t) => `
              <div class="funnel-row" style="grid-template-columns:260px 1fr 80px;">
                <div><strong>${t.type}</strong><div class="small">${t.examples}</div></div>
                <div class="bar-bg"><div class="bar-fill" style="width:${Math.max(8, t.pct * 1.45)}%; background:var(--gold);"></div></div>
                <div style="text-align:right; font-weight:800;">${t.count} <span class="small">(${t.pct}%)</span></div>
              </div>`
              )
              .join("")}
          </div>
        </div>`;
    }
  }

  // ---------- VIEW 5: GRAMATICA IMPERIAL + SIERRA VS COSTA ----------
  const gBtns = document.querySelectorAll("#grammarFilters .spec-pill");
  gBtns.forEach((b) => {
    b.addEventListener("click", () => {
      grammarFilter = b.dataset.gf;
      gBtns.forEach((x) => x.classList.toggle("active", x.dataset.gf === grammarFilter));
      renderGrammar();
    });
  });

  function renderGrammar() {
    const rules = D.grammar.rules.filter((r) => grammarFilter === "all" || r.scope === grammarFilter || (grammarFilter === "PAN-IMPERIAL" && r.scope === "Pan-corpus"));
    document.getElementById("grammarRulesList").innerHTML = rules
      .map(
        (r) => `
        <div class="card sub" style="margin-bottom:10px; padding:12px 14px;">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
            <div><strong>${r.name}</strong> · <span class="small">${r.role}</span></div>
            <span class="pill ${r.scope === "PAN-IMPERIAL" || r.scope === "Pan-corpus" ? "jade" : "gold"}">${r.scope}</span>
          </div>
          <div style="display:flex; gap:14px; flex-wrap:wrap; margin:6px 0; font-size:12.5px;">
            <span><strong>Costa:</strong> ${r.costa}</span>
            <span><strong>Sierra:</strong> ${r.sierra}</span>
          </div>
          <div class="small">${r.note}</div>
        </div>`
      )
      .join("");

    document.getElementById("sierraCostaBars").innerHTML = D.grammar.sierra_vs_costa
      .map((row) => {
        const maxV = Math.max(row.sierra, row.costa, 1);
        const wS = Math.round((row.sierra / maxV) * 100);
        const wC = Math.round((row.costa / maxV) * 100);
        return `
          <div style="margin-bottom:12px;">
            <div style="display:flex; justify-content:space-between; font-size:12.5px; margin-bottom:4px;">
              <strong>${row.metric}</strong>
              <span class="pill ${row.highlight ? "jade" : "blue"}">q = ${row.q}</span>
            </div>
            <div style="display:grid; grid-template-columns:62px 1fr 56px; align-items:center; gap:8px; margin-bottom:3px;">
              <span class="small">Sierra</span>
              <div class="bar-bg" style="height:12px;"><div class="bar-fill" style="width:${wS}%; background:var(--purple);"></div></div>
              <strong style="font-size:12px; text-align:right;">${row.sierra}${row.unit === "%" ? "%" : ""}</strong>
            </div>
            <div style="display:grid; grid-template-columns:62px 1fr 56px; align-items:center; gap:8px;">
              <span class="small">Costa</span>
              <div class="bar-bg" style="height:12px;"><div class="bar-fill" style="width:${wC}%; background:var(--gold);"></div></div>
              <strong style="font-size:12px; text-align:right;">${row.costa}${row.unit === "%" ? "%" : ""}</strong>
            </div>
          </div>`;
      })
      .join("");
  }

  // Initial render
  renderAuditor();
  renderMirages();
  renderScatter();
  renderTop5Cards();
  renderVisualizer();
  renderNetworkStage();
  renderGrammar();
})();
