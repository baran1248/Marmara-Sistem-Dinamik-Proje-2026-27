/* ME3021 Canlı Malzeme Bulucu & Alternatif Parça Optimizatörü — app.js */
(() => {
  'use strict';

  const THEME_KEY = 'me3021_bom_theme_v2';
  const state = {
    catalog: null,
    topology: 'handout_l272', // 'handout_l272' | 'alt_pushpull'
    mode: 'global',           // 'global' | 'single' | 'parts_only'
    qtyMode: 'min',           // 'min' | 'rec'
    maxTier: 2,               // 0 | 1 | 2
    focusedStoreId: null,     // Tek mağaza karşılaştırmadan seçilen mağaza
    storeCfg: {},             // { storeId: { enabled, shipping_tl, free_shipping_tl } }
    overrides: {},            // { slotId: "store_id:product_id" }
    activePlan: null,
  };

  function getActiveSlots() {
    if (!state.catalog) return [];
    return state.catalog.slots.filter(
      (s) => !s.topology || s.topology === 'shared' || s.topology === state.topology
    );
  }

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  function esc(str) {
    return String(str ?? '')
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;')
      .replaceAll('"', '&quot;')
      .replaceAll("'", '&#39;');
  }

  function fmtTL(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return '—';
    return `${Number(val).toFixed(2).replace('.', ',')} TL`;
  }

  function showToast(msg) {
    const el = $('#toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove('show'), 2600);
  }

  /* Tema (modern-web-guidance: dark-mode, default light) */
  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY) || 'light';
    applyTheme(saved);
    $('#btn-theme').addEventListener('click', () => {
      const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      localStorage.setItem(THEME_KEY, next);
      applyTheme(next);
    });
  }

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    const btn = $('#btn-theme');
    if (btn) btn.textContent = theme === 'dark' ? '☀️' : '🌙';
    const meta = $('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', theme === 'dark' ? '#080d1a' : '#f4f6fb');
  }

  /* Dialog closedby fallback (Safari / eski tarayıcılar) */
  function initDialogFallback() {
    const dialog = $('#offer-dialog');
    if (!dialog) return;
    if (!('closedBy' in HTMLDialogElement.prototype)) {
      const outside = (e) => {
        const r = dialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      let pressedOutside = false;
      dialog.addEventListener('pointerdown', (e) => { pressedOutside = outside(e); });
      dialog.addEventListener('pointerup', (e) => {
        if (pressedOutside && outside(e)) dialog.close();
      });
    }
    dialog.addEventListener('close', () => {
      dialog.returnValue = '';
    });
  }

  /* Veri Yükleme: HTTP üzerinde fetch('./data/catalog.json'), file:// için catalog.js fallback */
  async function loadCatalog() {
    if (location.protocol !== 'file:') {
      try {
        const res = await fetch(`./data/catalog.json?v=${Date.now()}`, { cache: 'no-store' });
        if (res.ok) return await res.json();
      } catch (_err) {
        /* fallback below */
      }
    }
    if (window.__ME3021_CATALOG__) return window.__ME3021_CATALOG__;
    throw new Error('Katalog verisi (catalog.json / catalog.js) bulunamadı.');
  }

  function getOfferKey(o) {
    return `${o.store_id}:${o.product_id}`;
  }

  function buildOfferIndex(catalog) {
    const map = new Map();
    for (const offers of Object.values(catalog.offers_by_slot || {})) {
      for (const o of offers) map.set(getOfferKey(o), o);
    }
    return map;
  }

  function lineCost(offer) {
    return state.qtyMode === 'min' ? offer.line_total_min_tl : offer.line_total_rec_tl;
  }

  function linePacks(offer) {
    return state.qtyMode === 'min' ? offer.packs_min : offer.packs_rec;
  }

  function lineQty(offer) {
    return state.qtyMode === 'min' ? offer.qty_min : offer.qty_rec;
  }

  /* 2^N - 1 Kesin Global Optimizer (Python fetch_prices.py ile birebir aynı mantık) */
  function evaluateSubset(subsetIds, offerIndex) {
    const subsetSet = new Set(subsetIds);
    const chosen = {};
    const storeSubtotals = {};
    let partsTotal = 0;
    let found = 0;
    let altCount = 0;

    const activeSlots = getActiveSlots();
    for (const slot of activeSlots) {
      const ovKey = state.overrides[slot.id];
      if (ovKey && offerIndex.has(ovKey)) {
        const o = offerIndex.get(ovKey);
        chosen[slot.id] = o;
        found += 1;
        const c = lineCost(o);
        partsTotal += c;
        storeSubtotals[o.store_id] = (storeSubtotals[o.store_id] || 0) + c;
        if (o.is_alternative) altCount += 1;
        continue;
      }

      const cands = (state.catalog.offers_by_slot[slot.id] || []).filter(
        (o) => o.in_stock && subsetSet.has(o.store_id) && o.tier <= state.maxTier
      );
      if (!cands.length) {
        chosen[slot.id] = null;
        continue;
      }
      cands.sort((a, b) => (lineCost(a) - lineCost(b)) || (a.tier - b.tier) || (a.price_tl - b.price_tl));
      const best = cands[0];
      chosen[slot.id] = best;
      found += 1;
      const c = lineCost(best);
      partsTotal += c;
      storeSubtotals[best.store_id] = (storeSubtotals[best.store_id] || 0) + c;
      if (best.is_alternative) altCount += 1;
    }

    const shippingBreakdown = {};
    let shippingTotal = 0;
    for (const [stId, sub] of Object.entries(storeSubtotals)) {
      const cfg = state.storeCfg[stId];
      const ship = (sub >= cfg.free_shipping_tl) ? 0 : cfg.shipping_tl;
      shippingBreakdown[stId] = ship;
      shippingTotal += ship;
    }

    const storeIds = Object.keys(storeSubtotals).sort();
    return {
      storeIds,
      found,
      totalSlots: activeSlots.length,
      partsTotal: Number(partsTotal.toFixed(2)),
      shippingTotal: Number(shippingTotal.toFixed(2)),
      grandTotal: Number((partsTotal + shippingTotal).toFixed(2)),
      storeSubtotals,
      shippingBreakdown,
      chosen,
      altCount,
    };
  }

  function computePlans() {
    const offerIndex = buildOfferIndex(state.catalog);
    const enabledStores = state.catalog.stores.filter((s) => state.storeCfg[s.id]?.enabled).map((s) => s.id);

    // Tüm tek mağaza planları (karşılaştırma şeridi için)
    const singlePlans = state.catalog.stores.map((s) => ({
      store: s,
      plan: evaluateSubset([s.id], offerIndex),
    }));
    singlePlans.sort((a, b) => (b.plan.found - a.plan.found) || (a.plan.grandTotal - b.plan.grandTotal));

    let active;
    if (state.mode === 'single') {
      if (state.focusedStoreId) {
        active = evaluateSubset([state.focusedStoreId], offerIndex);
      } else {
        const enabledSingles = singlePlans.filter((x) => state.storeCfg[x.store.id]?.enabled);
        active = (enabledSingles[0] || singlePlans[0]).plan;
      }
    } else if (state.mode === 'parts_only') {
      active = evaluateSubset(enabledStores, offerIndex);
    } else {
      // Exact 2^N - 1 global search
      let best = null;
      const n = enabledStores.length;
      const totalMasks = 1 << n;
      for (let mask = 1; mask < totalMasks; mask++) {
        const sub = [];
        for (let i = 0; i < n; i++) {
          if (mask & (1 << i)) sub.push(enabledStores[i]);
        }
        const cand = evaluateSubset(sub, offerIndex);
        if (!best) {
          best = cand;
        } else {
          const better =
            cand.found > best.found ||
            (cand.found === best.found && cand.grandTotal < best.grandTotal) ||
            (cand.found === best.found && cand.grandTotal === best.grandTotal && cand.storeIds.length < best.storeIds.length);
          if (better) best = cand;
        }
      }
      active = best || evaluateSubset([], offerIndex);
    }

    // Karşılaştırma için Tier 0 (sadece orijinal) planı
    const prevTier = state.maxTier;
    const prevOv = state.overrides;
    state.maxTier = 0;
    state.overrides = {};
    const tier0Plan = evaluateSubset(enabledStores, offerIndex);
    state.maxTier = prevTier;
    state.overrides = prevOv;

    return { active, singlePlans, tier0Plan, offerIndex };
  }

  function renderShippingSettings() {
    const grid = $('#shipping-settings');
    grid.innerHTML = state.catalog.stores.map((s) => {
      const cfg = state.storeCfg[s.id];
      return `
        <div class="ship-card">
          <label class="ship-toggle">
            <input type="checkbox" data-store-toggle="${esc(s.id)}" ${cfg.enabled ? 'checked' : ''} />
            <span><span class="store-dot" style="background:${esc(s.color)}"></span>${esc(s.name)}</span>
          </label>
          <div class="ship-inputs">
            <label>Kargo (TL)
              <input type="number" min="0" step="0.5" data-ship-fee="${esc(s.id)}" value="${cfg.shipping_tl}" />
            </label>
            <label>Ücretsiz Limit (TL)
              <input type="number" min="0" step="50" data-ship-free="${esc(s.id)}" value="${cfg.free_shipping_tl}" />
            </label>
          </div>
          <div class="muted" style="font-size:0.68rem;">${esc(s.shipping_verified_note || '')}</div>
        </div>
      `;
    }).join('');

    $$('[data-store-toggle]', grid).forEach((el) => {
      el.addEventListener('change', () => {
        state.storeCfg[el.dataset.storeToggle].enabled = el.checked;
        state.focusedStoreId = null;
        renderAll();
      });
    });
    $$('[data-ship-fee]', grid).forEach((el) => {
      el.addEventListener('input', () => {
        state.storeCfg[el.dataset.shipFee].shipping_tl = Math.max(0, Number(el.value) || 0);
        renderAll();
      });
    });
    $$('[data-ship-free]', grid).forEach((el) => {
      el.addEventListener('input', () => {
        state.storeCfg[el.dataset.shipFree].free_shipping_tl = Math.max(0, Number(el.value) || 0);
        renderAll();
      });
    });
  }

  function renderAll() {
    const { active, singlePlans, tier0Plan, offerIndex } = computePlans();
    state.activePlan = active;

    // Manuel seçim sıfırlama butonu
    const ovCount = Object.keys(state.overrides).length;
    const resetBtn = $('#btn-reset-overrides');
    resetBtn.classList.toggle('hidden', ovCount === 0);
    if (ovCount > 0) resetBtn.textContent = `↺ Manuel Seçimleri Sıfırla (${ovCount})`;

    // KPI Cards
    const storeNames = active.storeIds.map((id) => state.catalog.stores.find((s) => s.id === id)?.name || id);
    $('#kpi-grand').textContent = fmtTL(active.grandTotal);
    $('#kpi-stores').textContent = storeNames.length ? `${storeNames.length} mağaza: ${storeNames.join(', ')}` : 'Mağaza seçili değil';
    $('#kpi-parts').textContent = fmtTL(active.partsTotal);
    $('#kpi-shipping').textContent = `Kargo: ${fmtTL(active.shippingTotal)}`;
    $('#kpi-coverage').textContent = `${active.found} / ${active.totalSlots}`;
    $('#kpi-coverage-meta').textContent = active.found === active.totalSlots
      ? 'Tüm malzemeler stokta mevcut!'
      : `${active.totalSlots - active.found} parça için alternatif açın veya mağaza ekleyin`;
    $('#kpi-alts').textContent = `${active.altCount} parça`;
    if (state.maxTier > 0 && tier0Plan.found === active.found) {
      const diff = tier0Plan.grandTotal - active.grandTotal;
      $('#kpi-savings').textContent = diff > 0.01
        ? `Sadece orijinale göre ${fmtTL(diff)} tasarruf`
        : 'Orijinal (T0) fiyatına eşit / daha pahalı';
    } else if (tier0Plan.found < active.found) {
      $('#kpi-savings').textContent = `Alternatiflerle +${active.found - tier0Plan.found} eksik stok kapatıldı`;
    } else {
      $('#kpi-savings').textContent = 'Orijinal (T0) baz fiyat';
    }

    // Tek mağaza karşılaştırma şeridi
    $('#store-compare-strip').innerHTML = singlePlans.map(({ store, plan }) => {
      const isSelected = state.mode === 'single' && (state.focusedStoreId === store.id || (!state.focusedStoreId && active.storeIds[0] === store.id));
      return `
        <button type="button" class="store-chip ${isSelected ? 'selected' : ''}" data-pick-store="${esc(store.id)}">
          <span class="store-chip-top">
            <span><span class="store-dot" style="background:${esc(store.color)}"></span>${esc(store.name)}</span>
            <span class="muted">${plan.found}/${plan.totalSlots}</span>
          </span>
          <span class="store-chip-price">${fmtTL(plan.grandTotal)}</span>
          <span class="store-chip-sub">Parça ${fmtTL(plan.partsTotal)} + Kargo ${fmtTL(plan.shippingTotal)}</span>
        </button>
      `;
    }).join('');
    $$('[data-pick-store]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.mode = 'single';
        state.focusedStoreId = btn.dataset.pickStore;
        $$('[data-mode]').forEach((t) => t.classList.toggle('active', t.dataset.mode === 'single'));
        renderAll();
      });
    });

    // Topoloji karşılaştırma notu
    const topoNote = $('#topo-compare-note');
    const sp = state.catalog.summary_plans || {};
    if (topoNote && sp.handout_global_min_tier2 && sp.pushpull_global_min_tier2) {
      const hoT = sp.handout_global_min_tier2.grand_total_tl;
      const ppT = sp.pushpull_global_min_tier2.grand_total_tl;
      const diff = hoT - ppT;
      topoNote.textContent = state.topology === 'handout_l272'
        ? `🏛️ ME3021 Project Handout.pdf orijinal şeması (TL081 + L272M): ~${fmtTL(hoT)} · Push-Pull alternatifiyle fark: ${diff >= 0 ? fmtTL(diff) + ' daha ucuz' : fmtTL(-diff) + ' daha pahalı'}.`
        : `⚡ Handout'taki L272M yerine Push-Pull (TL082 + BD139/BD140) alternatifi aktif — bizim sipariş ettiğimiz sistem. Orijinal L272M devresine göre ~${diff >= 0 ? fmtTL(diff) + ' tasarruf' : fmtTL(-diff) + ' fark'}.`;
    }

    // Ana BOM Tablosu
    const tbody = $('#bom-tbody');
    tbody.innerHTML = getActiveSlots().map((slot, idx) => {
      const rowNo = idx + 1;
      const o = active.chosen[slot.id];
      const allCount = (state.catalog.offers_by_slot[slot.id] || []).length;
      const isManual = Boolean(state.overrides[slot.id]);
      const handoutLink = slot.handout_url
        ? `<div style="margin-top:4px;"><a href="${esc(slot.handout_url)}" target="_blank" rel="noopener" style="font-size:0.72rem;">📄 Handout Linki ↗</a></div>`
        : '';

      if (!o) {
        return `
          <tr class="is-missing">
            <th scope="row">
              <span class="part-order">${String(rowNo).padStart(2, '0')}</span>${esc(slot.name_tr)}
              <span class="part-role">${esc(slot.role_tr)}</span>
            </th>
            <td class="orig-spec">${esc(slot.original_spec)}${handoutLink}</td>
            <td><span class="status-badge warn">❌ Stokta eşleşme yok</span></td>
            <td><span class="status-badge warn">Eksik</span></td>
            <td>—</td>
            <td class="num">—</td>
            <td>
              <div class="row-actions">
                <button type="button" class="btn small" data-open-offers="${esc(slot.id)}">Teklifler (${allCount})</button>
              </div>
            </td>
          </tr>
        `;
      }

      const st = state.catalog.stores.find((s) => s.id === o.store_id);
      const packs = linePacks(o);
      const qtyNeed = lineQty(o);
      const minNote = (o.min_order > 1 || o.order_step > 1)
        ? `<br><span class="muted" style="color:var(--alt);font-weight:600;">Min sipariş: ${o.min_order}${o.order_step > 1 ? ` (+${o.order_step} katları)` : ''}</span>`
        : '';
      const pkgText = o.pack_size > 1
        ? `${packs} paket (${o.pack_size}'li)<br><span class="muted">İhtiyaç: ${qtyNeed} ad.</span>${minNote}`
        : `${packs} adet<br><span class="muted">Stok: ${o.stock}</span>${minNote}`;
      const altBadge = o.is_alternative
        ? `<span class="status-badge alt">⇄ ALTERNATİF (T${o.tier})</span>`
        : `<span class="status-badge orig">✅ ORİJİNAL</span>`;
      const manualBadge = isManual ? `<div style="margin-top:4px;"><span class="status-badge manual">📌 Manuel</span></div>` : '';
      const altCallout = o.is_alternative
        ? `<div class="alt-callout"><strong>⇄ Yerine konan alternatif:</strong> Orijinali <em>${esc(slot.original_spec)}</em> → <strong>${esc(o.variant_label)}</strong>. ${esc(o.replacement_note_tr)}</div>`
        : '';
      const warnBox = o.pinout_warning_tr
        ? `<div class="pinout-warn">⚠️ ${esc(o.pinout_warning_tr)}</div>`
        : '';

      return `
        <tr class="${o.is_alternative ? 'is-alt' : ''}">
          <th scope="row">
            <span class="part-order">${String(rowNo).padStart(2, '0')}</span>${esc(slot.name_tr)}
            <span class="part-role">${esc(slot.role_tr)}</span>
          </th>
          <td class="orig-spec">${esc(slot.original_spec)}${handoutLink}</td>
          <td>
            <a class="prod-title" href="${esc(o.url)}" target="_blank" rel="noopener">${esc(o.name)}</a>
            <div class="prod-meta">
              <span class="store-tag"><span class="store-dot" style="background:${esc(st?.color || '#38bdf8')}"></span>${esc(o.store_name)}</span>
              <span>Birim/Paket: ${fmtTL(o.price_tl)}</span>
              <span>Stok: ${o.stock}</span>
            </div>
            ${altCallout}
            ${warnBox}
          </td>
          <td>${altBadge}${manualBadge}</td>
          <td>${pkgText}</td>
          <td class="num"><strong>${fmtTL(lineCost(o))}</strong></td>
          <td>
            <div class="row-actions">
              <button type="button" class="btn small" data-open-offers="${esc(slot.id)}">Değiştir (${allCount})</button>
              <a class="btn small secondary" href="${esc(o.url)}" target="_blank" rel="noopener">Satın Al ↗</a>
            </div>
          </td>
        </tr>
      `;
    }).join('');

    $$('[data-open-offers]', tbody).forEach((btn) => {
      btn.addEventListener('click', () => openOfferDialog(btn.dataset.openOffers, offerIndex));
    });

    renderAltGuide(active);
    renderCircuitCalc(active);
    renderStoreCarts(active);
  }

  function renderAltGuide(active) {
    const wrap = $('#alt-guide-list');
    const alts = getActiveSlots()
      .map((slot) => ({ slot, offer: active.chosen[slot.id] }))
      .filter(({ offer }) => offer && offer.is_alternative);

    if (!alts.length) {
      wrap.innerHTML = `<div class="callout info-callout">✅ Bu sepetteki tüm parçalar <strong>Orijinal (Tier 0)</strong> olarak seçildi. Herhangi bir pin veya mekanik değişiklik gerekmiyor.</div>`;
      return;
    }

    wrap.innerHTML = alts.map(({ slot, offer }) => `
      <div class="alt-card">
        <div class="alt-card-head">
          <span>${esc(slot.name_tr)}</span>
          <span class="status-badge alt">Tier ${offer.tier} · ${esc(offer.store_name)}</span>
        </div>
        <div class="alt-swap"><strong>Orijinal:</strong> ${esc(slot.original_spec)} → <strong>Alınan:</strong> ${esc(offer.name)}</div>
        <div class="alt-note"><strong>Breadboard'da nasıl takılır?</strong> ${esc(offer.replacement_note_tr)}</div>
        ${offer.pinout_warning_tr ? `<div class="pinout-warn">⚠️ ${esc(offer.pinout_warning_tr)}</div>` : ''}
      </div>
    `).join('');
  }

  function renderCircuitCalc(active) {
    const pickParams = (slotId) => active.chosen[slotId]?.electrical_params || {};
    const pMotor = pickParams('dc_motor');
    const pPot = pickParams('pot_100k');
    const pR1 = pickParams('r_10k');
    const pRs = pickParams('r_2k2');
    const pCd = pickParams('cd_cap');
    const pOp = state.topology === 'handout_l272' ? pickParams('opamp_s1') : pickParams('pp_opamp');
    const pDrv = state.topology === 'handout_l272' ? pickParams('power_opamp') : pickParams('pp_npn');

    const motorRpm = pMotor.motor_rpm ?? 120;
    const potTravel = pPot.pot_travel_deg ?? 280;
    const potOhm = pPot.pot_ohm ?? 100000;
    const r1 = pR1.r1_ohm ?? 10000;
    const r1Tol = pR1.r1_tol_pct ?? 5;
    const rs = pRs.rs_ohm ?? 2200;
    const cdUf = pCd.cd_uf ?? 2.35;
    const cdF = cdUf * 1e-6;
    const kp = pMotor.recommended_kp ?? 6.0;
    const rf = kp * r1;
    const rfPotSet = Math.max(0, rf - r1);
    const kPot = 24.0 / potTravel;
    const kd = rf * cdF;
    const tauF = rs * cdF * 1000;
    const fz = 1 / (2 * Math.PI * r1 * cdF);
    const fp = 1 / (2 * Math.PI * rs * cdF);
    const rPar = (r1 * rs) / (r1 + rs);
    const hfGain = rf / rPar;
    const vMax = 10.0 - (pDrv.vbe_drop_v ?? (state.topology === 'handout_l272' ? 0.01 : 0.65));

    $('#circuit-calc-grid').innerHTML = `
      <div class="calc-cell"><div class="k">Motor / K<sub>pot</sub></div><div class="v">${motorRpm} RPM</div><div class="s">K<sub>pot</sub> = ${kPot.toFixed(4)} V/° (${potTravel}°, ${potOhm / 1000}k)</div></div>
      <div class="calc-cell"><div class="k">Önerilen K<sub>p</sub> / R<sub>f</sub></div><div class="v">${kp.toFixed(1)}×</div><div class="s">POT_GAIN: ${(rfPotSet / 1000).toFixed(1)} kΩ (toplam ${(rf / 1000).toFixed(1)} kΩ)</div></div>
      <div class="calc-cell"><div class="k">Türev K<sub>d</sub></div><div class="v">${kd.toFixed(4)} s</div><div class="s">C<sub>d</sub> = ${cdUf.toFixed(2)} µF (${esc(pCd.cd_config || 'kutupsuz')})</div></div>
      <div class="calc-cell"><div class="k">Filtre τ<sub>f</sub> / f<sub>p</sub></div><div class="v">${tauF.toFixed(2)} ms</div><div class="s">f<sub>z</sub>=${fz.toFixed(2)} Hz · f<sub>p</sub>=${fp.toFixed(1)} Hz</div></div>
      <div class="calc-cell"><div class="k">HF Geri Besleme</div><div class="v">${hfGain.toFixed(1)}×</div><div class="s">V<sub>ref</sub> düz ${kp.toFixed(1)}× (sıfır derivative kick)</div></div>
      <div class="calc-cell"><div class="k">Sürücü Çıkış V<sub>m,max</sub></div><div class="v">±${vMax.toFixed(2)} V</div><div class="s">${esc(pOp.opamp || (state.topology === 'handout_l272' ? 'TL081' : 'TL082'))} + ${esc(pDrv.driver || pDrv.npn || (state.topology === 'handout_l272' ? 'L272M' : 'BD139/140'))}</div></div>
    `;

    const tol = state.catalog.circuit_verification?.resistor_tolerance_analysis;
    if (tol) {
      const box = r1Tol <= 1 ? tol.metal_film_1pct : tol.carbon_film_5pct;
      $('#tolerance-box').innerHTML = `<strong>Direnç Tolerans Analizi (${r1Tol}% seçili):</strong> ${esc(box.note_tr)} (gemcad_power_and_spice_calc: 12V bölücü çıkış aralığı <strong>${box.v_out_min_v}V – ${box.v_out_max_v}V</strong>, en kötü hata <strong>±${box.worst_case_error_pct}%</strong>).`;
    }
  }

  function renderVerificationTables() {
    const cv = state.catalog.circuit_verification;
    if (!cv) return;
    $('#verify-source-note').textContent = cv.solver_status?.source_note || '';
    $('#simscape-tbody').innerHTML = (cv.simscape_verified_baselines || []).map((r) => `
      <tr>
        <th scope="row">${esc(r.label)}</th>
        <td>${esc(r.driver)}</td>
        <td class="num">${r.cd_uf.toFixed(2)}</td>
        <td class="num">${r.os_pct.toFixed(2)}%</td>
        <td class="num">${r.ts_2pct_s.toFixed(3)}</td>
        <td class="num">${r.ess_deg.toFixed(2)}°</td>
        <td class="num">±${r.max_vm_v.toFixed(2)} V</td>
      </tr>
    `).join('');

    $('#analytical-tbody').innerHTML = (cv.analytical_pd_variants || []).map((r) => `
      <tr>
        <th scope="row">${esc(r.label)}</th>
        <td class="num">${r.kd_s.toFixed(4)}</td>
        <td class="num">${r.tau_f_ms.toFixed(2)}</td>
        <td class="num">${r.f_zero_hz ? r.f_zero_hz.toFixed(2) : '—'}</td>
        <td class="num">${r.f_pole_hz ? r.f_pole_hz.toFixed(2) : '—'}</td>
        <td class="num">${r.hf_fb_gain.toFixed(2)}× (${r.hf_fb_gain_db.toFixed(1)} dB)</td>
        <td class="muted">${esc(r.note_tr)}</td>
      </tr>
    `).join('');
  }

  function renderStoreCarts(active) {
    const wrap = $('#store-carts');
    if (!active.storeIds.length) {
      wrap.innerHTML = `<div class="muted">Seçili mağaza veya ürün bulunmuyor.</div>`;
      return;
    }
    wrap.innerHTML = active.storeIds.map((stId) => {
      const store = state.catalog.stores.find((s) => s.id === stId);
      const cfg = state.storeCfg[stId];
      const sub = active.storeSubtotals[stId] || 0;
      const ship = active.shippingBreakdown[stId] || 0;
      const pct = Math.min(100, Math.round((sub / Math.max(1, cfg.free_shipping_tl)) * 100));
      const rem = Math.max(0, cfg.free_shipping_tl - sub);
      const items = getActiveSlots()
        .map((slot) => ({ slot, o: active.chosen[slot.id] }))
        .filter(({ o }) => o && o.store_id === stId);

      return `
        <article class="cart-card">
          <div class="cart-card-head">
            <strong><span class="store-dot" style="background:${esc(store.color)}"></span>${esc(store.name)}</strong>
            <span class="muted">${items.length} kalem</span>
          </div>
          <ul class="cart-items">
            ${items.map(({ slot, o }) => `
              <li>
                <span><a href="${esc(o.url)}" target="_blank" rel="noopener">${esc(slot.name_tr)}</a>${o.is_alternative ? ' <em>(Alt.)</em>' : ''}</span>
                <strong>${fmtTL(lineCost(o))}</strong>
              </li>
            `).join('')}
          </ul>
          <div>
            <div class="muted" style="font-size:0.72rem;margin-bottom:4px;">
              ${ship === 0 ? '🎉 Ücretsiz kargo sınırına ulaşıldı!' : `Ücretsiz kargoya ${fmtTL(rem)} kaldı (Kargo: ${fmtTL(ship)})`}
            </div>
            <div class="progress-wrap"><div class="progress-bar" style="width:${pct}%"></div></div>
          </div>
          <div class="cart-total-row">
            <span>Mağaza Toplamı</span>
            <span>${fmtTL(sub + ship)}</span>
          </div>
        </article>
      `;
    }).join('');
  }

  /* Native <dialog> Offer Picker */
  function openOfferDialog(slotId, offerIndex) {
    const slot = state.catalog.slots.find((s) => s.id === slotId);
    const dialog = $('#offer-dialog');
    const offers = [...(state.catalog.offers_by_slot[slotId] || [])];
    offers.sort((a, b) => (lineCost(a) - lineCost(b)) || (a.tier - b.tier) || (a.price_tl - b.price_tl));

    $('#offer-dialog-title').textContent = `${slot.order}. ${slot.name_tr}`;
    $('#offer-dialog-sub').textContent = `Orijinal referans: ${slot.original_spec}`;
    $('#offer-count-label').textContent = `${offers.length} stokta teklif bulundu (kargo hariç satır tutarına göre sıralı)`;

    const autoBtn = $('#btn-dialog-auto');
    autoBtn.onclick = () => {
      delete state.overrides[slotId];
      dialog.close();
      renderAll();
      showToast(`${slot.name_tr} için otomatik seçime dönüldü.`);
    };

    const currentKey = state.activePlan?.chosen[slotId] ? getOfferKey(state.activePlan.chosen[slotId]) : null;
    $('#offer-list').innerHTML = offers.length ? offers.map((o) => {
      const k = getOfferKey(o);
      const isSel = k === currentKey;
      const badge = o.is_alternative
        ? `<span class="status-badge alt">⇄ ALT (T${o.tier})</span>`
        : `<span class="status-badge orig">✅ ORİJİNAL</span>`;
      return `
        <div class="offer-item ${isSel ? 'selected' : ''}">
          <div class="offer-info">
            <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:3px;">
              ${badge}
              <span class="store-tag">${esc(o.store_name)}</span>
              <span class="muted">Stok: ${o.stock}</span>
              ${o.pack_size > 1 ? `<span class="muted">${o.pack_size}'li paket</span>` : ''}
              ${(o.min_order > 1 || o.order_step > 1) ? `<span class="muted" style="color:var(--alt);font-weight:600;">Min: ${o.min_order}${o.order_step > 1 ? ` (adım ${o.order_step})` : ''}</span>` : ''}
            </div>
            <a href="${esc(o.url)}" target="_blank" rel="noopener" style="font-weight:700;">${esc(o.name)}</a>
            <div class="muted" style="margin-top:3px;">${esc(o.replacement_note_tr)}</div>
            ${o.pinout_warning_tr ? `<div class="pinout-warn">⚠️ ${esc(o.pinout_warning_tr)}</div>` : ''}
          </div>
          <div class="offer-price-box">
            <strong style="font-size:1.02rem;">${fmtTL(lineCost(o))}</strong>
            <span class="muted">${linePacks(o)}× (${fmtTL(o.price_tl)})</span>
            <button type="button" class="btn small primary" data-select-offer="${esc(k)}">${isSel ? '✓ Seçili' : 'Bu Ürünü Seç'}</button>
          </div>
        </div>
      `;
    }).join('') : `<div class="muted">Bu parça için stokta eşleşen teklif bulunamadı.</div>`;

    $$('[data-select-offer]', dialog).forEach((btn) => {
      btn.addEventListener('click', () => {
        state.overrides[slotId] = btn.dataset.selectOffer;
        dialog.close();
        renderAll();
        const picked = offerIndex.get(btn.dataset.selectOffer);
        showToast(`${slot.name_tr}: ${picked?.store_name || ''} ürünü sabitlendi.`);
      });
    });

    dialog.showModal();
  }

  /* Export: Markdown / WhatsApp ve CSV */
  function buildClipboardText() {
    const active = state.activePlan;
    const lines = [
      `ME3021 Analog Servo Malzeme Sepeti (${state.catalog.generated_at_tr})`,
      `Genel Toplam: ${fmtTL(active.grandTotal)} (Parça: ${fmtTL(active.partsTotal)} + Kargo: ${fmtTL(active.shippingTotal)})`,
      `Kapsam: ${active.found}/${active.totalSlots} · Alternatif: ${active.altCount}`,
      '',
    ];
    const activeSlots = getActiveSlots();
    for (const slot of activeSlots) {
      const o = active.chosen[slot.id];
      if (!o) {
        lines.push(`${slot.order}. ${slot.name_tr}: STOKTA YOK`);
        continue;
      }
      const tag = o.is_alternative ? `[ALT-T${o.tier}] ` : '[ORJ] ';
      lines.push(`${slot.order}. ${tag}${slot.name_tr} → ${o.name} (${o.store_name}) — ${linePacks(o)}× = ${fmtTL(lineCost(o))}\n   ${o.url}`);
    }
    return lines.join('\n');
  }

  function exportCsv() {
    const active = state.activePlan;
    const q = (v) => `"${String(v ?? '').replaceAll('"', '""')}"`;
    const rows = [
      ['Sira', 'Parca', 'Orijinal Referans', 'Durum', 'Tier', 'Secilen Urun', 'Magaza', 'Paket Adedi', 'Stok', 'Satir Tutari (TL)', 'URL'].map(q).join(','),
    ];
    const activeSlots = getActiveSlots();
    for (const slot of activeSlots) {
      const o = active.chosen[slot.id];
      if (!o) {
        rows.push([slot.order, slot.name_tr, slot.original_spec, 'EKSIK', '', '', '', '', '', '', ''].map(q).join(','));
        continue;
      }
      rows.push([
        slot.order, slot.name_tr, slot.original_spec,
        o.is_alternative ? 'ALTERNATIF' : 'ORIJINAL',
        o.tier, o.name, o.store_name, linePacks(o), o.stock,
        lineCost(o).toFixed(2), o.url,
      ].map(q).join(','));
    }
    const blob = new Blob(['\uFEFF' + rows.join('\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ME3021_Malzeme_Sepeti_${state.qtyMode}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    showToast('CSV dosyası indirildi.');
  }

  async function init() {
    initTheme();
    initDialogFallback();
    try {
      state.catalog = await loadCatalog();
    } catch (err) {
      $('#bom-tbody').innerHTML = `<tr><td colspan="7" class="loading-cell">❌ ${esc(err.message)}</td></tr>`;
      return;
    }

    for (const s of state.catalog.stores) {
      state.storeCfg[s.id] = {
        enabled: true,
        shipping_tl: Number(s.shipping_tl),
        free_shipping_tl: Number(s.free_shipping_tl),
      };
    }

    $('#freshness-badge').textContent = `Son Güncelleme: ${state.catalog.generated_at_tr}`;

    // Topology Tabs
    $$('[data-topo]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.topology = btn.dataset.topo;
        state.overrides = {};
        $$('[data-topo]').forEach((b) => b.classList.toggle('active', b === btn));
        renderAll();
      });
    });

    // Strategy Tabs
    $$('[data-mode]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.mode = btn.dataset.mode;
        if (state.mode !== 'single') state.focusedStoreId = null;
        $$('[data-mode]').forEach((b) => b.classList.toggle('active', b === btn));
        renderAll();
      });
    });

    // Qty Toggle
    $$('[data-qty]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.qtyMode = btn.dataset.qty;
        $$('[data-qty]').forEach((b) => b.classList.toggle('active', b === btn));
        renderAll();
      });
    });

    // Tier Policy Toggle
    $$('[data-tier]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.maxTier = Number(btn.dataset.tier);
        $$('[data-tier]').forEach((b) => b.classList.toggle('active', b === btn));
        renderAll();
      });
    });

    $('#btn-reset-overrides').addEventListener('click', () => {
      state.overrides = {};
      renderAll();
      showToast('Tüm manuel seçimler sıfırlandı.');
    });

    $('#btn-copy-md').addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(buildClipboardText());
        showToast('Sepet listesi panoya kopyalandı!');
      } catch (_e) {
        showToast('Pano izni yok; CSV indirerek paylaşabilirsiniz.');
      }
    });

    $('#btn-export-csv').addEventListener('click', exportCsv);

    renderShippingSettings();
    renderVerificationTables();
    renderAll();
  }

  document.addEventListener('DOMContentLoaded', init);
})();
