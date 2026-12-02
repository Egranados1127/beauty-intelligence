/**
 * Centro de Control White-Label (Panel de Administración y Agenda) — BEAUTY INTELLIGENCE
 */
(function () {
  'use strict';

  function extractSlugFromPath() {
    const match = window.location.pathname.match(/^\/s\/([^/]+)\/admin/);
    return match ? decodeURIComponent(match[1]) : 'default';
  }

  const state = {
    slug: extractSlugFromPath(),
    dashboard: null,
    pendingLogoDataUrl: null,
    logoCleared: false,
  };

  function $(id) {
    return document.getElementById(id);
  }

  function formatCOP(val) {
    return '$ ' + Number(val || 0).toLocaleString('es-CO');
  }

  function showToast(msg) {
    const el = $('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(window.__admToast);
    window.__admToast = setTimeout(() => el.classList.remove('show'), 3500);
  }

  function hexToRgba(hex, alpha) {
    const clean = (hex || '#8B2635').replace('#', '');
    if (clean.length !== 6) return `rgba(139, 38, 53, ${alpha})`;
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  function applyLiveTheme(primary, accent, bg) {
    const root = document.documentElement;
    if (primary) {
      root.style.setProperty('--brand-primary', primary);
      root.style.setProperty('--brand-primary-soft', hexToRgba(primary, 0.09));
    }
    if (accent) root.style.setProperty('--brand-accent', accent);
    if (bg) root.style.setProperty('--brand-bg', bg);
  }

  async function init() {
    bindEvents();
    await loadDashboard();
  }

  function bindEvents() {
    document.querySelectorAll('.admin-tab').forEach(tab => {
      tab.addEventListener('click', () => {
        const target = tab.getAttribute('data-tab');
        document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        ['brand', 'agenda', 'catalog', 'finance', 'compliance'].forEach(name => {
          $(`tab-${name}`).classList.toggle('hidden', name !== target);
        });
      });
    });

    $('adm-tenant-selector').addEventListener('change', (e) => {
      const nextSlug = e.target.value;
      window.location.href = `/s/${encodeURIComponent(nextSlug)}/admin`;
    });

    $('btn-open-new-tenant').addEventListener('click', () => {
      $('new-tenant-panel').classList.remove('hidden');
    });
    $('btn-close-new-tenant').addEventListener('click', () => {
      $('new-tenant-panel').classList.add('hidden');
    });
    $('btn-submit-new-tenant').addEventListener('click', createNewTenant);

    $('btn-copy-link').addEventListener('click', async () => {
      const link = $('share-link-display').textContent.trim();
      if (navigator.clipboard) {
        await navigator.clipboard.writeText(link);
        showToast('¡Enlace copiado! Pégalo en WhatsApp o en tu perfil de Instagram.');
      }
    });

    // Logo upload con redimensionado limpio
    $('input-logo-upload').addEventListener('change', handleLogoFile);
    $('btn-remove-logo').addEventListener('click', () => {
      state.pendingLogoDataUrl = '';
      state.logoCleared = true;
      const mono = ($('bf-brand-name').value || 'BI').trim().slice(0, 2).toUpperCase();
      $('brand-logo-preview').innerHTML = mono;
      showToast('Logo removido. Guarda cambios para aplicar.');
    });

    // Presets y pickers de color en vivo
    $('color-presets').querySelectorAll('button').forEach(btn => {
      btn.addEventListener('click', () => {
        const p = btn.getAttribute('data-p');
        const a = btn.getAttribute('data-a');
        const b = btn.getAttribute('data-b');
        $('bf-color-primary').value = p;
        $('bf-color-accent').value = a;
        $('bf-color-bg').value = b;
        applyLiveTheme(p, a, b);
      });
    });

    ['bf-color-primary', 'bf-color-accent', 'bf-color-bg'].forEach(id => {
      $(id).addEventListener('input', () => {
        applyLiveTheme($('bf-color-primary').value, $('bf-color-accent').value, $('bf-color-bg').value);
      });
    });

    $('btn-save-brand').addEventListener('click', saveBrandSettings);
    $('btn-refresh-agenda').addEventListener('click', loadDashboard);
    $('btn-add-service').addEventListener('click', addNewService);
    $('btn-add-pro').addEventListener('click', addNewProfessional);
    $('btn-export-csv').addEventListener('click', exportReceiptsCsv);
    $('btn-file-arco').addEventListener('click', fileArcoRequest);
    $('btn-close-lightbox').addEventListener('click', () => {
      $('design-lightbox-modal').classList.add('hidden');
    });
  }

  async function loadDashboard() {
    try {
      const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/dashboard`);
      if (!res.ok) throw new Error('No se pudo cargar el panel del salón.');
      state.dashboard = await res.json();
      state.slug = state.dashboard.tenant.slug;
      state.pendingLogoDataUrl = null;
      state.logoCleared = false;

      renderHeaderAndShare(state.dashboard);
      renderBrandForm(state.dashboard);
      renderAgenda(state.dashboard);
      renderCatalogAndTeam(state.dashboard);
      renderFinance(state.dashboard);
      renderCompliance(state.dashboard);
    } catch (err) {
      showToast(err.message || 'Error al cargar datos.');
    }
  }

  function renderHeaderAndShare(data) {
    const t = data.tenant;
    applyLiveTheme(t.theme.primary_color, t.theme.accent_color, t.theme.bg_color);
    document.title = `Admin · ${t.brand_name}`;

    $('adm-header-name').textContent = t.brand_name;
    $('adm-header-city').textContent = t.municipality ? `📍 ${t.municipality}` : '';
    const hdrLogo = $('adm-header-logo');
    if (t.logo_data_url) {
      hdrLogo.innerHTML = `<img src="${t.logo_data_url}" alt="Logo">`;
    } else {
      hdrLogo.textContent = t.monogram || t.brand_name.slice(0, 2).toUpperCase();
    }

    $('btn-preview-client').href = `/s/${t.slug}`;

    // Selector multi-tenant
    const sel = $('adm-tenant-selector');
    sel.innerHTML = (data.all_tenants || []).map(item =>
      `<option value="${item.slug}" ${item.slug === t.slug ? 'selected' : ''}>🏪 ${item.brand_name}</option>`
    ).join('');

    // Enlace compartible por WhatsApp (prioriza URL publica HTTPS del tunel o nube)
    const origin = window.location.origin;
    const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
    const publicBase = data.share_info && data.share_info.public_base_url;
    const lanIp = data.share_info && data.share_info.lan_ip;
    const port = window.location.port ? `:${window.location.port}` : '';
    let shareUrl = `${origin}/s/${t.slug}`;
    let shareHint = 'Enlace directo HTTPS listo para WhatsApp, Instagram Bio y códigos QR (funciona en cualquier celular 4G/5G o Wi-Fi).';
    if (publicBase) {
      shareUrl = `${publicBase}/s/${t.slug}`;
    } else if (isLocal && lanIp && lanIp !== '127.0.0.1') {
      shareUrl = `http://${lanIp}${port}/s/${t.slug}`;
      shareHint = `💡 Modo local Wi-Fi: abre iniciar_beauty_intelligence.bat para activar el túnel HTTPS público y compartirlo por 4G/5G.`;
    }

    $('share-link-display').textContent = shareUrl;
    $('share-lan-hint').textContent = shareHint;

    const waMessage =
      `✨ ¡Hola! Ya puedes ver nuestros servicios, probar tonos con tu foto y agendar tu cita en línea en *${t.brand_name}*:\n\n` +
      `${shareUrl}\n\n` +
      `No necesitas descargar ninguna aplicación 📲`;
    $('btn-send-wa-link').href = `https://wa.me/?text=${encodeURIComponent(waMessage)}`;
  }

  function renderBrandForm(data) {
    const t = data.tenant;
    const prevLogo = $('brand-logo-preview');
    if (t.logo_data_url) {
      prevLogo.innerHTML = `<img src="${t.logo_data_url}" alt="Logo">`;
    } else {
      prevLogo.textContent = t.monogram || t.brand_name.slice(0, 2).toUpperCase();
    }

    $('bf-brand-name').value = t.brand_name || '';
    $('bf-owner-name').value = t.owner_name || '';
    $('bf-slogan').value = t.slogan || '';
    $('bf-municipality').value = t.municipality || '';
    $('bf-address').value = t.address || '';
    $('bf-whatsapp').value = t.whatsapp_e164 || '';
    $('bf-hours').value = t.business_hours || '';

    $('bf-color-primary').value = t.theme.primary_color || '#8B2635';
    $('bf-color-accent').value = t.theme.accent_color || '#C8A27A';
    $('bf-color-bg').value = t.theme.bg_color || '#FCF9F6';

    const wcag = data.wcag_contrast || { ratio: 5.0, passes_aa: true };
    const badge = $('wcag-badge');
    badge.textContent = wcag.passes_aa
      ? `✓ Contraste óptimo (${wcag.ratio}:1)`
      : `⚠ Contraste bajo (${wcag.ratio}:1) — oscurece tu color principal`;
    badge.className = `badge ${wcag.passes_aa ? 'badge-success' : 'badge-warning'}`;

    const activeSet = new Set(t.active_verticals || []);
    $('vertical-checkboxes').querySelectorAll('input[type="checkbox"]').forEach(chk => {
      chk.checked = activeSet.has(chk.value);
    });
  }

  function handleLogoFile(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (e) => {
      const img = new Image();
      img.onload = () => {
        const c = document.createElement('canvas');
        const size = 256;
        c.width = size;
        c.height = size;
        const ctx = c.getContext('2d');
        // Recorte cuadrado centrado para icono de logo limpio
        const minSide = Math.min(img.width, img.height);
        const sx = (img.width - minSide) / 2;
        const sy = (img.height - minSide) / 2;
        ctx.drawImage(img, sx, sy, minSide, minSide, 0, 0, size, size);
        const dataUrl = c.toDataURL('image/png', 0.9);
        state.pendingLogoDataUrl = dataUrl;
        state.logoCleared = false;
        $('brand-logo-preview').innerHTML = `<img src="${dataUrl}" alt="Nuevo Logo">`;
        showToast('Logo cargado. Haz clic en "Guardar Cambios" para publicarlo.');
      };
      img.src = e.target.result;
    };
    reader.readAsDataURL(file);
  }

  async function saveBrandSettings() {
    const active_verticals = [];
    $('vertical-checkboxes').querySelectorAll('input[type="checkbox"]:checked').forEach(chk => {
      active_verticals.push(chk.value);
    });
    if (!active_verticals.length) {
      showToast('Deja al menos una especialidad activa.');
      return;
    }

    const payload = {
      brand_name: $('bf-brand-name').value.trim(),
      owner_name: $('bf-owner-name').value.trim(),
      slogan: $('bf-slogan').value.trim(),
      municipality: $('bf-municipality').value.trim(),
      address: $('bf-address').value.trim(),
      whatsapp_e164: $('bf-whatsapp').value.trim(),
      business_hours: $('bf-hours').value.trim(),
      active_verticals,
      theme: {
        primary_color: $('bf-color-primary').value,
        accent_color: $('bf-color-accent').value,
        bg_color: $('bf-color-bg').value,
      },
    };
    if (state.pendingLogoDataUrl !== null) {
      payload.logo_data_url = state.pendingLogoDataUrl;
    } else if (state.logoCleared) {
      payload.logo_data_url = '';
    }

    const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/brand`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const err = await res.json();
      showToast(err.detail || 'No se pudieron guardar los cambios.');
      return;
    }
    showToast('✨ ¡Tu marca y App de WhatsApp han sido actualizadas!');
    await loadDashboard();
  }

  window.__openDesignZoom = function (src, title) {
    $('lightbox-title').textContent = title || 'Diseño enviado por la clienta';
    $('lightbox-img').src = src;
    $('design-lightbox-modal').classList.remove('hidden');
  };

  function renderAgenda(data) {
    const list = $('agenda-list');
    const banner = $('pending-validations-banner');
    const apts = data.appointments || [];
    const pendingCount = (data.metrics && data.metrics.pending_validations_count) || 0;

    if (pendingCount > 0) {
      banner.textContent = `🎨 Tienes ${pendingCount} diseño(s) esperando tu validación técnica previa antes de la cita.`;
      banner.classList.remove('hidden');
    } else {
      banner.classList.add('hidden');
    }

    if (!apts.length) {
      list.innerHTML = `
        <div class="card" style="background:var(--surface-muted); text-align:center; padding:32px;">
          <strong style="display:block; margin-bottom:6px;">Aún no tienes citas agendadas</strong>
          <p style="font-size:13px; color:var(--text-muted); margin-bottom:14px;">Abre tu link de clienta arriba, arma un diseño y agenda una cita de prueba para ver cómo llega aquí al instante.</p>
          <a href="/s/${data.tenant.slug}" target="_blank" class="btn btn-whatsapp btn-sm">Probar agendando una cita</a>
        </div>
      `;
      return;
    }

    const statusLabels = {
      CONFIRMED: { text: 'Confirmada', cls: 'badge-primary' },
      HOLD_PENDING_PAYMENT: { text: 'Pendiente Anticipo', cls: 'badge-warning' },
      PENDING_TECH_VALIDATION: { text: '⏳ Validar Diseño', cls: 'badge-warning' },
      PENDING_CLIENT_APPROVAL: { text: '🟣 Esperando Clienta', cls: 'badge-warning' },
      CHECKED_IN: { text: 'En Salón', cls: 'badge-success' },
      IN_PROGRESS: { text: 'En Atención', cls: 'badge-success' },
      COMPLETED: { text: 'Completada', cls: 'badge-success' },
      CANCELLED: { text: 'Cancelada', cls: '' },
    };

    list.innerHTML = apts.map(a => {
      const st = statusLabels[a.status] || { text: a.status, cls: '' };
      const brief = a.design_brief || a.look_reference || null;
      const isPendingVal = a.status === 'PENDING_TECH_VALIDATION';
      const isClosed = a.status === 'COMPLETED' || a.status === 'CANCELLED';

      let designCardHtml = '';
      if (brief) {
        const chipsHtml = (brief.chips || []).map(c => `<span class="badge">${c}</span>`).join('');
        const snapThumb = brief.preview_snapshot_data_url
          ? `<img class="design-thumb" src="${brief.preview_snapshot_data_url}" alt="Diseño" onclick="window.__openDesignZoom('${brief.preview_snapshot_data_url}', 'Diseño · ${a.client_name}')">`
          : `<span style="width:36px; height:36px; border-radius:50%; background:${brief.hex || '#8B2635'}; display:inline-block; flex-shrink:0; border:2px solid #fff; box-shadow:0 2px 6px rgba(0,0,0,0.15);"></span>`;
        const inspThumb = brief.inspiration_photo_data_url
          ? `<img class="design-thumb" src="${brief.inspiration_photo_data_url}" alt="Referencia" title="Foto de inspiración" onclick="window.__openDesignZoom('${brief.inspiration_photo_data_url}', 'Referencia · ${a.client_name}')">`
          : '';
        designCardHtml = `
          <div class="design-brief-card">
            ${snapThumb}
            ${inspThumb}
            <div style="flex:1; min-width:0;">
              <strong style="font-size:13px; display:block;">🎨 ${brief.name || 'Look personalizado'}</strong>
              <div class="chips-wrap">${chipsHtml}</div>
            </div>
          </div>`;
      }

      const cleanClientPhone = (a.client_phone || '').replace(/[^\d]/g, '');
      const waHref = cleanClientPhone
        ? `https://wa.me/${cleanClientPhone.startsWith('57') ? cleanClientPhone : '57' + cleanClientPhone}?text=${encodeURIComponent(`Hola ${a.client_name}, revisamos tu cita ${a.code} (${a.date} ${a.start_time}) y el diseño que enviaste.`)}`
        : '';

      const msgsHtml = (a.messages || []).length
        ? `<div style="margin-top:8px; padding:10px; background:var(--surface-muted); border-radius:10px;">
            <strong style="font-size:11px; color:var(--text-muted); display:block; margin-bottom:4px;">💬 Hilo In-App con ${a.client_name}</strong>
            ${(a.messages || []).slice(-3).map(m => `<div style="font-size:12px; margin-bottom:2px;"><strong>${m.sender_role === 'SALON' ? 'Tú' : m.sender_name}:</strong> ${m.body}</div>`).join('')}
            ${!isClosed ? `<div style="display:flex; gap:6px; margin-top:6px;">
              <input type="text" id="adm-msg-${a.id}" placeholder="Responder en la app..." style="flex:1; padding:6px 10px; border:1px solid var(--border); border-radius:8px; font-size:12px;">
              <button class="btn btn-primary btn-sm" style="min-height:32px; padding:4px 12px;" onclick="window.__sendAdminMsg('${a.id}')">Enviar</button>
            </div>` : ''}
          </div>`
        : '';

      return `
        <div class="card" style="padding:18px; display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap; ${isPendingVal ? 'border-color:#F59E0B;' : ''}">
          <div style="flex:1; min-width:260px;">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:4px;">
              <strong>${a.date} · ${a.start_time} - ${a.end_time}</strong>
              <span class="badge ${st.cls}">${st.text}</span>
              <span class="badge">${a.code}</span>
            </div>
            <div style="font-size:16px; font-weight:700;">${a.client_name} <span style="font-size:13px; font-weight:400; color:var(--text-muted);">(${a.client_phone})</span></div>
            <div style="font-size:13px; color:var(--text-muted);">${a.service_names.join(', ')} · Con ${a.professional_name} · <strong>${formatCOP(a.total_cop)}</strong></div>
            ${designCardHtml}
            ${a.notes ? `<div style="font-size:12px; color:var(--text-muted); margin-top:6px;">📝 Nota: ${a.notes}</div>` : ''}
            ${msgsHtml}
          </div>

          <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
            ${isPendingVal ? `<button class="btn btn-primary btn-sm" onclick="window.__aptAction('${a.id}', 'approve_tech')">✅ Aprobar Diseño</button>` : ''}
            ${isPendingVal ? `<button class="btn btn-secondary btn-sm" onclick="window.__aptAction('${a.id}', 'approve_and_extend_15m')">⏱ +15m y Aprobar</button>` : ''}
            ${isPendingVal ? `<button class="btn btn-soft btn-sm" onclick="window.__proposeAdj('${a.id}')">⚡ Proponer Ajuste</button>` : ''}
            ${!isClosed && !isPendingVal ? `<button class="btn btn-secondary btn-sm" onclick="window.__aptAction('${a.id}', 'check_in')">👋 Llegó</button>` : ''}
            ${!isClosed && !isPendingVal ? `<button class="btn btn-soft btn-sm" onclick="window.__aptAction('${a.id}', 'extend_15m')">⏱ +15 min</button>` : ''}
            ${!isClosed && !isPendingVal ? `<button class="btn btn-primary btn-sm" onclick="window.__aptAction('${a.id}', 'complete')">✅ Completar</button>` : ''}
            ${!isClosed ? `<button class="btn btn-secondary btn-sm" onclick="window.__aptAction('${a.id}', 'cancel')">Cancelar</button>` : ''}
          </div>
        </div>
      `;
    }).join('');
  }

  window.__proposeAdj = async function (aptId) {
    const mins = Number(prompt('¿Cuántos minutos extra requiere este diseño?', '15') || 15);
    const price = Number(prompt('¿Valor adicional en COP? (0 si no aplica)', '15000') || 0);
    const note = prompt('Mensaje para la clienta en su app:', 'Este diseño requiere nivelado y detalle extra.') || '';
    const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/appointments/${encodeURIComponent(aptId)}/action`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'propose_adjustment', extra_minutes: mins, extra_price_cop: price, tech_note: note }),
    });
    if (res.ok) {
      showToast('Propuesta enviada directo a la app de la clienta.');
      await loadDashboard();
    } else {
      const err = await res.json();
      showToast(err.detail || 'No se pudo enviar la propuesta.');
    }
  };

  window.__sendAdminMsg = async function (aptId) {
    const input = document.getElementById(`adm-msg-${aptId}`);
    if (!input || !input.value.trim()) return;
    const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/appointments/${encodeURIComponent(aptId)}/messages`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ body: input.value.trim() }),
    });
    if (res.ok) {
      showToast('Mensaje enviado a la app de la clienta.');
      await loadDashboard();
    } else {
      const err = await res.json();
      showToast(err.detail || 'No se pudo enviar el mensaje.');
    }
  };

  window.__aptAction = async function (aptId, action) {
    const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/appointments/${encodeURIComponent(aptId)}/action`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action }),
    });
    if (!res.ok) {
      const err = await res.json();
      showToast(err.detail || 'No se pudo actualizar la cita.');
      return;
    }
    showToast('Agenda actualizada.');
    await loadDashboard();
  };

  function renderCatalogAndTeam(data) {
    const sList = $('catalog-services-list');
    sList.innerHTML = (data.services || []).map(s => `
      <div class="card" style="padding:16px; display:flex; flex-direction:column; justify-content:space-between; gap:10px;">
        <div>
          <span class="badge">${s.vertical_code}</span>
          <h3 style="font-size:15px; margin:6px 0 4px;">${s.name}</h3>
          <p style="font-size:12px; color:var(--text-muted);">${s.description || ''}</p>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; border-top:1px solid var(--border); padding-top:8px;">
          <div>
            <strong style="color:var(--brand-primary);">${formatCOP(s.price_cop)}</strong>
            <div style="font-size:11px; color:var(--text-muted);">${s.work_duration_min} min + ${s.cleanup_buffer_min}m limpieza</div>
          </div>
          <button class="btn btn-soft btn-sm" onclick="window.__delSrv('${s.id}')">Eliminar</button>
        </div>
      </div>
    `).join('');

    const pList = $('pros-list');
    pList.innerHTML = (data.professionals || []).map(p => `
      <div class="card" style="padding:16px; display:flex; align-items:center; gap:12px;">
        <div class="brand-logo-box" style="width:44px; height:44px; font-size:16px;">${p.avatar_initials}</div>
        <div>
          <strong style="display:block;">${p.display_name}</strong>
          <span style="font-size:12px; color:var(--text-muted);">${p.role} · ${p.shift_start} - ${p.shift_end}</span>
        </div>
      </div>
    `).join('');
  }

  window.__delSrv = async function (serviceId) {
    const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/services/${encodeURIComponent(serviceId)}`, {
      method: 'DELETE',
    });
    if (res.ok) {
      showToast('Servicio eliminado.');
      await loadDashboard();
    }
  };

  async function addNewService() {
    const errEl = $('nsrv-error');
    errEl.classList.add('hidden');

    const payload = {
      vertical_code: $('nsrv-vertical').value,
      name: $('nsrv-name').value.trim(),
      description: $('nsrv-desc').value.trim(),
      price_cop: Number($('nsrv-price').value),
      work_duration_min: Number($('nsrv-dur').value),
      cleanup_buffer_min: Number($('nsrv-buf').value),
    };
    if (!payload.name) {
      errEl.textContent = 'Escribe el nombre del servicio.';
      errEl.classList.remove('hidden');
      return;
    }

    const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/services`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      errEl.textContent = data.detail || 'Error al validar reglas del servicio.';
      errEl.classList.remove('hidden');
      return;
    }
    $('nsrv-name').value = '';
    $('nsrv-desc').value = '';
    showToast('Servicio agregado a tu catálogo.');
    await loadDashboard();
  }

  async function addNewProfessional() {
    const display_name = $('npro-name').value.trim();
    const role = $('npro-role').value.trim() || 'Especialista';
    if (!display_name) {
      showToast('Escribe el nombre de la especialista.');
      return;
    }
    const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/professionals`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ display_name, role }),
    });
    if (res.ok) {
      $('npro-name').value = '';
      $('npro-role').value = '';
      showToast('Especialista agregada al equipo.');
      await loadDashboard();
    }
  }

  async function createNewTenant() {
    const brand_name = $('nt-name').value.trim();
    const owner_name = $('nt-owner').value.trim() || brand_name;
    const municipality = $('nt-city').value.trim() || 'Colombia';
    const whatsapp_e164 = $('nt-wa').value.trim();
    const slogan = $('nt-slogan').value.trim();
    if (!brand_name) {
      showToast('Escribe el nombre del nuevo salón.');
      return;
    }
    const res = await fetch('/api/v1/tenants', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ brand_name, owner_name, municipality, whatsapp_e164, slogan }),
    });
    const data = await res.json();
    if (!res.ok) {
      showToast(data.detail || 'No se pudo crear el salón.');
      return;
    }
    showToast('¡Nuevo salón creado! Abriendo su panel...');
    window.location.href = `/s/${encodeURIComponent(data.slug)}/admin`;
  }

  function renderFinance(data) {
    const m = data.metrics || {};
    $('kpi-today').textContent = String(m.today_count || 0);
    $('kpi-accrual').textContent = formatCOP(m.accrual_revenue_cop || 0);
    $('kpi-cash').textContent = formatCOP(m.cash_collected_cop || 0);
    $('kpi-iva').textContent = formatCOP(m.iva_19_cop || 0);

    const tbody = $('finance-table-body');
    const apts = data.appointments || [];
    if (!apts.length) {
      tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; color:var(--text-muted);">Sin movimientos registrados aún.</td></tr>';
      return;
    }
    tbody.innerHTML = apts.map(a => `
      <tr>
        <td><strong>${a.code}</strong></td>
        <td>${a.date} ${a.start_time}</td>
        <td>${a.client_name}</td>
        <td>${a.service_names.join(', ')}</td>
        <td>${formatCOP(a.total_cop)}</td>
        <td style="color:var(--success); font-weight:600;">${formatCOP(a.paid_cop || 0)}</td>
        <td>${a.status}</td>
      </tr>
    `).join('');
  }

  function exportReceiptsCsv() {
    const apts = (state.dashboard && state.dashboard.appointments) || [];
    const header = 'Codigo,Fecha,Hora,Clienta,Servicios,Total_COP,Cobrado_COP,Estado';
    const rows = apts.map(a =>
      `"${a.code}","${a.date}","${a.start_time}","${a.client_name}","${a.service_names.join(' + ')}",${a.total_cop},${a.paid_cop || 0},"${a.status}"`
    );
    const blob = new Blob([[header, ...rows].join('\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `comprobantes_${state.slug}.csv`;
    a.click();
  }

  function renderCompliance(data) {
    const arcoList = $('arco-list');
    const reqs = data.arco_requests || [];
    arcoList.innerHTML = reqs.length
      ? reqs.map(r => `<div style="padding:6px 0; border-bottom:1px solid var(--border);"><strong>${r.client_name}</strong> · ${r.request_type} · Vence: ${r.due_date} (${r.status})</div>`).join('')
      : '<p style="color:var(--text-muted);">Sin solicitudes ARCO pendientes.</p>';

    const worm = data.worm_audit || {};
    $('worm-status-badge').textContent = worm.chain_valid ? `✓ SHA-256 Íntegro (${worm.total_blocks} bloques)` : '⚠ Error integridad';
    $('worm-entries').innerHTML = (worm.entries || []).map(e =>
      `<div style="margin-bottom:4px;"><strong>#${e.seq}</strong> [${e.action}] ${e.resource} · <code>${e.hash_short}</code></div>`
    ).join('') || 'Sin eventos aún.';
  }

  async function fileArcoRequest() {
    const client_name = $('arco-name').value.trim();
    const request_type = $('arco-type').value;
    if (!client_name) {
      showToast('Escribe el nombre del titular.');
      return;
    }
    const res = await fetch(`/api/v1/admin/tenants/${encodeURIComponent(state.slug)}/arco`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ client_name, request_type }),
    });
    if (res.ok) {
      $('arco-name').value = '';
      showToast('Solicitud ARCO radicada con fecha límite legal en días hábiles.');
      await loadDashboard();
    }
  }

  document.addEventListener('DOMContentLoaded', init);
})();
