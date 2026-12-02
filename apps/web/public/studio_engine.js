/**
 * BEAUTY INTELLIGENCE — Motor Visual Paramétrico Localizado por Vertical (Canvas 2D + SVG)
 * Cero filtros planos sobre toda la foto. Renderiza:
 * - NAIL_STUDIO: 5 uñas esculpidas (Almendra, Cuadrada, Coffin, Stiletto, Natural) + 10 artes + acabados 3D.
 * - BROW_STUDIO: Cejas localizadas + líneas de Visagismo Áureo + laminado pelo a pelo / henna ombré.
 * - LASH_STUDIO: Curvas de pestañas ancladas al párpado superior (0 px sobre iris) + diagramas de curvatura.
 * - HAIR_STUDIO: Coloración localizada en máscara capilar (Global, Balayage, Babylights) conservando textura.
 * - BARBER_STUDIO: Siluetas SVG de corte/fade.
 */
(function (global) {
  'use strict';

  function hexToRgba(hex, alpha) {
    const clean = (hex || '#8B2635').replace('#', '');
    if (clean.length !== 6) return `rgba(139, 38, 53, ${alpha})`;
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  function shadeHex(hex, percent) {
    const clean = (hex || '#8B2635').replace('#', '');
    if (clean.length !== 6) return hex;
    let r = parseInt(clean.slice(0, 2), 16);
    let g = parseInt(clean.slice(2, 4), 16);
    let b = parseInt(clean.slice(4, 6), 16);
    const factor = (100 + percent) / 100;
    r = Math.max(0, Math.min(255, Math.round(r * factor)));
    g = Math.max(0, Math.min(255, Math.round(g * factor)));
    b = Math.max(0, Math.min(255, Math.round(b * factor)));
    return '#' + [r, g, b].map(v => v.toString(16).padStart(2, '0')).join('');
  }

  /* =========================================================================
     1. GENERADORES SVG PARAMÉTRICOS PARA BOTONES E ILUSTRACIONES DE CATÁLOGO
     ========================================================================= */
  function getNailSvgPath(shape) {
    switch (shape) {
      case 'CUADRADA':
        return 'M14,68 L14,16 Q14,10 20,10 L44,10 Q50,10 50,16 L50,68 Q50,82 32,82 Q14,82 14,68 Z';
      case 'COFFIN':
        return 'M13,68 L19,12 Q20,9 24,9 L40,9 Q44,9 45,12 L51,68 Q51,82 32,82 Q13,82 13,68 Z';
      case 'STILETTO':
        return 'M13,68 Q15,32 32,6 Q49,32 51,68 Q51,82 32,82 Q13,82 13,68 Z';
      case 'NATURAL':
        return 'M15,68 L15,34 Q15,18 32,18 Q49,18 49,34 L49,68 Q49,82 32,82 Q15,82 15,68 Z';
      case 'ALMENDRA':
      default:
        return 'M14,68 Q14,24 32,9 Q50,24 50,68 Q50,82 32,82 Q14,82 14,68 Z';
    }
  }

  function svgNailPreview(shape, colorHex, accentHex, designCode) {
    const uid = 'n' + Math.random().toString(36).slice(2, 8);
    const path = getNailSvgPath(shape);
    const c = colorHex || '#9E1B32';
    const a = accentHex || '#FFFFFF';
    const dark = shadeHex(c, -22);
    const light = shadeHex(c, 22);

    let artLayer = '';
    if (designCode === 'MICRO_FRANCES') {
      artLayer = `<path d="M12,18 Q32,26 52,18 L52,4 L12,4 Z" fill="${a}" opacity="0.95"/>`;
    } else if (designCode === 'FRANCES_CLASICO') {
      artLayer = `<path d="M10,27 Q32,40 54,27 L54,4 L10,4 Z" fill="${a}" opacity="0.96"/>`;
    } else if (designCode === 'BABY_BOOMER') {
      artLayer = `
        <linearGradient id="${uid}-bb" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="${a}" stop-opacity="0.96"/>
          <stop offset="55%" stop-color="${c}" stop-opacity="0.1"/>
          <stop offset="100%" stop-color="${c}" stop-opacity="0"/>
        </linearGradient>
        <rect x="0" y="0" width="64" height="90" fill="url(#${uid}-bb)"/>`;
    } else if (designCode === 'AURA_OMBRE') {
      artLayer = `
        <radialGradient id="${uid}-au" cx="50%" cy="46%" r="38%">
          <stop offset="0%" stop-color="${a}" stop-opacity="0.92"/>
          <stop offset="100%" stop-color="${c}" stop-opacity="0"/>
        </radialGradient>
        <rect x="0" y="0" width="64" height="90" fill="url(#${uid}-au)"/>`;
    } else if (designCode === 'CAT_EYE') {
      artLayer = `
        <linearGradient id="${uid}-ce" x1="0" y1="0" x2="1" y2="1">
          <stop offset="28%" stop-color="#fff" stop-opacity="0"/>
          <stop offset="50%" stop-color="#fff" stop-opacity="0.65"/>
          <stop offset="72%" stop-color="#fff" stop-opacity="0"/>
        </linearGradient>
        <rect x="0" y="0" width="64" height="90" fill="url(#${uid}-ce)"/>`;
    } else if (designCode === 'GLAZED_PERLA') {
      artLayer = `
        <radialGradient id="${uid}-gl" cx="35%" cy="28%" r="60%">
          <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.72"/>
          <stop offset="65%" stop-color="#FFF5F0" stop-opacity="0.18"/>
          <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
        </radialGradient>
        <rect x="0" y="0" width="64" height="90" fill="url(#${uid}-gl)"/>`;
    } else if (designCode === 'DETALLE_ORO') {
      artLayer = `
        <path d="M22,26 L28,22 L31,30 L24,33 Z" fill="#E6C27A" opacity="0.92"/>
        <path d="M35,44 L43,40 L41,49 L34,47 Z" fill="#D4A352" opacity="0.88"/>
        <circle cx="30" cy="56" r="2.2" fill="#F2D794"/>`;
    } else if (designCode === 'MINIMAL_ART') {
      artLayer = `
        <path d="M16,46 Q32,36 48,50" fill="none" stroke="${a}" stroke-width="2" stroke-linecap="round"/>
        <circle cx="32" cy="31" r="2.4" fill="${a}"/>`;
    }

    const glossLayer = designCode === 'LISO_MATE'
      ? ''
      : `<path d="M21,22 Q24,42 22,64" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" opacity="0.45"/>`;

    return `
      <svg viewBox="0 0 64 90" width="44" height="62" aria-hidden="true">
        <defs>
          <clipPath id="${uid}-clip"><path d="${path}"/></clipPath>
          <linearGradient id="${uid}-base" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stop-color="${dark}"/>
            <stop offset="35%" stop-color="${light}"/>
            <stop offset="70%" stop-color="${c}"/>
            <stop offset="100%" stop-color="${dark}"/>
          </linearGradient>
        </defs>
        <path d="M16,66 L16,88 L48,88 L48,66 Z" fill="#E8C6B0" opacity="0.55"/>
        <g clip-path="url(#${uid}-clip)">
          <rect x="0" y="0" width="64" height="90" fill="url(#${uid}-base)"/>
          ${artLayer}
          ${glossLayer}
        </g>
        <path d="${path}" fill="none" stroke="rgba(35,31,29,0.16)" stroke-width="1.2"/>
      </svg>`;
  }

  function svgBrowPreview(archCode, pigmentHex) {
    const color = pigmentHex || '#4D3326';
    let path = 'M10,32 Q34,14 60,20 Q76,24 88,30 Q72,28 58,25 Q35,21 10,32 Z';
    if (archCode === 'SUAVE') {
      path = 'M10,31 Q36,16 62,19 Q78,22 88,28 Q74,26 58,24 Q36,22 10,31 Z';
    } else if (archCode === 'ARQUEADA') {
      path = 'M10,33 Q38,10 62,13 Q78,20 88,31 Q73,25 58,19 Q36,18 10,33 Z';
    } else if (archCode === 'RECTA') {
      path = 'M10,27 Q42,21 72,22 Q82,23 88,26 Q76,27 56,27 Q32,27 10,27 Z';
    }
    return `
      <svg viewBox="0 0 98 44" width="74" height="34" aria-hidden="true">
        <path d="${path}" fill="${color}"/>
        <path d="M18,38 Q48,32 78,38" fill="none" stroke="#C8B6A6" stroke-width="1.5" stroke-dasharray="3 3"/>
      </svg>`;
  }

  function svgLashCurlPreview(curlCode) {
    const curves = {
      J: 'M14,38 Q34,36 52,26',
      B: 'M14,38 Q36,34 50,20',
      C: 'M14,38 Q40,32 48,14',
      CC: 'M14,38 Q42,28 45,10',
      D: 'M14,38 Q44,24 40,8',
      L: 'M14,38 L34,34 L48,10',
    };
    const d = curves[curlCode] || curves.C;
    return `
      <svg viewBox="0 0 64 46" width="52" height="38" aria-hidden="true">
        <path d="M8,38 Q22,38 30,42" fill="none" stroke="#C8A27A" stroke-width="2.5" stroke-linecap="round"/>
        <path d="${d}" fill="none" stroke="#231F1D" stroke-width="2.8" stroke-linecap="round"/>
      </svg>`;
  }

  function svgBarberCutPreview(cutCode) {
    const fadeHeights = {
      FADE_ALTO: 18,
      FADE_MEDIO: 28,
      FADE_BAJO: 37,
      CLASICO: 42,
      TIJERA: 46,
    };
    const fh = fadeHeights[cutCode] || 28;
    return `
      <svg viewBox="0 0 64 64" width="48" height="48" aria-hidden="true">
        <defs>
          <linearGradient id="f-${cutCode}" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#231F1D"/>
            <stop offset="${Math.round((fh / 64) * 100)}%" stop-color="#3E3834"/>
            <stop offset="100%" stop-color="#D6C7B8"/>
          </linearGradient>
        </defs>
        <path d="M18,54 L18,28 Q18,10 34,10 Q50,10 50,26 L50,42 Q50,54 36,56 L18,54 Z" fill="#E5C8B0"/>
        <path d="M16,32 Q16,8 34,8 Q51,8 51,24 L51,32 Q42,26 32,28 L24,42 L16,38 Z" fill="url(#f-${cutCode})"/>
      </svg>`;
  }

  /* =========================================================================
     2. MODELOS DE ESTUDIO REALISTAS ESPECÍFICOS POR VERTICAL (SIN MANO PARA TODO)
     ========================================================================= */
  function defaultAnchorsForVertical(verticalCode) {
    if (verticalCode === 'NAIL_STUDIO') {
      return {
        nails: [
          { x: 182, y: 318, angle: -0.44, scale: 0.92, label: 'Pulgar' },
          { x: 266, y: 158, angle: -0.14, scale: 0.96, label: 'Índice' },
          { x: 356, y: 112, angle: 0.0, scale: 1.04, label: 'Medio' },
          { x: 444, y: 138, angle: 0.12, scale: 0.96, label: 'Anular' },
          { x: 520, y: 206, angle: 0.24, scale: 0.84, label: 'Meñique' },
        ],
        globalScale: 1.0,
      };
    }
    if (verticalCode === 'BROW_STUDIO') {
      return {
        leftBrow: { x: 274, y: 214, scale: 1.0 },
        rightBrow: { x: 446, y: 214, scale: 1.0 },
        noseX: 360,
        noseY: 318,
      };
    }
    if (verticalCode === 'LASH_STUDIO') {
      return {
        eyeCenter: { x: 360, y: 280, scale: 1.0 },
      };
    }
    return {
      hairCenter: { x: 360, y: 260, scale: 1.0 },
    };
  }

  function drawNailStudioModel(ctx, w, h) {
    // Fondo estudio editorial cálido
    const bg = ctx.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, '#F7EFE8');
    bg.addColorStop(0.55, '#EFE2D6');
    bg.addColorStop(1, '#E3D0C0');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Suave halo de luz
    const halo = ctx.createRadialGradient(360, 220, 40, 360, 240, 320);
    halo.addColorStop(0, 'rgba(255,255,255,0.55)');
    halo.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, w, h);

    const drawSkinGrad = (x0, y0, x1, y1) => {
      const g = ctx.createLinearGradient(x0, y0, x1, y1);
      g.addColorStop(0, '#C79373');
      g.addColorStop(0.35, '#E3B496');
      g.addColorStop(0.7, '#D8A384');
      g.addColorStop(1, '#B88263');
      return g;
    };

    // Muñeca y palma esculpida
    ctx.save();
    ctx.shadowColor = 'rgba(72, 42, 26, 0.18)';
    ctx.shadowBlur = 24;
    ctx.shadowOffsetY = 12;
    ctx.fillStyle = drawSkinGrad(230, 320, 500, 540);
    ctx.beginPath();
    ctx.moveTo(255, 540);
    ctx.quadraticCurveTo(232, 415, 246, 330);
    ctx.quadraticCurveTo(360, 295, 492, 340);
    ctx.quadraticCurveTo(510, 425, 476, 540);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    // 5 dedos anatómicos (Pulgar, Índice, Medio, Anular, Meñique)
    const fingerSpecs = [
      { x: 182, y: 318, angle: -0.44, fw: 50, fh: 160 },
      { x: 266, y: 158, angle: -0.14, fw: 52, fh: 210 },
      { x: 356, y: 112, angle: 0.0, fw: 54, fh: 235 },
      { x: 444, y: 138, angle: 0.12, fw: 52, fh: 215 },
      { x: 520, y: 206, angle: 0.24, fw: 44, fh: 178 },
    ];

    fingerSpecs.forEach(f => {
      ctx.save();
      ctx.translate(f.x, f.y);
      ctx.rotate(f.angle);

      // Sombra lateral del dedo
      ctx.shadowColor = 'rgba(72, 42, 26, 0.14)';
      ctx.shadowBlur = 10;
      ctx.shadowOffsetX = 4;

      ctx.fillStyle = drawSkinGrad(-f.fw / 2, 0, f.fw / 2, 0);
      ctx.beginPath();
      ctx.roundRect(-f.fw / 2, -10, f.fw, f.fh, f.fw / 2);
      ctx.fill();

      // Líneas suaves de nudillo
      ctx.shadowColor = 'transparent';
      ctx.strokeStyle = 'rgba(145, 92, 64, 0.25)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(-f.fw * 0.28, f.fh * 0.42);
      ctx.quadraticCurveTo(0, f.fh * 0.45, f.fw * 0.28, f.fh * 0.42);
      ctx.stroke();

      // Lecho ungueal natural base (para el lado "Antes")
      ctx.fillStyle = '#F2D6CE';
      ctx.beginPath();
      ctx.roundRect(-f.fw * 0.34, -4, f.fw * 0.68, 42, 14);
      ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.45)';
      ctx.beginPath();
      ctx.ellipse(0, 32, f.fw * 0.22, 6, 0, Math.PI, 0);
      ctx.fill();

      ctx.restore();
    });
  }

  function drawBrowStudioModel(ctx, w, h) {
    const bg = ctx.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, '#F8F2EC');
    bg.addColorStop(1, '#EADDD2');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Cuello y óvalo facial editorial
    const skin = ctx.createRadialGradient(360, 260, 30, 360, 270, 220);
    skin.addColorStop(0, '#F0CBB1');
    skin.addColorStop(0.75, '#DDA888');
    skin.addColorStop(1, '#C68F6F');

    ctx.fillStyle = '#CFA082';
    ctx.beginPath();
    ctx.roundRect(298, 410, 124, 140, 28);
    ctx.fill();

    // Cabello enmarcando el rostro
    ctx.fillStyle = '#3B2820';
    ctx.beginPath();
    ctx.ellipse(360, 240, 205, 225, 0, 0, Math.PI * 2);
    ctx.fill();

    // Rostro
    ctx.fillStyle = skin;
    ctx.beginPath();
    ctx.ellipse(360, 265, 152, 195, 0, 0, Math.PI * 2);
    ctx.fill();

    // Ojos realistas
    [276, 444].forEach(ex => {
      // Sombra párpado
      ctx.fillStyle = 'rgba(155, 102, 76, 0.22)';
      ctx.beginPath();
      ctx.ellipse(ex, 248, 36, 18, 0, Math.PI, 0);
      ctx.fill();

      // Esclerótica
      ctx.fillStyle = '#FFFDFC';
      ctx.beginPath();
      ctx.moveTo(ex - 32, 256);
      ctx.quadraticCurveTo(ex, 236, ex + 32, 256);
      ctx.quadraticCurveTo(ex, 270, ex - 32, 256);
      ctx.fill();

      // Iris y pupila
      ctx.fillStyle = '#5A3B28';
      ctx.beginPath();
      ctx.arc(ex, 255, 12, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#1C1614';
      ctx.beginPath();
      ctx.arc(ex, 255, 5.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(ex - 4, 251, 2.5, 0, Math.PI * 2);
      ctx.fill();

      // Delineado superior suave
      ctx.strokeStyle = '#2B211E';
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(ex - 33, 256);
      ctx.quadraticCurveTo(ex, 236, ex + 33, 256);
      ctx.stroke();
    });

    // Ceja base suave natural (Antes)
    ctx.strokeStyle = 'rgba(92, 66, 52, 0.32)';
    ctx.lineWidth = 9;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(234, 222);
    ctx.quadraticCurveTo(276, 206, 318, 218);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(402, 218);
    ctx.quadraticCurveTo(444, 206, 486, 222);
    ctx.stroke();

    // Nariz y labios suaves
    ctx.strokeStyle = 'rgba(155, 102, 76, 0.35)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(352, 275);
    ctx.quadraticCurveTo(348, 316, 360, 322);
    ctx.quadraticCurveTo(372, 316, 368, 275);
    ctx.stroke();

    ctx.fillStyle = '#C97B78';
    ctx.beginPath();
    ctx.moveTo(318, 376);
    ctx.quadraticCurveTo(340, 365, 360, 372);
    ctx.quadraticCurveTo(380, 365, 402, 376);
    ctx.quadraticCurveTo(360, 398, 318, 376);
    ctx.fill();
  }

  function drawLashStudioModel(ctx, w, h) {
    const bg = ctx.createRadialGradient(360, 270, 40, 360, 270, 420);
    bg.addColorStop(0, '#F2CEB6');
    bg.addColorStop(0.7, '#E0AF92');
    bg.addColorStop(1, '#CC9879');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Ceja superior en primer plano
    ctx.strokeStyle = 'rgba(72, 48, 36, 0.55)';
    ctx.lineWidth = 18;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(150, 155);
    ctx.quadraticCurveTo(375, 95, 575, 160);
    ctx.stroke();

    // Pliegue del párpado
    ctx.strokeStyle = 'rgba(148, 96, 70, 0.35)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(165, 250);
    ctx.quadraticCurveTo(360, 170, 555, 258);
    ctx.stroke();

    // Ojo en primer plano
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(175, 292);
    ctx.quadraticCurveTo(360, 198, 545, 290);
    ctx.quadraticCurveTo(360, 365, 175, 292);
    ctx.closePath();
    ctx.fillStyle = '#FFFDFB';
    ctx.fill();
    ctx.clip();

    // Iris detallado
    const irisGrad = ctx.createRadialGradient(360, 286, 12, 360, 286, 62);
    irisGrad.addColorStop(0, '#3D2719');
    irisGrad.addColorStop(0.55, '#6F4A31');
    irisGrad.addColorStop(1, '#2D1B10');
    ctx.fillStyle = irisGrad;
    ctx.beginPath();
    ctx.arc(360, 286, 58, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#120E0C';
    ctx.beginPath();
    ctx.arc(360, 286, 25, 0, Math.PI * 2);
    ctx.fill();

    // Catchlight realista
    ctx.fillStyle = 'rgba(255,255,255,0.85)';
    ctx.beginPath();
    ctx.ellipse(338, 266, 11, 8, -0.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Línea base de pestañas naturales
    ctx.strokeStyle = '#2B2220';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(175, 292);
    ctx.quadraticCurveTo(360, 198, 545, 290);
    ctx.stroke();
  }

  function drawHairStudioModel(ctx, w, h) {
    const bg = ctx.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, '#F7F1EB');
    bg.addColorStop(1, '#E7DBCF');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, w, h);

    // Hombros estilizados
    ctx.fillStyle = '#DFB195';
    ctx.beginPath();
    ctx.moveTo(170, 540);
    ctx.quadraticCurveTo(210, 445, 360, 445);
    ctx.quadraticCurveTo(510, 445, 550, 540);
    ctx.closePath();
    ctx.fill();

    // Silueta de melena base castaña natural (vista editorial espalda/ondas)
    ctx.save();
    traceHairSilhouette(ctx);
    const hairBase = ctx.createLinearGradient(0, 60, 0, 510);
    hairBase.addColorStop(0, '#2E2019');
    hairBase.addColorStop(0.5, '#473226');
    hairBase.addColorStop(1, '#3B281E');
    ctx.fillStyle = hairBase;
    ctx.fill();

    // Textura de ondas y hebras naturales
    ctx.clip();
    for (let x = 180; x <= 540; x += 14) {
      ctx.strokeStyle = x % 28 === 0 ? 'rgba(255,245,235,0.12)' : 'rgba(20,12,8,0.18)';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(x, 60);
      ctx.bezierCurveTo(x - 18, 210, x + 22, 340, x - 8, 520);
      ctx.stroke();
    }
    ctx.restore();
  }

  function traceHairSilhouette(ctx) {
    ctx.beginPath();
    ctx.moveTo(220, 150);
    ctx.quadraticCurveTo(235, 58, 360, 58);
    ctx.quadraticCurveTo(485, 58, 500, 150);
    ctx.bezierCurveTo(540, 270, 545, 395, 508, 505);
    ctx.quadraticCurveTo(440, 525, 360, 512);
    ctx.quadraticCurveTo(280, 525, 212, 505);
    ctx.bezierCurveTo(175, 395, 180, 270, 220, 150);
    ctx.closePath();
  }

  /* =========================================================================
     3. RENDERIZADO LOCALIZADO DE DISEÑOS SOBRE MODELO O FOTO REAL DE CLIENTA
     ========================================================================= */
  function traceSculptedNailPath(ctx, shape, nw, nh) {
    const hw = nw / 2;
    ctx.beginPath();
    if (shape === 'CUADRADA') {
      ctx.moveTo(-hw, nh * 0.45);
      ctx.lineTo(-hw, -nh * 0.55);
      ctx.quadraticCurveTo(-hw, -nh * 0.65, -hw * 0.72, -nh * 0.65);
      ctx.lineTo(hw * 0.72, -nh * 0.65);
      ctx.quadraticCurveTo(hw, -nh * 0.65, hw, -nh * 0.55);
      ctx.lineTo(hw, nh * 0.45);
      ctx.quadraticCurveTo(0, nh * 0.72, -hw, nh * 0.45);
    } else if (shape === 'COFFIN') {
      ctx.moveTo(-hw, nh * 0.45);
      ctx.lineTo(-hw * 0.62, -nh * 0.65);
      ctx.lineTo(hw * 0.62, -nh * 0.65);
      ctx.lineTo(hw, nh * 0.45);
      ctx.quadraticCurveTo(0, nh * 0.72, -hw, nh * 0.45);
    } else if (shape === 'STILETTO') {
      ctx.moveTo(-hw, nh * 0.45);
      ctx.quadraticCurveTo(-hw * 0.9, -nh * 0.2, 0, -nh * 0.78);
      ctx.quadraticCurveTo(hw * 0.9, -nh * 0.2, hw, nh * 0.45);
      ctx.quadraticCurveTo(0, nh * 0.72, -hw, nh * 0.45);
    } else if (shape === 'NATURAL') {
      ctx.moveTo(-hw, nh * 0.42);
      ctx.lineTo(-hw, -nh * 0.25);
      ctx.quadraticCurveTo(0, -nh * 0.55, hw, -nh * 0.25);
      ctx.lineTo(hw, nh * 0.42);
      ctx.quadraticCurveTo(0, nh * 0.68, -hw, nh * 0.42);
    } else {
      // ALMENDRA
      ctx.moveTo(-hw, nh * 0.45);
      ctx.quadraticCurveTo(-hw, -nh * 0.35, 0, -nh * 0.7);
      ctx.quadraticCurveTo(hw, -nh * 0.35, hw, nh * 0.45);
      ctx.quadraticCurveTo(0, nh * 0.72, -hw, nh * 0.45);
    }
    ctx.closePath();
  }

  function drawSingleSculptedNail(ctx, anchor, opts, showHandles) {
    const lengthScale = opts.lengthScale || 1.0;
    const gScale = opts.globalScale || 1.0;
    const nw = 34 * anchor.scale * gScale;
    const nh = 46 * anchor.scale * lengthScale * gScale;
    const c = opts.colorHex || '#9E1B32';
    const a = opts.accentHex || '#FFFFFF';
    const design = opts.designCode || 'LISO_GLOSS';

    ctx.save();
    ctx.translate(anchor.x, anchor.y + 10);
    ctx.rotate(anchor.angle || 0);

    // Sombra sutil debajo del borde libre de la uña
    ctx.shadowColor = 'rgba(35, 20, 15, 0.22)';
    ctx.shadowBlur = 7;
    ctx.shadowOffsetY = 3;

    traceSculptedNailPath(ctx, opts.shape || 'ALMENDRA', nw, nh);
    const cylGrad = ctx.createLinearGradient(-nw / 2, 0, nw / 2, 0);
    cylGrad.addColorStop(0, shadeHex(c, -24));
    cylGrad.addColorStop(0.32, shadeHex(c, 16));
    cylGrad.addColorStop(0.68, c);
    cylGrad.addColorStop(1, shadeHex(c, -26));
    ctx.fillStyle = cylGrad;
    ctx.fill();

    // Recortar diseño y brillos estrictamente dentro de la placa de la uña
    ctx.shadowColor = 'transparent';
    ctx.save();
    traceSculptedNailPath(ctx, opts.shape || 'ALMENDRA', nw, nh);
    ctx.clip();

    if (design === 'MICRO_FRANCES') {
      ctx.fillStyle = a;
      ctx.beginPath();
      ctx.ellipse(0, -nh * 0.56, nw * 0.65, nh * 0.16, 0, 0, Math.PI * 2);
      ctx.fill();
    } else if (design === 'FRANCES_CLASICO') {
      ctx.fillStyle = a;
      ctx.beginPath();
      ctx.ellipse(0, -nh * 0.46, nw * 0.72, nh * 0.28, 0, 0, Math.PI * 2);
      ctx.fill();
    } else if (design === 'BABY_BOOMER') {
      const bb = ctx.createLinearGradient(0, -nh * 0.7, 0, nh * 0.45);
      bb.addColorStop(0, a);
      bb.addColorStop(0.55, hexToRgba(a, 0.15));
      bb.addColorStop(1, hexToRgba(c, 0));
      ctx.fillStyle = bb;
      ctx.fillRect(-nw, -nh, nw * 2, nh * 2);
    } else if (design === 'AURA_OMBRE') {
      const au = ctx.createRadialGradient(0, -nh * 0.08, 2, 0, -nh * 0.08, nw * 0.55);
      au.addColorStop(0, hexToRgba(a, 0.92));
      au.addColorStop(1, hexToRgba(c, 0));
      ctx.fillStyle = au;
      ctx.fillRect(-nw, -nh, nw * 2, nh * 2);
    } else if (design === 'CAT_EYE') {
      const ce = ctx.createLinearGradient(-nw / 2, -nh / 2, nw / 2, nh / 2);
      ce.addColorStop(0.25, 'rgba(255,255,255,0)');
      ce.addColorStop(0.5, 'rgba(255,255,255,0.62)');
      ce.addColorStop(0.75, 'rgba(255,255,255,0)');
      ctx.fillStyle = ce;
      ctx.fillRect(-nw, -nh, nw * 2, nh * 2);
    } else if (design === 'GLAZED_PERLA') {
      const gl = ctx.createRadialGradient(-nw * 0.12, -nh * 0.2, 2, 0, 0, nw * 0.8);
      gl.addColorStop(0, 'rgba(255,255,255,0.72)');
      gl.addColorStop(0.6, 'rgba(255,244,238,0.18)');
      gl.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = gl;
      ctx.fillRect(-nw, -nh, nw * 2, nh * 2);
    } else if (design === 'DETALLE_ORO') {
      ctx.fillStyle = '#E6C27A';
      ctx.beginPath();
      ctx.moveTo(-nw * 0.18, -nh * 0.24);
      ctx.lineTo(nw * 0.08, -nh * 0.34);
      ctx.lineTo(nw * 0.14, -nh * 0.14);
      ctx.lineTo(-nw * 0.12, -nh * 0.08);
      ctx.fill();
      ctx.fillStyle = '#F5DC9B';
      ctx.beginPath();
      ctx.arc(nw * 0.12, nh * 0.12, nw * 0.1, 0, Math.PI * 2);
      ctx.fill();
    } else if (design === 'MINIMAL_ART') {
      ctx.strokeStyle = a;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(-nw * 0.42, nh * 0.05);
      ctx.quadraticCurveTo(0, -nh * 0.18, nw * 0.42, nh * 0.12);
      ctx.stroke();
      ctx.fillStyle = a;
      ctx.beginPath();
      ctx.arc(0, -nh * 0.26, 2.6, 0, Math.PI * 2);
      ctx.fill();
    }

    // Reflejo especular realista (excepto en Mate)
    if (design !== 'LISO_MATE') {
      ctx.strokeStyle = 'rgba(255,255,255,0.48)';
      ctx.lineWidth = Math.max(2, nw * 0.11);
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(-nw * 0.22, -nh * 0.32);
      ctx.quadraticCurveTo(-nw * 0.16, 0, -nw * 0.2, nh * 0.32);
      ctx.stroke();
    }
    ctx.restore();

    // Borde sutil de cutícula
    traceSculptedNailPath(ctx, opts.shape || 'ALMENDRA', nw, nh);
    ctx.strokeStyle = 'rgba(255,255,255,0.28)';
    ctx.lineWidth = 1;
    ctx.stroke();

    // Indicador draggable solo cuando la clienta está ajustando sobre su propia foto
    if (showHandles) {
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.9)';
      ctx.lineWidth = 1.6;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.arc(0, 0, nw * 0.62, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);
    }
    ctx.restore();
  }

  function drawBrowOverlay(ctx, anchors, opts) {
    const pigment = opts.colorHex || '#4D3326';
    const arch = opts.arch || 'SUAVE';
    const tech = opts.technique || 'HENNA';
    const lb = anchors.leftBrow;
    const rb = anchors.rightBrow;

    const archLift = arch === 'ARQUEADA' ? 20 : (arch === 'SUAVE' ? 14 : (arch === 'RECTA' ? 5 : 10));
    const alpha = tech === 'HENNA' || tech === 'HIBRIDO' ? 0.72 : (tech === 'LAMINADO' ? 0.56 : 0.42);

    [
      { cx: lb.x, cy: lb.y, dir: -1 },
      { cx: rb.x, cy: rb.y, dir: 1 },
    ].forEach(side => {
      ctx.save();
      ctx.translate(side.cx, side.cy);
      ctx.scale(side.dir, 1);

      // Sombreado ombré localizado en la ceja
      const g = ctx.createLinearGradient(-44, 0, 48, 0);
      g.addColorStop(0, hexToRgba(pigment, alpha * 0.45));
      g.addColorStop(0.55, hexToRgba(pigment, alpha));
      g.addColorStop(1, hexToRgba(pigment, alpha * 0.88));

      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(-42, 4);
      ctx.quadraticCurveTo(4, -archLift - 5, 22, -archLift + 1);
      ctx.quadraticCurveTo(38, -2, 48, 9);
      ctx.quadraticCurveTo(28, 3, 14, -archLift + 9);
      ctx.quadraticCurveTo(-12, 2, -42, 11);
      ctx.closePath();
      ctx.fill();

      // Micro-trazos de pelo a pelo en Laminado o Híbrido
      if (tech === 'LAMINADO' || tech === 'HIBRIDO') {
        ctx.strokeStyle = hexToRgba(shadeHex(pigment, -18), 0.75);
        ctx.lineWidth = 1.4;
        for (let sx = -36; sx <= 38; sx += 5.5) {
          ctx.beginPath();
          ctx.moveTo(sx, 7);
          ctx.lineTo(sx + 4, -archLift * 0.45 - 4);
          ctx.stroke();
        }
      }
      ctx.restore();
    });

    // Líneas de Visagismo Áureo (opcional toggleable)
    if (opts.showGoldenRatio) {
      ctx.save();
      ctx.strokeStyle = 'rgba(200, 162, 122, 0.9)';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([5, 4]);
      const nx = anchors.noseX || 360;
      const ny = anchors.noseY || 318;
      // Inicio, punto alto y cola lado derecho
      [
        [nx + 16, ny, rb.x - 42, rb.y - 22],
        [nx + 16, ny, rb.x + 14, rb.y - 30],
        [nx + 16, ny, rb.x + 48, rb.y - 10],
        [nx - 16, ny, lb.x + 42, lb.y - 22],
        [nx - 16, ny, lb.x - 14, lb.y - 30],
        [nx - 16, ny, lb.x - 48, lb.y - 10],
      ].forEach(([x1, y1, x2, y2]) => {
        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.lineTo(x2, y2);
        ctx.stroke();
      });
      ctx.restore();
    }
  }

  function drawLashOverlay(ctx, anchors, opts) {
    const ec = anchors.eyeCenter || { x: 360, y: 280, scale: 1.0 };
    const tone = opts.colorHex || '#141213';
    const effect = opts.effect || 'HIBRIDA';
    const curl = opts.curl || 'C';

    const count = effect === 'VOLUMEN_RUSO' ? 52 : (effect === 'HIBRIDA' || effect === 'CAT_EYE' ? 38 : (effect === 'CLASICA' ? 28 : 20));
    const baseLen = curl === 'D' || curl === 'L' ? 54 : (curl === 'CC' ? 46 : 38);

    ctx.save();
    ctx.translate(ec.x - 360, ec.y - 280);
    ctx.strokeStyle = tone;
    ctx.lineCap = 'round';

    for (let i = 0; i < count; i++) {
      const t = i / (count - 1);
      // Curva del párpado superior: de (182, 288) pasando por (360, 200) hasta (538, 286)
      const x0 = (1 - t) * (1 - t) * 182 + 2 * (1 - t) * t * 360 + t * t * 538;
      const y0 = (1 - t) * (1 - t) * 288 + 2 * (1 - t) * t * 200 + t * t * 286;

      let mult = 0.65 + Math.sin(t * Math.PI) * 0.45;
      if (effect === 'CAT_EYE') {
        mult = 0.55 + t * 0.72;
      }
      const len = baseLen * mult;
      const angle = -Math.PI / 2 + (t - 0.5) * 1.15;
      const x1 = x0 + Math.cos(angle) * len;
      const y1 = y0 + Math.sin(angle) * len;
      const cx = (x0 + x1) / 2 + (t - 0.5) * 16;
      const cy = (y0 + y1) / 2 - 12;

      ctx.lineWidth = effect === 'VOLUMEN_RUSO' ? 2.4 : (effect === 'HIBRIDA' ? 2.0 : 1.5);
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo(cx, cy, x1, y1);
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawHairOverlay(ctx, w, h, opts) {
    const hex = opts.colorHex || '#B58A4D';
    const tech = opts.technique || 'BALAYAGE';

    ctx.save();
    traceHairSilhouette(ctx);
    ctx.clip();

    if (tech === 'BALAYAGE') {
      const grad = ctx.createLinearGradient(0, 140, 0, 500);
      grad.addColorStop(0, hexToRgba(hex, 0.04));
      grad.addColorStop(0.38, hexToRgba(hex, 0.45));
      grad.addColorStop(0.75, hexToRgba(hex, 0.76));
      grad.addColorStop(1, hexToRgba(shadeHex(hex, 12), 0.82));
      ctx.globalCompositeOperation = 'color';
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, w, h);

      ctx.globalCompositeOperation = 'soft-light';
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, w, h);
    } else if (tech === 'BABYLIGHTS') {
      ctx.globalCompositeOperation = 'screen';
      for (let x = 205; x <= 515; x += 22) {
        ctx.strokeStyle = hexToRgba(shadeHex(hex, 18), 0.48);
        ctx.lineWidth = 7;
        ctx.beginPath();
        ctx.moveTo(x, 80);
        ctx.bezierCurveTo(x - 16, 220, x + 20, 350, x - 6, 515);
        ctx.stroke();
      }
    } else {
      ctx.globalCompositeOperation = 'color';
      ctx.fillStyle = hexToRgba(hex, 0.68);
      ctx.fillRect(0, 0, w, h);
      ctx.globalCompositeOperation = 'soft-light';
      ctx.fillStyle = hexToRgba(hex, 0.36);
      ctx.fillRect(0, 0, w, h);
    }
    ctx.restore();
  }

  /* =========================================================================
     4. ORQUESTADOR DE CANVAS: ANTES / DESPUÉS LOCALIZADO + ARRASTRE TÁCTIL
     ========================================================================= */
  function renderStudioCanvas(canvas, config) {
    if (!canvas) return;
    const w = 720;
    const h = 540;
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext('2d');

    const vertical = config.verticalCode || 'NAIL_STUDIO';
    const splitPct = config.cleanExport ? 0 : (Number(config.splitPct != null ? config.splitPct : 45) / 100);
    const splitX = Math.round(w * splitPct);

    const drawBase = () => {
      if (config.userPhotoImg) {
        // Cover crop proporcional sin deformar la foto real
        const iw = config.userPhotoImg.width;
        const ih = config.userPhotoImg.height;
        const scale = Math.max(w / iw, h / ih);
        const dw = iw * scale;
        const dh = ih * scale;
        ctx.drawImage(config.userPhotoImg, (w - dw) / 2, (h - dh) / 2, dw, dh);
      } else if (vertical === 'NAIL_STUDIO') {
        drawNailStudioModel(ctx, w, h);
      } else if (vertical === 'BROW_STUDIO') {
        drawBrowStudioModel(ctx, w, h);
      } else if (vertical === 'LASH_STUDIO') {
        drawLashStudioModel(ctx, w, h);
      } else {
        drawHairStudioModel(ctx, w, h);
      }
    };

    // 1. Foto / Modelo base completa ("Antes")
    drawBase();

    // 2. Capa localizada del diseño ("Después") recortada a la derecha del slider
    ctx.save();
    ctx.beginPath();
    ctx.rect(splitX, 0, w - splitX, h);
    ctx.clip();

    const anchors = config.anchors || defaultAnchorsForVertical(vertical);
    const showHandles = Boolean(config.userPhotoImg) && !config.cleanExport;

    if (vertical === 'NAIL_STUDIO') {
      (anchors.nails || []).forEach(nailAnchor => {
        drawSingleSculptedNail(ctx, nailAnchor, {
          shape: config.nailShape,
          lengthScale: config.nailLengthScale,
          globalScale: anchors.globalScale || 1.0,
          colorHex: config.colorHex,
          accentHex: config.accentHex,
          designCode: config.designCode,
        }, showHandles);
      });
    } else if (vertical === 'BROW_STUDIO') {
      drawBrowOverlay(ctx, anchors, {
        colorHex: config.colorHex,
        arch: config.browArch,
        technique: config.browTechnique,
        showGoldenRatio: config.showGoldenRatio,
      });
    } else if (vertical === 'LASH_STUDIO') {
      drawLashOverlay(ctx, anchors, {
        colorHex: config.colorHex,
        effect: config.lashEffect,
        curl: config.lashCurl,
      });
    } else if (vertical === 'HAIR_STUDIO') {
      drawHairOverlay(ctx, w, h, {
        colorHex: config.colorHex,
        technique: config.hairTechnique,
      });
    }
    ctx.restore();

    // 3. Línea divisoria Antes / Después (solo en modo interactivo, oculta al exportar ficha)
    if (!config.cleanExport && splitX > 2 && splitX < w - 2) {
      ctx.save();
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(splitX, 0);
      ctx.lineTo(splitX, h);
      ctx.stroke();

      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(splitX, h / 2, 16, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#231F1D';
      ctx.font = 'bold 12px Plus Jakarta Sans, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('↔', splitX, h / 2 + 4);

      ctx.textAlign = 'left';
      ctx.fillStyle = 'rgba(35,31,29,0.72)';
      ctx.beginPath();
      ctx.roundRect(14, 14, 68, 26, 13);
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.fillText('Antes', 30, 31);

      ctx.fillStyle = 'rgba(35,31,29,0.72)';
      ctx.beginPath();
      ctx.roundRect(w - 96, 14, 82, 26, 13);
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.fillText('Tu Look', w - 80, 31);
      ctx.restore();
    }
  }

  function exportCleanSnapshot(canvas, config) {
    const temp = document.createElement('canvas');
    renderStudioCanvas(temp, Object.assign({}, config, { cleanExport: true }));
    return temp.toDataURL('image/jpeg', 0.82);
  }

  global.BeautyStudioEngine = {
    svg: {
      nail: svgNailPreview,
      brow: svgBrowPreview,
      lash: svgLashCurlPreview,
      barber: svgBarberCutPreview,
    },
    defaultAnchorsForVertical,
    renderStudioCanvas,
    exportCleanSnapshot,
  };
})(window);
