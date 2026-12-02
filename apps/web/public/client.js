/**
 * Portal de Clientas White-Label — Estudio Visual por Vertical + Agendamiento Real
 * Orquesta: BeautyStudioEngine (Canvas 2D + SVG) + API FastAPI + Ficha Técnica Pre-Cita.
 */
(function () {
  'use strict';

  const SLUG = document.body.getAttribute('data-tenant-slug') || 'deicy-yuliana';
  const Engine = window.BeautyStudioEngine;

  const VERTICAL_LABELS = {
    NAIL_STUDIO: '💅 Uñas',
    BROW_STUDIO: '👁️ Cejas',
    LASH_STUDIO: '✨ Pestañas',
    HAIR_STUDIO: '💇 Cabello',
    BARBER_STUDIO: '💈 Barbería',
    SKIN_STUDIO: '💆 Facial',
  };

  const state = {
    bootstrap: null,
    currentStep: 1,
    activeVertical: 'NAIL_STUDIO',
    selectedServiceIds: [],
    // Estado paramétrico por vertical
    nail: {
      shape: 'ALMENDRA',
      length: 'MEDIO',
      system: 'SEMIPERMANENTE',
      design: 'BABY_BOOMER',
      familyId: 'rojos',
      colorId: 'r-vino',
    },
    brow: {
      arch: 'SUAVE',
      technique: 'HENNA',
      pigmentId: 'b-chocolate',
      showGoldenRatio: true,
    },
    lash: {
      curl: 'C',
      effect: 'HIBRIDA',
      length: '9-12',
      toneId: 'l-carbon',
      careAck: false,
    },
    hair: {
      length: 'MEDIO',
      density: 'MEDIA',
      currentLevel: 3,
      technique: 'BALAYAGE',
      familyId: 'rubios',
      colorId: 'h-73',
    },
    barber: {
      cutStyle: 'FADE_MEDIO',
      beardRitual: false,
      hotTowel: false,
    },
    skin: {
      skinType: 'MIXTA',
      protocol: 'LIMPIEZA_COSMETICA',
      comfort: [],
      nonMedicalAck: false,
    },
    // Foto, cámara y anclas interactivas
    userPhotoImg: null,
    userPhotoDataUrl: null,
    inspirationPhotoDataUrl: null,
    anchorsByVertical: {},
    draggingNailIndex: -1,
    cameraStream: null,
    pendingPrivacyAction: null,
    // Agendamiento
    selectedDateIso: null,
    selectedProId: 'ANY',
    selectedSlot: null,
    availabilityData: null,
    paymentMethod: 'EN_SEDE',
    deferredInstallPrompt: null,
  };

  function $(id) {
    return document.getElementById(id);
  }

  function formatCOP(amount) {
    return '$ ' + Number(amount || 0).toLocaleString('es-CO');
  }

  function showToast(msg) {
    const el = $('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(window.__toastTimer);
    window.__toastTimer = setTimeout(() => el.classList.remove('show'), 3600);
  }

  function hexToRgba(hex, alpha) {
    const clean = (hex || '#8B2635').replace('#', '');
    if (clean.length !== 6) return `rgba(139, 38, 53, ${alpha})`;
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  function applyTheme(tenant) {
    const root = document.documentElement;
    const theme = tenant.theme || {};
    if (theme.primary_color) {
      root.style.setProperty('--brand-primary', theme.primary_color);
      root.style.setProperty('--brand-primary-soft', hexToRgba(theme.primary_color, 0.09));
    }
    if (theme.accent_color) root.style.setProperty('--brand-accent', theme.accent_color);
    if (theme.bg_color) root.style.setProperty('--brand-bg', theme.bg_color);
  }

  function getCatalog(vCode) {
    const cats = (state.bootstrap && state.bootstrap.studio_catalog) || {};
    return cats[vCode || state.activeVertical] || null;
  }

  function getAnchors(vCode) {
    const code = vCode || state.activeVertical;
    if (!state.anchorsByVertical[code]) {
      state.anchorsByVertical[code] = Engine.defaultAnchorsForVertical(code);
    }
    return state.anchorsByVertical[code];
  }

  async function init() {
    registerPwa();
    bindStaticEvents();
    setupCanvasPointerDrag();
    await loadBootstrap();
  }

  async function loadBootstrap() {
    $('bootstrap-error-box').classList.add('hidden');
    try {
      const res = await fetch(`/api/v1/public/tenants/${encodeURIComponent(SLUG)}/bootstrap`);
      if (!res.ok) throw new Error('No se encontró este salón.');
      state.bootstrap = await res.json();

      renderTenantBranding(state.bootstrap.tenant);
      const verticals = state.bootstrap.tenant.active_verticals || ['NAIL_STUDIO'];
      state.activeVertical = verticals[0] || 'NAIL_STUDIO';

      // Pre-seleccionar el primer servicio de la vertical inicial para cero fricción
      const firstSrv = (state.bootstrap.services || []).find(s => s.vertical_code === state.activeVertical);
      if (firstSrv) state.selectedServiceIds = [firstSrv.id];

      const firstOpen = (state.bootstrap.upcoming_days || []).find(d => d.is_open);
      if (firstOpen) state.selectedDateIso = firstOpen.iso;

      renderVerticalTabs();
      renderActiveVerticalExperience();
      renderProfessionalsSelect();
      renderDaysStrip();
      updateSummarySidebar();
    } catch (err) {
      $('bootstrap-error-box').classList.remove('hidden');
      showToast(err.message || 'Error al cargar el salón.');
    }
  }

  function registerPwa() {
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch(() => {});
    }
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      state.deferredInstallPrompt = e;
      const btn = $('btn-install-pwa');
      if (btn) btn.classList.remove('hidden');
    });
  }

  function renderTenantBranding(tenant) {
    applyTheme(tenant);
    document.title = `${tenant.brand_name} · Estudio Visual y Reservas`;

    const logoBox = $('header-logo');
    if (tenant.logo_data_url) {
      logoBox.innerHTML = `<img src="${tenant.logo_data_url}" alt="Logo ${tenant.brand_name}">`;
    } else {
      logoBox.textContent = tenant.monogram || tenant.brand_name.slice(0, 2).toUpperCase();
    }

    $('header-brand-name').textContent = tenant.brand_name;
    $('header-brand-meta').textContent = tenant.municipality ? `📍 ${tenant.municipality}` : '';
    $('hero-location-badge').textContent = tenant.municipality ? `📍 ${tenant.municipality}` : '✨ Estudio de Belleza';
    $('hero-title').textContent = tenant.brand_name;
    $('hero-slogan').textContent = tenant.slogan || 'Diseña tu look, pruébalo y agenda tu cita en línea.';
    $('info-hours').textContent = tenant.business_hours ? `🕒 ${tenant.business_hours}` : '';
    $('info-address').textContent = tenant.address ? `📍 ${tenant.address}` : '';
    $('footer-brand-line').textContent = `${tenant.brand_name}${tenant.municipality ? ' · ' + tenant.municipality : ''}`;

    const waBtn = $('header-whatsapp-btn');
    if (tenant.whatsapp_e164) {
      const cleanWa = tenant.whatsapp_e164.replace(/[^\d]/g, '');
      waBtn.href = `https://wa.me/${cleanWa}?text=${encodeURIComponent('Hola, quiero consultar sobre una cita en ' + tenant.brand_name)}`;
      waBtn.classList.remove('hidden');
    } else {
      waBtn.classList.add('hidden');
    }
  }

  function bindStaticEvents() {
    $('btn-retry-bootstrap').addEventListener('click', loadBootstrap);

    $('btn-install-pwa').addEventListener('click', async () => {
      if (!state.deferredInstallPrompt) return;
      state.deferredInstallPrompt.prompt();
      await state.deferredInstallPrompt.userChoice;
      state.deferredInstallPrompt = null;
      $('btn-install-pwa').classList.add('hidden');
    });

    $('btn-share-app').addEventListener('click', async () => {
      const pubBase = state.bootstrap && state.bootstrap.public_base_url;
      const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
      const url = (isLocal && pubBase) ? `${pubBase}/s/${SLUG}` : window.location.href;
      const title = state.bootstrap ? state.bootstrap.tenant.brand_name : 'Agenda tu cita';
      if (navigator.share) {
        try { await navigator.share({ title, text: `Diseña tu look y agenda en ${title}`, url }); return; } catch (_) {}
      }
      if (navigator.clipboard) {
        await navigator.clipboard.writeText(url);
        showToast('Enlace público HTTPS copiado. ¡Compártelo por WhatsApp!');
      }
    });

    [1, 2, 3].forEach(num => {
      $(`stepper-${num}`).addEventListener('click', () => {
        if (num >= 2 && !ensureStep1Ready()) return;
        if (num === 3 && !state.selectedSlot) {
          showToast('Primero elige la fecha y la hora.');
          goToStep(2);
          return;
        }
        goToStep(num);
      });
    });

    $('btn-step1-next').addEventListener('click', () => {
      if (ensureStep1Ready()) goToStep(2);
    });
    $('mob-bar-cta').addEventListener('click', () => {
      if (state.currentStep === 1) {
        if (ensureStep1Ready()) goToStep(2);
      } else if (state.currentStep === 2) {
        if (!state.selectedSlot) { showToast('Elige un horario disponible.'); return; }
        goToStep(3);
      } else if (state.currentStep === 3) {
        submitBooking();
      }
    });

    $('btn-step2-back').addEventListener('click', () => goToStep(1));
    $('btn-step2-next').addEventListener('click', () => {
      if (!state.selectedSlot) { showToast('Elige un horario disponible.'); return; }
      goToStep(3);
    });

    $('btn-step3-back').addEventListener('click', () => goToStep(2));
    $('btn-confirm-booking').addEventListener('click', submitBooking);
    $('btn-book-another').addEventListener('click', () => window.location.reload());

    // Cámara / Foto con Modal de Privacidad Just-in-Time
    $('btn-open-camera').addEventListener('click', () => requestPrivacyThen('camera'));
    $('btn-upload-photo-trigger').addEventListener('click', () => requestPrivacyThen('upload'));
    $('btn-take-snapshot').addEventListener('click', captureCameraSnapshot);
    $('btn-close-camera').addEventListener('click', stopCamera);
    $('input-photo-file').addEventListener('change', handleFileUpload);
    $('btn-reset-model').addEventListener('click', resetToDemoModel);

    $('btn-consent-cancel').addEventListener('click', () => {
      $('consent-modal').classList.add('hidden');
      state.pendingPrivacyAction = null;
    });
    $('btn-consent-confirm').addEventListener('click', () => {
      if (!$('chk-consent-photo').checked || !$('chk-consent-delete').checked) {
        showToast('Marca las 2 casillas para autorizar el uso temporal de tu foto.');
        return;
      }
      $('consent-modal').classList.add('hidden');
      const action = state.pendingPrivacyAction;
      state.pendingPrivacyAction = null;
      if (action === 'camera') openLiveCamera();
      else if (action === 'upload') $('input-photo-file').click();
    });

    $('compare-slider').addEventListener('input', () => renderCurrentStudioCanvas());
    $('anchor-scale-slider').addEventListener('input', (e) => {
      const val = Number(e.target.value);
      $('anchor-scale-val').textContent = `${val}%`;
      const anchors = getAnchors();
      anchors.globalScale = val / 100;
      renderCurrentStudioCanvas();
    });

    $('input-inspiration-file').addEventListener('change', handleInspirationFile);

    $('select-professional').addEventListener('change', (e) => {
      state.selectedProId = e.target.value;
      state.selectedSlot = null;
      fetchAvailability();
    });

    $('payment-methods-box').querySelectorAll('button[data-pay]').forEach(btn => {
      btn.addEventListener('click', () => {
        $('payment-methods-box').querySelectorAll('button').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        state.paymentMethod = btn.getAttribute('data-pay');
      });
    });
  }

  function ensureStep1Ready() {
    if (state.selectedServiceIds.length === 0) {
      const fallback = (state.bootstrap.services || []).find(s => s.vertical_code === state.activeVertical);
      if (fallback) {
        state.selectedServiceIds = [fallback.id];
        renderServices();
      } else {
        showToast('Selecciona al menos un servicio para continuar.');
        return false;
      }
    }
    if (state.activeVertical === 'SKIN_STUDIO' && !state.skin.nonMedicalAck) {
      showToast('Confirma que el servicio facial es exclusivamente cosmético no médico.');
      return false;
    }
    return true;
  }

  function goToStep(stepNum) {
    state.currentStep = stepNum;
    [1, 2, 3].forEach(n => {
      $(`step-panel-${n}`).classList.toggle('hidden', n !== stepNum);
      const item = $(`stepper-${n}`);
      item.classList.toggle('active', n === stepNum);
      item.classList.toggle('done', n < stepNum);
    });
    $('step-panel-done').classList.add('hidden');
    if (stepNum !== 1) stopCamera();

    const ctaLabels = { 1: 'Elegir Fecha y Hora →', 2: 'Continuar →', 3: '✨ Confirmar Cita' };
    $('mob-bar-cta').textContent = ctaLabels[stepNum] || 'Continuar';

    if (stepNum === 2) {
      renderDaysStrip();
      fetchAvailability();
    } else if (stepNum === 3) {
      prepareStep3Preview();
      updateDepositNotice();
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  /* =========================================================================
     CONSTRUCCIÓN DEL DESIGN BRIEF Y CÁLCULO DE EXTRAS REALES POR VERTICAL
     ========================================================================= */
  function buildCurrentDesignBrief(includeSnapshot) {
    const v = state.activeVertical;
    const cat = getCatalog(v);
    let extraMin = 0;
    let extraCop = 0;
    let isComplex = false;
    let title = 'Diseño personalizado';
    let colorHex = '#8B2635';
    let colorName = '';
    let chips = [];
    let morphology = {};

    if (v === 'NAIL_STUDIO' && cat) {
      const sh = cat.shapes.find(x => x.code === state.nail.shape) || cat.shapes[0];
      const ln = cat.lengths.find(x => x.code === state.nail.length) || cat.lengths[0];
      const sys = cat.systems.find(x => x.code === state.nail.system) || cat.systems[0];
      const des = cat.designs.find(x => x.code === state.nail.design) || cat.designs[0];
      const allColors = cat.color_families.flatMap(f => f.colors);
      const col = allColors.find(c => c.id === state.nail.colorId) || allColors[0];

      extraMin = (sh.extra_min || 0) + (ln.extra_min || 0) + (des.extra_min || 0);
      extraCop = (sh.extra_cop || 0) + (ln.extra_cop || 0) + (des.extra_cop || 0);
      isComplex = Boolean(ln.complex || des.complex);
      colorHex = col.hex;
      colorName = col.name;
      title = `${des.label} · ${col.name}`;
      chips = [sh.label, ln.label, sys.label, des.label, col.name];
      morphology = {
        nail_shape: sh.code,
        nail_length: ln.code,
        polish_system: sys.code,
        design_code: des.code,
        art_complexity: des.art_complexity,
      };
    } else if (v === 'BROW_STUDIO' && cat) {
      const ar = cat.arches.find(x => x.code === state.brow.arch) || cat.arches[0];
      const tc = cat.techniques.find(x => x.code === state.brow.technique) || cat.techniques[0];
      const pg = cat.pigments.find(x => x.id === state.brow.pigmentId) || cat.pigments[0];
      extraMin = tc.extra_min || 0;
      extraCop = tc.extra_cop || 0;
      colorHex = pg.hex;
      colorName = pg.name;
      title = `${tc.label} · ${ar.label}`;
      chips = [ar.label, tc.label, pg.name];
      morphology = { brow_arch: ar.code, technique: tc.code, pigment: pg.name };
    } else if (v === 'LASH_STUDIO' && cat) {
      const cu = cat.curls.find(x => x.code === state.lash.curl) || cat.curls[0];
      const ef = cat.effects.find(x => x.code === state.lash.effect) || cat.effects[0];
      const tn = cat.tones.find(x => x.id === state.lash.toneId) || cat.tones[0];
      extraMin = ef.extra_min || 0;
      extraCop = ef.extra_cop || 0;
      colorHex = tn.hex;
      colorName = tn.name;
      title = `${ef.label} · ${cu.label}`;
      chips = [ef.label, cu.label, `${state.lash.length} mm`, tn.name];
      morphology = { curl_type: cu.code, effect_style: ef.code, length_mm: state.lash.length, tone: tn.name };
    } else if (v === 'HAIR_STUDIO' && cat) {
      const ln = cat.lengths.find(x => x.code === state.hair.length) || cat.lengths[0];
      const tc = cat.techniques.find(x => x.code === state.hair.technique) || cat.techniques[0];
      const allColors = cat.color_families.flatMap(f => f.colors);
      const col = allColors.find(c => c.id === state.hair.colorId) || allColors[0];
      const jump = Math.abs((col.level || 5) - Number(state.hair.currentLevel || 3));
      extraMin = ln.extra_min || 0;
      extraCop = ln.extra_cop || 0;
      isComplex = Boolean(ln.complex || tc.complex || jump >= 4);
      colorHex = col.hex;
      colorName = col.name;
      title = `${tc.label} · ${col.name}`;
      chips = [tc.label, ln.label, `Densidad ${state.hair.density}`, col.name];
      morphology = {
        hair_length: ln.code,
        hair_density: state.hair.density,
        current_level: state.hair.currentLevel,
        target_level: col.level,
        technique: tc.code,
      };
    } else if (v === 'BARBER_STUDIO' && cat) {
      const cs = cat.cut_styles.find(x => x.code === state.barber.cutStyle) || cat.cut_styles[0];
      const beard = cat.addons.find(a => a.code === 'beard_ritual');
      const towel = cat.addons.find(a => a.code === 'hot_towel');
      if (state.barber.beardRitual && beard) { extraMin += beard.extra_min; extraCop += beard.extra_cop; }
      if (state.barber.hotTowel && towel) { extraMin += towel.extra_min; extraCop += towel.extra_cop; }
      colorHex = '#2F3542';
      title = cs.label;
      chips = [cs.label];
      if (state.barber.beardRitual) chips.push('+ Ritual Barba');
      if (state.barber.hotTowel) chips.push('+ Toalla Caliente');
      morphology = { cut_style: cs.code, beard_ritual: state.barber.beardRitual, hot_towel: state.barber.hotTowel };
    } else if (v === 'SKIN_STUDIO' && cat) {
      const pr = cat.protocols.find(x => x.code === state.skin.protocol) || cat.protocols[0];
      colorHex = '#2E6F5E';
      title = `${pr.label} (Piel ${state.skin.skinType})`;
      chips = [`Piel ${state.skin.skinType}`, pr.label, ...state.skin.comfort];
      morphology = { cosmetic_skin_type: state.skin.skinType, non_invasive_protocol: pr.code, comfort: state.skin.comfort };
    }

    let snapshotUrl = null;
    if (includeSnapshot && ['NAIL_STUDIO', 'BROW_STUDIO', 'LASH_STUDIO', 'HAIR_STUDIO'].includes(v)) {
      snapshotUrl = Engine.exportCleanSnapshot($('tryon-canvas'), getCurrentCanvasConfig());
    }

    return {
      vertical_code: v,
      name: title,
      hex: colorHex,
      color_name: colorName,
      chips,
      morphology,
      extra_minutes: extraMin,
      extra_price_cop: extraCop,
      is_complex: isComplex,
      preview_snapshot_data_url: snapshotUrl,
      inspiration_photo_data_url: state.inspirationPhotoDataUrl,
    };
  }

  /* =========================================================================
     RENDER DE VERTICALES Y CONTROLES ESPECIALIZADOS (ANTI-GENÉRICO REAL)
     ========================================================================= */
  function renderVerticalTabs() {
    const container = $('vertical-tabs');
    const verticals = state.bootstrap.tenant.active_verticals || [];
    container.innerHTML = verticals.map(code => `
      <button type="button" class="v-pill ${code === state.activeVertical ? 'active' : ''}" data-vertical="${code}">
        ${VERTICAL_LABELS[code] || code}
      </button>
    `).join('');

    container.querySelectorAll('button').forEach(btn => {
      btn.addEventListener('click', () => {
        state.activeVertical = btn.getAttribute('data-vertical');
        state.userPhotoImg = null;
        state.userPhotoDataUrl = null;
        $('btn-reset-model').classList.add('hidden');
        $('photo-adjust-bar').classList.add('hidden');
        $('skin-analysis-box').classList.add('hidden');
        stopCamera();

        // Pre-seleccionar servicio acorde si no hay ninguno de esta vertical
        const hasVertSrv = (state.bootstrap.services || []).some(
          s => s.vertical_code === state.activeVertical && state.selectedServiceIds.includes(s.id)
        );
        if (!hasVertSrv) {
          const first = (state.bootstrap.services || []).find(s => s.vertical_code === state.activeVertical);
          if (first) state.selectedServiceIds = [first.id];
        }

        renderVerticalTabs();
        renderActiveVerticalExperience();
        updateSummarySidebar();
      });
    });
  }

  function renderActiveVerticalExperience() {
    const v = state.activeVertical;
    const cat = getCatalog(v);
    renderServices();

    const isVisual = ['NAIL_STUDIO', 'BROW_STUDIO', 'LASH_STUDIO', 'HAIR_STUDIO'].includes(v);
    $('visual-studio-shell').classList.toggle('hidden', !isVisual);
    $('non-canvas-studio-container').classList.toggle('hidden', isVisual);
    $('inspiration-upload-row').classList.toggle('hidden', v === 'SKIN_STUDIO');

    if (cat) {
      $('studio-heading').textContent = `Estudio de ${cat.display_name}`;
      if (isVisual) {
        $('studio-subheading').textContent = cat.camera_hint || 'Diseña tu look y compáralo en vivo.';
        $('camera-guide-text').textContent = cat.camera_hint || 'Alinea dentro del marco';
      } else if (v === 'BARBER_STUDIO') {
        $('studio-subheading').textContent = 'Reserva Express en 3 toques: elige tu corte y adicionales.';
      } else if (v === 'SKIN_STUDIO') {
        $('studio-subheading').textContent = 'Ficha cosmética segura no invasiva (Ley 711 / CIIU 9602).';
      }
    }

    if (v === 'NAIL_STUDIO') renderNailControls();
    else if (v === 'BROW_STUDIO') renderBrowControls();
    else if (v === 'LASH_STUDIO') renderLashControls();
    else if (v === 'HAIR_STUDIO') renderHairControls();
    else if (v === 'BARBER_STUDIO') renderBarberControls();
    else if (v === 'SKIN_STUDIO') renderSkinControls();

    if (isVisual) renderCurrentStudioCanvas();
    updateSummarySidebar();
  }

  function renderNailControls() {
    const cat = getCatalog('NAIL_STUDIO');
    if (!cat) return;
    const activeFam = cat.color_families.find(f => f.id === state.nail.familyId) || cat.color_families[0];
    const activeCol = cat.color_families.flatMap(f => f.colors).find(c => c.id === state.nail.colorId) || activeFam.colors[0];

    const box = $('studio-controls-container');
    box.innerHTML = `
      <div class="studio-section-block">
        <div class="studio-block-title"><span>1. Forma / Tipo de Corte</span><span>${state.nail.shape}</span></div>
        <div class="visual-grid-5">
          ${cat.shapes.map(s => `
            <button type="button" class="visual-tile ${s.code === state.nail.shape ? 'active' : ''}" data-nail-shape="${s.code}">
              ${Engine.svg.nail(s.code, activeCol.hex, activeCol.accent_hex, state.nail.design)}
              <span class="t-name">${s.label}</span>
              ${s.extra_cop ? `<small class="t-meta">+${formatCOP(s.extra_cop)}</small>` : ''}
            </button>
          `).join('')}
        </div>
      </div>

      <div class="studio-section-block">
        <div class="studio-block-title"><span>2. Largo y Sistema</span></div>
        <div class="vertical-pills" style="margin-bottom:8px;">
          ${cat.lengths.map(l => `
            <button type="button" class="v-pill ${l.code === state.nail.length ? 'active' : ''}" data-nail-len="${l.code}">
              ${l.label}${l.extra_min ? ` (+${l.extra_min}m)` : ''}
            </button>
          `).join('')}
        </div>
        <div class="vertical-pills" style="margin-bottom:0;">
          ${cat.systems.map(sys => `
            <button type="button" class="family-tab ${sys.code === state.nail.system ? 'active' : ''}" data-nail-sys="${sys.code}">
              ${sys.label}
            </button>
          `).join('')}
        </div>
      </div>

      <div class="studio-section-block">
        <div class="studio-block-title"><span>3. Paleta de Colores (30 Tonos)</span><span style="color:var(--brand-primary);">${activeCol.name}</span></div>
        <div class="family-tabs">
          ${cat.color_families.map(f => `
            <button type="button" class="family-tab ${f.id === state.nail.familyId ? 'active' : ''}" data-nail-fam="${f.id}">
              ${f.label}
            </button>
          `).join('')}
        </div>
        <div class="swatch-grid">
          ${activeFam.colors.map(c => `
            <button type="button" class="swatch-chip ${c.id === state.nail.colorId ? 'active' : ''}" data-nail-col="${c.id}">
              <span class="swatch-circle" style="background:linear-gradient(135deg, ${c.hex} 0%, ${c.accent_hex} 100%);"></span>
              <span>${c.name}</span>
            </button>
          `).join('')}
        </div>
      </div>

      <div class="studio-section-block" style="margin-bottom:0;">
        <div class="studio-block-title"><span>4. Diseño y Acabado</span></div>
        <div class="visual-grid-5">
          ${cat.designs.map(d => `
            <button type="button" class="visual-tile ${d.code === state.nail.design ? 'active' : ''}" data-nail-des="${d.code}">
              ${Engine.svg.nail(state.nail.shape, activeCol.hex, activeCol.accent_hex, d.code)}
              <span class="t-name">${d.label}</span>
              ${d.extra_cop ? `<small class="t-meta">+${formatCOP(d.extra_cop)}</small>` : '<small class="t-meta">Base</small>'}
            </button>
          `).join('')}
        </div>
      </div>
    `;

    box.querySelectorAll('[data-nail-shape]').forEach(b => b.addEventListener('click', () => {
      state.nail.shape = b.getAttribute('data-nail-shape');
      renderNailControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-nail-len]').forEach(b => b.addEventListener('click', () => {
      state.nail.length = b.getAttribute('data-nail-len');
      renderNailControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-nail-sys]').forEach(b => b.addEventListener('click', () => {
      state.nail.system = b.getAttribute('data-nail-sys');
      renderNailControls(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-nail-fam]').forEach(b => b.addEventListener('click', () => {
      state.nail.familyId = b.getAttribute('data-nail-fam');
      renderNailControls();
    }));
    box.querySelectorAll('[data-nail-col]').forEach(b => b.addEventListener('click', () => {
      state.nail.colorId = b.getAttribute('data-nail-col');
      renderNailControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-nail-des]').forEach(b => b.addEventListener('click', () => {
      state.nail.design = b.getAttribute('data-nail-des');
      renderNailControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
  }

  function renderBrowControls() {
    const cat = getCatalog('BROW_STUDIO');
    if (!cat) return;
    const activePig = cat.pigments.find(p => p.id === state.brow.pigmentId) || cat.pigments[0];
    const box = $('studio-controls-container');
    box.innerHTML = `
      <div class="studio-section-block">
        <div class="studio-block-title"><span>1. Tipo de Arco</span></div>
        <div class="visual-grid-4">
          ${cat.arches.map(a => `
            <button type="button" class="visual-tile ${a.code === state.brow.arch ? 'active' : ''}" data-brow-arch="${a.code}">
              ${Engine.svg.brow(a.code, activePig.hex)}
              <span class="t-name">${a.label}</span>
              <small class="t-meta">${a.desc}</small>
            </button>
          `).join('')}
        </div>
      </div>

      <div class="studio-section-block">
        <div class="studio-block-title"><span>2. Técnica</span></div>
        <div class="vertical-pills" style="margin-bottom:0;">
          ${cat.techniques.map(t => `
            <button type="button" class="v-pill ${t.code === state.brow.technique ? 'active' : ''}" data-brow-tech="${t.code}">
              ${t.label}${t.extra_cop ? ` (+${formatCOP(t.extra_cop)})` : ''}
            </button>
          `).join('')}
        </div>
      </div>

      <div class="studio-section-block">
        <div class="studio-block-title"><span>3. Tono de Pigmento / Henna</span><span>${activePig.name}</span></div>
        <div class="swatch-grid" style="grid-template-columns: repeat(4, 1fr);">
          ${cat.pigments.map(p => `
            <button type="button" class="swatch-chip ${p.id === state.brow.pigmentId ? 'active' : ''}" data-brow-pig="${p.id}">
              <span class="swatch-circle" style="background:${p.hex};"></span>
              <span>${p.name}</span>
            </button>
          `).join('')}
        </div>
      </div>

      <label class="checkbox-row">
        <input type="checkbox" id="chk-brow-golden" ${state.brow.showGoldenRatio ? 'checked' : ''}>
        <span>📐 Mostrar líneas de Visagismo Áureo (inicio, arco y cola)</span>
      </label>
    `;

    box.querySelectorAll('[data-brow-arch]').forEach(b => b.addEventListener('click', () => {
      state.brow.arch = b.getAttribute('data-brow-arch');
      renderBrowControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-brow-tech]').forEach(b => b.addEventListener('click', () => {
      state.brow.technique = b.getAttribute('data-brow-tech');
      renderBrowControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-brow-pig]').forEach(b => b.addEventListener('click', () => {
      state.brow.pigmentId = b.getAttribute('data-brow-pig');
      renderBrowControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    const gChk = box.querySelector('#chk-brow-golden');
    if (gChk) gChk.addEventListener('change', () => {
      state.brow.showGoldenRatio = gChk.checked;
      renderCurrentStudioCanvas();
    });
  }

  function renderLashControls() {
    const cat = getCatalog('LASH_STUDIO');
    if (!cat) return;
    const box = $('studio-controls-container');
    box.innerHTML = `
      <div class="studio-section-block">
        <div class="studio-block-title"><span>1. Curvatura (Vista Perfil)</span></div>
        <div class="visual-grid-3">
          ${cat.curls.map(c => `
            <button type="button" class="visual-tile ${c.code === state.lash.curl ? 'active' : ''}" data-lash-curl="${c.code}">
              ${Engine.svg.lash(c.code)}
              <span class="t-name">${c.label}</span>
              <small class="t-meta">${c.desc}</small>
            </button>
          `).join('')}
        </div>
      </div>

      <div class="studio-section-block">
        <div class="studio-block-title"><span>2. Efecto / Mapa</span></div>
        <div class="vertical-pills" style="margin-bottom:0;">
          ${cat.effects.map(ef => `
            <button type="button" class="v-pill ${ef.code === state.lash.effect ? 'active' : ''}" data-lash-ef="${ef.code}">
              ${ef.label}
            </button>
          `).join('')}
        </div>
      </div>

      <div class="studio-section-block">
        <div class="studio-block-title"><span>3. Largo y Tono</span></div>
        <div class="family-tabs">
          ${cat.lengths.map(l => `
            <button type="button" class="family-tab ${l.code === state.lash.length ? 'active' : ''}" data-lash-len="${l.code}">${l.label}</button>
          `).join('')}
        </div>
        <div class="swatch-grid" style="grid-template-columns: repeat(4, 1fr);">
          ${cat.tones.map(t => `
            <button type="button" class="swatch-chip ${t.id === state.lash.toneId ? 'active' : ''}" data-lash-tone="${t.id}">
              <span class="swatch-circle" style="background:${t.hex};"></span>
              <span>${t.name}</span>
            </button>
          `).join('')}
        </div>
      </div>

      <div class="card" style="background:var(--surface-muted); padding:12px; font-size:12px;">
        <strong style="display:block; margin-bottom:4px;">📋 Cuidados para mayor duración</strong>
        <ul style="padding-left:18px; color:var(--text-muted); margin-bottom:6px;">
          ${cat.care_checklist.map(item => `<li>${item}</li>`).join('')}
        </ul>
      </div>
    `;

    box.querySelectorAll('[data-lash-curl]').forEach(b => b.addEventListener('click', () => {
      state.lash.curl = b.getAttribute('data-lash-curl');
      renderLashControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-lash-ef]').forEach(b => b.addEventListener('click', () => {
      state.lash.effect = b.getAttribute('data-lash-ef');
      renderLashControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-lash-len]').forEach(b => b.addEventListener('click', () => {
      state.lash.length = b.getAttribute('data-lash-len');
      renderLashControls(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-lash-tone]').forEach(b => b.addEventListener('click', () => {
      state.lash.toneId = b.getAttribute('data-lash-tone');
      renderLashControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
  }

  function renderHairControls() {
    const cat = getCatalog('HAIR_STUDIO');
    if (!cat) return;
    const activeFam = cat.color_families.find(f => f.id === state.hair.familyId) || cat.color_families[0];
    const allColors = cat.color_families.flatMap(f => f.colors);
    const activeCol = allColors.find(c => c.id === state.hair.colorId) || activeFam.colors[0];
    const activeTech = cat.techniques.find(t => t.code === state.hair.technique) || cat.techniques[0];
    const jump = Math.abs((activeCol.level || 5) - Number(state.hair.currentLevel || 3));
    const totalTechMin = activeTech.apply_min + activeTech.gap_min + activeTech.wash_min;

    const box = $('studio-controls-container');
    box.innerHTML = `
      <div class="studio-section-block">
        <div class="studio-block-title"><span>1. Tu Cabello Hoy</span></div>
        <div class="vertical-pills" style="margin-bottom:8px;">
          ${cat.lengths.map(l => `
            <button type="button" class="family-tab ${l.code === state.hair.length ? 'active' : ''}" data-hair-len="${l.code}">${l.label}</button>
          `).join('')}
        </div>
        <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap; font-size:12px;">
          <span>Densidad:</span>
          ${cat.densities.map(d => `
            <button type="button" class="family-tab ${d.code === state.hair.density ? 'active' : ''}" data-hair-den="${d.code}">${d.label}</button>
          `).join('')}
          <label style="margin-left:auto;">Tono actual (1-10):
            <input type="number" id="input-hair-level" min="1" max="10" value="${state.hair.currentLevel}" style="width:54px; padding:4px 6px; border-radius:6px; border:1px solid var(--border);">
          </label>
        </div>
      </div>

      <div class="studio-section-block">
        <div class="studio-block-title"><span>2. Técnica y Color Objetivo (20 Tonos)</span><span style="color:var(--brand-primary);">${activeCol.name}</span></div>
        <div class="vertical-pills" style="margin-bottom:8px;">
          ${cat.techniques.map(t => `
            <button type="button" class="v-pill ${t.code === state.hair.technique ? 'active' : ''}" data-hair-tech="${t.code}">${t.label}</button>
          `).join('')}
        </div>
        <div class="family-tabs">
          ${cat.color_families.map(f => `
            <button type="button" class="family-tab ${f.id === state.hair.familyId ? 'active' : ''}" data-hair-fam="${f.id}">${f.label}</button>
          `).join('')}
        </div>
        <div class="swatch-grid" style="grid-template-columns: repeat(5, 1fr);">
          ${activeFam.colors.map(c => `
            <button type="button" class="swatch-chip ${c.id === state.hair.colorId ? 'active' : ''}" data-hair-col="${c.id}">
              <span class="swatch-circle" style="background:${c.hex};"></span>
              <span>${c.name}</span>
            </button>
          `).join('')}
        </div>
      </div>

      <div class="studio-section-block" style="margin-bottom:0;">
        <div class="studio-block-title"><span>3. Desglose de Tiempo en Salón (${totalTechMin} min)</span></div>
        <div class="time-bar">
          <div class="time-seg-apply" style="flex:${activeTech.apply_min};">Aplicación ${activeTech.apply_min}m</div>
          <div class="time-seg-gap" style="flex:${activeTech.gap_min};">Exposición ${activeTech.gap_min}m</div>
          <div class="time-seg-wash" style="flex:${activeTech.wash_min};">Lavado ${activeTech.wash_min}m</div>
        </div>
        ${jump >= 4 ? `<div class="card" style="background:var(--warning-bg); border-color:#FDE68A; padding:10px; font-size:12px; color:var(--warning);">
          ⚠️ Salto de ${jump} niveles de tono: tu diseño se enviará a validación previa del colorista para proteger la fibra capilar.
        </div>` : ''}
      </div>
    `;

    box.querySelectorAll('[data-hair-len]').forEach(b => b.addEventListener('click', () => {
      state.hair.length = b.getAttribute('data-hair-len');
      renderHairControls(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-hair-den]').forEach(b => b.addEventListener('click', () => {
      state.hair.density = b.getAttribute('data-hair-den');
      renderHairControls(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-hair-tech]').forEach(b => b.addEventListener('click', () => {
      state.hair.technique = b.getAttribute('data-hair-tech');
      renderHairControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-hair-fam]').forEach(b => b.addEventListener('click', () => {
      state.hair.familyId = b.getAttribute('data-hair-fam');
      renderHairControls();
    }));
    box.querySelectorAll('[data-hair-col]').forEach(b => b.addEventListener('click', () => {
      state.hair.colorId = b.getAttribute('data-hair-col');
      renderHairControls(); renderCurrentStudioCanvas(); updateSummarySidebar();
    }));
    const lvl = box.querySelector('#input-hair-level');
    if (lvl) lvl.addEventListener('change', () => {
      state.hair.currentLevel = Math.max(1, Math.min(10, Number(lvl.value) || 3));
      renderHairControls(); updateSummarySidebar();
    });
  }

  function renderBarberControls() {
    const cat = getCatalog('BARBER_STUDIO');
    if (!cat) return;
    const box = $('non-canvas-studio-container');
    box.innerHTML = `
      <div class="studio-section-block">
        <div class="studio-block-title"><span>1. Elige tu Estilo de Corte</span></div>
        <div class="visual-grid-5">
          ${cat.cut_styles.map(cs => `
            <button type="button" class="visual-tile ${cs.code === state.barber.cutStyle ? 'active' : ''}" data-barber-cut="${cs.code}">
              ${Engine.svg.barber(cs.code)}
              <span class="t-name">${cs.label}</span>
              <small class="t-meta">${cs.desc}</small>
            </button>
          `).join('')}
        </div>
      </div>
      <div class="studio-section-block" style="margin-bottom:0;">
        <div class="studio-block-title"><span>2. Adicionales Express</span></div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
          ${cat.addons.map(ad => {
            const on = ad.code === 'beard_ritual' ? state.barber.beardRitual : state.barber.hotTowel;
            return `<button type="button" class="btn ${on ? 'btn-primary' : 'btn-secondary'} btn-sm" data-barber-addon="${ad.code}">
              ${on ? '✓ ' : '+ '}${ad.label} (+${formatCOP(ad.extra_cop)})
            </button>`;
          }).join('')}
        </div>
      </div>
    `;

    box.querySelectorAll('[data-barber-cut]').forEach(b => b.addEventListener('click', () => {
      state.barber.cutStyle = b.getAttribute('data-barber-cut');
      renderBarberControls(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-barber-addon]').forEach(b => b.addEventListener('click', () => {
      const code = b.getAttribute('data-barber-addon');
      if (code === 'beard_ritual') state.barber.beardRitual = !state.barber.beardRitual;
      else state.barber.hotTowel = !state.barber.hotTowel;
      renderBarberControls(); updateSummarySidebar();
    }));
  }

  function renderSkinControls() {
    const cat = getCatalog('SKIN_STUDIO');
    if (!cat) return;
    const box = $('non-canvas-studio-container');
    box.innerHTML = `
      <div class="card" style="background:var(--warning-bg); border-color:#FDE68A; padding:12px; font-size:12px; color:var(--warning); margin-bottom:14px;">
        <strong>🛡️ Atención Cosmética No Clínica:</strong> ${cat.disclaimer}
      </div>
      <div class="studio-section-block">
        <div class="studio-block-title"><span>1. Tipo de Piel Percibido</span></div>
        <div class="vertical-pills" style="margin-bottom:0;">
          ${cat.skin_types.map(t => `
            <button type="button" class="v-pill ${t.code === state.skin.skinType ? 'active' : ''}" data-skin-type="${t.code}">${t.label}</button>
          `).join('')}
        </div>
      </div>
      <div class="studio-section-block">
        <div class="studio-block-title"><span>2. Protocolo Cosmético</span></div>
        <div class="visual-grid-4">
          ${cat.protocols.map(p => `
            <button type="button" class="visual-tile ${p.code === state.skin.protocol ? 'active' : ''}" data-skin-prot="${p.code}">
              <span class="t-name">${p.label}</span>
              <small class="t-meta">${p.desc}</small>
            </button>
          `).join('')}
        </div>
      </div>
      <div class="studio-section-block">
        <div class="studio-block-title"><span>3. Preferencias de Comodidad en Cabina</span></div>
        <div class="vertical-pills" style="margin-bottom:0;">
          ${cat.comfort_preferences.map(pref => {
            const on = state.skin.comfort.includes(pref);
            return `<button type="button" class="family-tab ${on ? 'active' : ''}" data-skin-pref="${pref}">${on ? '✓ ' : '+ '}${pref}</button>`;
          }).join('')}
        </div>
      </div>
      <label class="checkbox-row">
        <input type="checkbox" id="chk-skin-nonmed" ${state.skin.nonMedicalAck ? 'checked' : ''}>
        <span>Entiendo y acepto que este servicio es exclusivamente cosmético ornamental (no médico).</span>
      </label>
    `;

    box.querySelectorAll('[data-skin-type]').forEach(b => b.addEventListener('click', () => {
      state.skin.skinType = b.getAttribute('data-skin-type');
      renderSkinControls(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-skin-prot]').forEach(b => b.addEventListener('click', () => {
      state.skin.protocol = b.getAttribute('data-skin-prot');
      renderSkinControls(); updateSummarySidebar();
    }));
    box.querySelectorAll('[data-skin-pref]').forEach(b => b.addEventListener('click', () => {
      const pref = b.getAttribute('data-skin-pref');
      if (state.skin.comfort.includes(pref)) state.skin.comfort = state.skin.comfort.filter(x => x !== pref);
      else state.skin.comfort.push(pref);
      renderSkinControls(); updateSummarySidebar();
    }));
    const ack = box.querySelector('#chk-skin-nonmed');
    if (ack) ack.addEventListener('change', () => { state.skin.nonMedicalAck = ack.checked; });
  }

  /* =========================================================================
     CANVAS EN VIVO, CÁMARA, ANCLAS DRAGGABLES Y ANÁLISIS REAL EN BACKEND
     ========================================================================= */
  function getCurrentCanvasConfig() {
    const v = state.activeVertical;
    const cat = getCatalog(v);
    const brief = buildCurrentDesignBrief(false);
    let accentHex = '#FFFFFF';
    let lengthScale = 1.0;

    if (v === 'NAIL_STUDIO' && cat) {
      const allCols = cat.color_families.flatMap(f => f.colors);
      const col = allCols.find(c => c.id === state.nail.colorId) || allCols[0];
      const ln = cat.lengths.find(l => l.code === state.nail.length) || cat.lengths[1];
      accentHex = col.accent_hex || '#FFFFFF';
      lengthScale = ln.scale || 1.0;
    }

    return {
      verticalCode: v,
      userPhotoImg: state.userPhotoImg,
      splitPct: Number($('compare-slider').value || 42),
      anchors: getAnchors(v),
      colorHex: brief.hex,
      accentHex,
      nailShape: state.nail.shape,
      nailLengthScale: lengthScale,
      designCode: state.nail.design,
      browArch: state.brow.arch,
      browTechnique: state.brow.technique,
      showGoldenRatio: state.brow.showGoldenRatio,
      lashCurl: state.lash.curl,
      lashEffect: state.lash.effect,
      hairTechnique: state.hair.technique,
    };
  }

  function renderCurrentStudioCanvas() {
    const brief = buildCurrentDesignBrief(false);
    $('active-look-badge').textContent = brief.name;
    Engine.renderStudioCanvas($('tryon-canvas'), getCurrentCanvasConfig());
  }

  function setupCanvasPointerDrag() {
    const canvas = $('tryon-canvas');
    if (!canvas) return;

    const getCanvasCoords = (ev) => {
      const rect = canvas.getBoundingClientRect();
      const scaleX = 720 / rect.width;
      const scaleY = 540 / rect.height;
      return {
        x: (ev.clientX - rect.left) * scaleX,
        y: (ev.clientY - rect.top) * scaleY,
      };
    };

    canvas.addEventListener('pointerdown', (ev) => {
      if (!state.userPhotoImg || state.activeVertical !== 'NAIL_STUDIO') return;
      const pos = getCanvasCoords(ev);
      const nails = getAnchors('NAIL_STUDIO').nails || [];
      let bestIdx = -1;
      let bestDist = 48;
      nails.forEach((n, idx) => {
        const d = Math.hypot(pos.x - n.x, pos.y - n.y);
        if (d < bestDist) { bestDist = d; bestIdx = idx; }
      });
      if (bestIdx >= 0) {
        state.draggingNailIndex = bestIdx;
        canvas.setPointerCapture(ev.pointerId);
      }
    });

    canvas.addEventListener('pointermove', (ev) => {
      if (state.draggingNailIndex < 0) return;
      const pos = getCanvasCoords(ev);
      const nails = getAnchors('NAIL_STUDIO').nails;
      nails[state.draggingNailIndex].x = Math.max(30, Math.min(690, pos.x));
      nails[state.draggingNailIndex].y = Math.max(30, Math.min(510, pos.y));
      renderCurrentStudioCanvas();
    });

    const endDrag = () => { state.draggingNailIndex = -1; };
    canvas.addEventListener('pointerup', endDrag);
    canvas.addEventListener('pointercancel', endDrag);
  }

  function requestPrivacyThen(actionType) {
    if ($('chk-consent-photo').checked && $('chk-consent-delete').checked) {
      if (actionType === 'camera') openLiveCamera();
      else $('input-photo-file').click();
      return;
    }
    state.pendingPrivacyAction = actionType;
    $('consent-modal').classList.remove('hidden');
  }

  async function openLiveCamera() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      showToast('Tu navegador no soporta cámara en vivo. Usa "Subir mi Foto".');
      return;
    }
    try {
      const facing = state.activeVertical === 'NAIL_STUDIO' ? 'environment' : 'user';
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: facing }, width: { ideal: 960 }, height: { ideal: 720 } },
        audio: false,
      });
      state.cameraStream = stream;
      const video = $('camera-video');
      video.srcObject = stream;
      video.classList.remove('hidden');
      $('tryon-canvas').classList.add('hidden');
      $('camera-guide-overlay').classList.remove('hidden');
      $('btn-take-snapshot').classList.remove('hidden');
      $('btn-close-camera').classList.remove('hidden');
    } catch (_) {
      showToast('No pudimos abrir la cámara. Puedes subir una foto de tu galería.');
    }
  }

  function stopCamera() {
    if (state.cameraStream) {
      state.cameraStream.getTracks().forEach(t => t.stop());
      state.cameraStream = null;
    }
    const video = $('camera-video');
    if (video) {
      video.srcObject = null;
      video.classList.add('hidden');
    }
    $('tryon-canvas').classList.remove('hidden');
    $('camera-guide-overlay').classList.add('hidden');
    $('btn-take-snapshot').classList.add('hidden');
    $('btn-close-camera').classList.add('hidden');
  }

  function captureCameraSnapshot() {
    const video = $('camera-video');
    if (!video || !video.videoWidth) return;
    const temp = document.createElement('canvas');
    temp.width = 720;
    temp.height = 540;
    temp.getContext('2d').drawImage(video, 0, 0, 720, 540);
    const dataUrl = temp.toDataURL('image/jpeg', 0.9);
    stopCamera();
    processUserPhoto(dataUrl);
  }

  function handleFileUpload(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (e) => processUserPhoto(e.target.result);
    reader.readAsDataURL(file);
    event.target.value = '';
  }

  function handleInspirationFile(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (e) => {
      const img = new Image();
      img.onload = () => {
        const c = document.createElement('canvas');
        const max = 640;
        const ratio = Math.min(max / img.width, max / img.height, 1);
        c.width = Math.round(img.width * ratio);
        c.height = Math.round(img.height * ratio);
        c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
        state.inspirationPhotoDataUrl = c.toDataURL('image/jpeg', 0.78);
        $('inspiration-status').textContent = '✓ Foto de referencia adjunta para tu especialista.';
        showToast('Foto de referencia adjunta a tu cita.');
      };
      img.src = e.target.result;
    };
    reader.readAsDataURL(file);
  }

  async function processUserPhoto(dataUrl) {
    showToast('Limpiando metadatos EXIF y calibrando tu foto...');
    try {
      const res = await fetch(`/api/v1/public/tenants/${encodeURIComponent(SLUG)}/tryon-analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          vertical_code: state.activeVertical,
          image_base64: dataUrl,
          consent_biometric: $('chk-consent-photo').checked,
          consent_ephemeral: $('chk-consent-delete').checked,
          consent_zdr: $('chk-consent-delete').checked,
        }),
      });
      const data = await res.json();
      if (!res.ok) { showToast(data.detail || 'No pudimos procesar la foto.'); return; }

      $('skin-analysis-box').classList.remove('hidden');
      $('skin-undertone-title').textContent = `✨ Armonía detectada: ${data.skin_analysis.undertone_label}`;
      $('skin-undertone-sub').textContent = 'Metadatos GPS eliminados. Arrastra el deslizador o ajusta el diseño sobre tu foto.';

      const img = new Image();
      img.onload = () => {
        state.userPhotoImg = img;
        state.userPhotoDataUrl = data.sanitized_preview_data_url || dataUrl;
        $('btn-reset-model').classList.remove('hidden');
        $('photo-adjust-bar').classList.toggle('hidden', state.activeVertical !== 'NAIL_STUDIO');
        renderCurrentStudioCanvas();
      };
      img.src = data.sanitized_preview_data_url || dataUrl;
    } catch (_) {
      showToast('Error al procesar la foto.');
    }
  }

  function resetToDemoModel() {
    state.userPhotoImg = null;
    state.userPhotoDataUrl = null;
    $('btn-reset-model').classList.add('hidden');
    $('photo-adjust-bar').classList.add('hidden');
    $('skin-analysis-box').classList.add('hidden');
    renderCurrentStudioCanvas();
  }

  /* =========================================================================
     SERVICIOS, CALENDARIO Y CONFIRMACIÓN
     ========================================================================= */
  function renderServices() {
    const grid = $('services-grid');
    const services = (state.bootstrap.services || []).filter(s => s.vertical_code === state.activeVertical);
    if (!services.length) {
      grid.innerHTML = '<p style="color:var(--text-muted); font-size:13px;">Aún no hay servicios en esta categoría. Puedes agregarlos desde el Panel Admin.</p>';
      return;
    }

    grid.innerHTML = services.map(s => {
      const isSelected = state.selectedServiceIds.includes(s.id);
      return `
        <div class="service-card ${isSelected ? 'selected' : ''}" data-service-id="${s.id}">
          <div>
            <h3>${s.name}</h3>
            <p>${s.description || ''}</p>
          </div>
          <div class="service-footer">
            <div>
              <div class="service-price">${formatCOP(s.price_cop)}</div>
              <small style="color:var(--text-muted); font-size:12px;">⏱ ${s.work_duration_min} min</small>
            </div>
            <span class="badge ${isSelected ? 'badge-primary' : ''}">
              ${isSelected ? '✓ Elegido' : '+ Elegir'}
            </span>
          </div>
        </div>
      `;
    }).join('');

    grid.querySelectorAll('.service-card').forEach(card => {
      card.addEventListener('click', () => {
        const sid = card.getAttribute('data-service-id');
        if (state.selectedServiceIds.includes(sid)) {
          state.selectedServiceIds = state.selectedServiceIds.filter(id => id !== sid);
        } else {
          state.selectedServiceIds.push(sid);
        }
        state.selectedSlot = null;
        renderServices();
        updateSummarySidebar();
      });
    });
  }

  function renderProfessionalsSelect() {
    const sel = $('select-professional');
    const pros = state.bootstrap.professionals || [];
    let html = pros.length > 1 ? '<option value="ANY">Cualquier especialista disponible</option>' : '';
    pros.forEach(p => { html += `<option value="${p.id}">${p.display_name} · ${p.role}</option>`; });
    sel.innerHTML = html;
    state.selectedProId = pros.length === 1 ? pros[0].id : 'ANY';
  }

  function renderDaysStrip() {
    const strip = $('days-strip');
    const days = state.bootstrap.upcoming_days || [];
    strip.innerHTML = days.map(d => `
      <button type="button" class="day-btn ${d.iso === state.selectedDateIso ? 'active' : ''}" data-iso="${d.iso}" ${d.is_open ? '' : 'disabled'}>
        <span class="d-wk">${d.weekday}</span>
        <span class="d-num">${d.day_num}</span>
        <span class="d-mo">${d.is_holiday ? 'Festivo' : d.month}</span>
      </button>
    `).join('');

    strip.querySelectorAll('.day-btn:not(:disabled)').forEach(btn => {
      btn.addEventListener('click', () => {
        state.selectedDateIso = btn.getAttribute('data-iso');
        state.selectedSlot = null;
        renderDaysStrip();
        fetchAvailability();
      });
    });
  }

  async function fetchAvailability() {
    if (!state.selectedDateIso || state.selectedServiceIds.length === 0) return;
    const brief = buildCurrentDesignBrief(false);

    $('slots-status-banner').textContent = 'Consultando horarios reales...';
    $('slots-morning-wrap').classList.add('hidden');
    $('slots-afternoon-wrap').classList.add('hidden');
    $('slots-empty-box').classList.add('hidden');
    $('btn-step2-next').disabled = true;

    try {
      const res = await fetch(`/api/v1/public/tenants/${encodeURIComponent(SLUG)}/availability`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          date: state.selectedDateIso,
          service_ids: state.selectedServiceIds,
          professional_id: state.selectedProId,
          extra_minutes: brief.extra_minutes,
          extra_price_cop: brief.extra_price_cop,
        }),
      });
      const data = await res.json();
      state.availabilityData = data;

      if (!data.is_open || !data.slots || data.slots.length === 0) {
        $('slots-status-banner').textContent = '';
        $('slots-empty-box').classList.remove('hidden');
        $('slots-empty-reason').textContent = data.closed_reason || 'Sin cupos libres ese día. Elige otra fecha.';
        return;
      }

      const hol = data.is_holiday ? ' · Festivo Colombia' : '';
      $('slots-status-banner').textContent = `${data.slots.length} horarios disponibles · Duración total: ${data.total_work_min} min${hol}`;
      renderSlotGroup('slots-morning', 'slots-morning-wrap', data.slots.filter(s => s.period === 'Mañana'));
      renderSlotGroup('slots-afternoon', 'slots-afternoon-wrap', data.slots.filter(s => s.period === 'Tarde'));
      updateSummarySidebar();
    } catch (_) {
      $('slots-status-banner').textContent = 'No pudimos consultar la agenda. Intenta nuevamente.';
    }
  }

  function renderSlotGroup(containerId, wrapId, slots) {
    const wrap = $(wrapId);
    const box = $(containerId);
    if (!slots.length) { wrap.classList.add('hidden'); return; }
    wrap.classList.remove('hidden');
    box.innerHTML = slots.map(s => `
      <button type="button" class="slot-btn ${state.selectedSlot && state.selectedSlot.start_time === s.start_time ? 'active' : ''}" data-start="${s.start_time}">
        ${s.label_12h}
      </button>
    `).join('');

    box.querySelectorAll('.slot-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const st = btn.getAttribute('data-start');
        state.selectedSlot = slots.find(x => x.start_time === st) || null;
        renderSlotGroup('slots-morning', 'slots-morning-wrap', (state.availabilityData.slots || []).filter(s => s.period === 'Mañana'));
        renderSlotGroup('slots-afternoon', 'slots-afternoon-wrap', (state.availabilityData.slots || []).filter(s => s.period === 'Tarde'));
        $('btn-step2-next').disabled = !state.selectedSlot;
        updateSummarySidebar();
      });
    });
  }

  function prepareStep3Preview() {
    const brief = buildCurrentDesignBrief(true);
    $('step3-design-title').textContent = brief.name;
    $('step3-design-chips').innerHTML = (brief.chips || []).map(c => `<span class="badge">${c}</span>`).join('');
    const thumb = $('step3-design-thumb');
    if (brief.preview_snapshot_data_url) {
      thumb.src = brief.preview_snapshot_data_url;
      thumb.classList.remove('hidden');
    } else {
      thumb.classList.add('hidden');
    }
    $('chk-tech-validation').checked = Boolean(brief.is_complex);
    // VETO-06: En Skin Studio ocultar notas de texto libre
    $('client-notes-field').classList.toggle('hidden', state.activeVertical === 'SKIN_STUDIO');
  }

  function updateDepositNotice() {
    const dep = (state.availabilityData && state.availabilityData.deposit_required_cop) || 0;
    $('deposit-notice').textContent = dep > 0
      ? `Para citas desde $ 120.000 o > 90 min se sugiere anticipo de ${formatCOP(dep)} (retracto 5 días hábiles Ley 1480).`
      : 'No requiere anticipo obligatorio: puedes pagar en el salón o por Bre-B / Wompi.';
  }

  function updateSummarySidebar() {
    const services = (state.bootstrap && state.bootstrap.services) || [];
    const chosen = services.filter(s => state.selectedServiceIds.includes(s.id));
    const brief = buildCurrentDesignBrief(false);

    $('summary-look-dot').style.background = brief.hex;
    $('summary-look-name').textContent = brief.name;
    $('summary-look-sub').textContent = (brief.chips || []).slice(0, 3).join(' · ');

    const deltaParts = [];
    if (brief.extra_minutes > 0) deltaParts.push(`+${brief.extra_minutes} min`);
    if (brief.extra_price_cop > 0) deltaParts.push(`+${formatCOP(brief.extra_price_cop)}`);
    $('studio-delta-badge').textContent = deltaParts.length ? deltaParts.join(' · ') : 'Diseño incluido';

    const listEl = $('summary-services-list');
    if (!chosen.length) {
      listEl.innerHTML = 'Elige al menos un servicio.';
    } else {
      let html = chosen.map(s => `<div class="summary-row" style="font-size:13px;"><span>${s.name}</span><strong>${formatCOP(s.price_cop)}</strong></div>`).join('');
      if (brief.extra_price_cop > 0) {
        html += `<div class="summary-row" style="font-size:12px; color:var(--text-muted);"><span>Personalización (${brief.name})</span><strong>+${formatCOP(brief.extra_price_cop)}</strong></div>`;
      }
      listEl.innerHTML = html;
    }

    const totalMin = chosen.reduce((acc, s) => acc + s.work_duration_min, 0) + brief.extra_minutes;
    const totalCop = chosen.reduce((acc, s) => acc + s.price_cop, 0) + brief.extra_price_cop;
    $('summary-duration').textContent = `${totalMin} min`;
    $('summary-total').textContent = formatCOP(totalCop);
    $('mob-bar-meta').textContent = `${totalMin} min · ${brief.name}`;
    $('mob-bar-total').textContent = formatCOP(totalCop);

    if (state.selectedSlot && state.selectedDateIso) {
      $('summary-schedule-box').classList.remove('hidden');
      $('summary-date').textContent = state.selectedDateIso;
      $('summary-time').textContent = `${state.selectedSlot.label_12h} (fin ${state.selectedSlot.end_time})`;
      $('summary-pro').textContent = state.selectedSlot.professional_name;
    } else {
      $('summary-schedule-box').classList.add('hidden');
    }

    const dep = (state.availabilityData && state.availabilityData.deposit_required_cop) || 0;
    if (dep > 0) {
      $('summary-deposit-row').classList.remove('hidden');
      $('summary-deposit').textContent = formatCOP(dep);
    } else {
      $('summary-deposit-row').classList.add('hidden');
    }
  }

  async function submitBooking() {
    const errBox = $('booking-error-msg');
    errBox.classList.add('hidden');

    const name = $('input-client-name').value.trim();
    const phone = $('input-client-phone').value.trim();
    const notes = state.activeVertical === 'SKIN_STUDIO' ? '' : $('input-client-notes').value.trim();

    if (name.length < 2) {
      errBox.textContent = 'Escribe tu nombre completo.';
      errBox.classList.remove('hidden');
      return;
    }
    if (phone.replace(/\D/g, '').length < 7) {
      errBox.textContent = 'Ingresa un número de WhatsApp válido.';
      errBox.classList.remove('hidden');
      return;
    }

    const brief = buildCurrentDesignBrief(true);
    const needsVal = $('chk-tech-validation').checked;

    $('btn-confirm-booking').disabled = true;
    $('btn-confirm-booking').textContent = 'Enviando cita y diseño...';

    try {
      const res = await fetch(`/api/v1/public/tenants/${encodeURIComponent(SLUG)}/appointments`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          date: state.selectedDateIso,
          start_time: state.selectedSlot.start_time,
          service_ids: state.selectedServiceIds,
          professional_id: state.selectedSlot.professional_id,
          client_name: name,
          client_phone: phone,
          payment_method: state.paymentMethod,
          look_reference: { name: brief.name, hex: brief.hex, chips: brief.chips },
          design_brief: brief,
          extra_minutes: brief.extra_minutes,
          extra_price_cop: brief.extra_price_cop,
          needs_tech_validation: needsVal,
          notes,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        errBox.textContent = data.detail || 'No pudimos guardar la reserva.';
        errBox.classList.remove('hidden');
        $('btn-confirm-booking').disabled = false;
        $('btn-confirm-booking').textContent = '✨ Confirmar Cita y Enviar Diseño';
        return;
      }
      renderConfirmation(data, brief);
    } catch (_) {
      errBox.textContent = 'Error de conexión. Intenta nuevamente.';
      errBox.classList.remove('hidden');
      $('btn-confirm-booking').disabled = false;
      $('btn-confirm-booking').textContent = '✨ Confirmar Cita y Enviar Diseño';
    }
  }

  function renderConfirmation(apt, brief) {
    [1, 2, 3].forEach(n => {
      $(`step-panel-${n}`).classList.add('hidden');
      $(`stepper-${n}`).classList.remove('active');
      $(`stepper-${n}`).classList.add('done');
    });
    $('step-panel-done').classList.remove('hidden');
    $('mobile-sticky-bar').classList.add('hidden');

    const tenant = state.bootstrap.tenant;
    const isPendingVal = apt.status === 'PENDING_TECH_VALIDATION';
    $('done-code-badge').textContent = isPendingVal
      ? `⏳ En Revisión de Diseño · ${apt.code}`
      : `✓ Reserva Confirmada · ${apt.code}`;
    $('done-code-badge').className = `badge ${isPendingVal ? 'badge-warning' : 'badge-success'}`;
    $('done-heading').textContent = isPendingVal
      ? '¡Tu diseño fue enviado a revisión!'
      : '¡Tu cita y diseño están agendados!';
    $('done-subtitle').textContent = isPendingVal
      ? `${apt.professional_name} revisará tu ficha visual y confirmará si requiere algún ajuste de tiempo antes de tu llegada.`
      : `Te esperamos en ${tenant.brand_name}${tenant.municipality ? ' (' + tenant.municipality + ')' : ''}.`;

    if (brief) {
      $('done-design-box').classList.remove('hidden');
      $('done-design-title').textContent = brief.name;
      $('done-design-chips').innerHTML = (brief.chips || []).map(c => `<span class="badge">${c}</span>`).join('');
      const thumb = $('done-design-thumb');
      if (brief.preview_snapshot_data_url) {
        thumb.src = brief.preview_snapshot_data_url;
        thumb.classList.remove('hidden');
      } else {
        thumb.classList.add('hidden');
      }
    }

    $('done-details-card').innerHTML = `
      <div class="summary-row"><span>Clienta</span><strong>${apt.client_name}</strong></div>
      <div class="summary-row"><span>Servicios</span><strong>${apt.service_names.join(', ')}</strong></div>
      <div class="summary-row"><span>Fecha</span><strong>${apt.date}</strong></div>
      <div class="summary-row"><span>Horario</span><strong>${apt.start_time} a ${apt.end_time}</strong></div>
      <div class="summary-row"><span>Especialista</span><strong>${apt.professional_name}</strong></div>
      <div class="summary-row summary-total"><span>Total</span><span>${formatCOP(apt.total_cop)}</span></div>
    `;

    const payBox = $('done-payment-box');
    if (apt.payment_checkout && apt.payment_checkout.method === 'BRE_B') {
      payBox.classList.remove('hidden');
      payBox.innerHTML = `<strong style="display:block; margin-bottom:4px;">📱 Pago rápido Bre-B</strong><p style="font-size:13px;">Valor: <strong>${formatCOP(apt.payment_checkout.amount_cop)}</strong> · Llave: <strong>${apt.payment_checkout.llave_breb}</strong> · Ref: ${apt.code}</p>`;
    } else if (apt.payment_checkout && apt.payment_checkout.method === 'WOMPI') {
      payBox.classList.remove('hidden');
      payBox.innerHTML = `<strong style="display:block; margin-bottom:6px;">💳 Link Seguro Wompi</strong><a href="${apt.payment_checkout.redirect_url}" target="_blank" class="btn btn-primary btn-sm">Ir a pagar ${formatCOP(apt.payment_checkout.amount_cop)} →</a>`;
    } else {
      payBox.classList.add('hidden');
    }

    const cleanPhone = (tenant.whatsapp_e164 || '').replace(/[^\d]/g, '');
    const waText =
      `Hola ${tenant.brand_name}! Agendé mi cita y envié mi diseño:\n` +
      `• Código: ${apt.code}\n` +
      `• Nombre: ${apt.client_name}\n` +
      `• Servicio: ${apt.service_names.join(', ')}\n` +
      `• Diseño armado: ${brief.name} (${(brief.chips || []).join(', ')})\n` +
      `• Fecha y hora: ${apt.date} a las ${apt.start_time} con ${apt.professional_name}`;
    $('btn-done-whatsapp').href = cleanPhone
      ? `https://wa.me/${cleanPhone}?text=${encodeURIComponent(waText)}`
      : `https://wa.me/?text=${encodeURIComponent(waText)}`;
  }

  document.addEventListener('DOMContentLoaded', init);
})();
