(function () {
  'use strict';

  const cfg = window.BAKKO_CONFIG || {};
  // Les 500 premiers inscrits sont Membres Fondateurs (Pass VIP + bonus). Ces places sont toutes prises :
  // la page ne les propose plus, les textes par défaut sont dans index.html.
  const TOTAL_FOUNDER_SPOTS = Number(cfg.TOTAL_SPOTS) || 500;
  // Aucun chiffre inventé : on part de 0 et on n'affiche que les vraies inscriptions.
  const BASE_CLAIMED = 0;
  const PAGE_OPENED_AT = Date.now();

  // Statistiques anonymes (PostHog) : jamais de prénom, de numéro ni de code parrain.
  function track(eventName, props) {
    try {
      if (window.posthog && typeof window.posthog.capture === 'function') {
        window.posthog.capture(eventName, props || {});
      }
    } catch (e) {}
  }
  const GOOGLE_SCRIPT_URL = (cfg.GOOGLE_SCRIPT_URL || '').trim();
  const POLL_INTERVAL_MS = Number(cfg.POLL_INTERVAL_MS) || 15000;

  const STORAGE_KEYS = {
    USER: 'bakko_vip_member_v2',
    STATS: 'bakko_waitlist_stats_v3',
    MERCHANT: 'bakko_merchant_lead_v2'
  };

  const DEFAULT_STATS = {
    totalSpots: TOTAL_FOUNDER_SPOTS,
    baseClaimed: BASE_CLAIMED,
    claimed: BASE_CLAIMED,
    remaining: TOTAL_FOUNDER_SPOTS - BASE_CLAIMED,
    zones: [
      { name: 'Campus UL', shortName: 'Campus UL', count: 0, target: 100 },
      { name: 'Tokoin', shortName: 'Tokoin', count: 0, target: 100 },
      { name: 'Agoè Assiyéyé / Cacavéli', shortName: 'Agoè', count: 0, target: 100 },
      { name: 'Hédzranawoé', shortName: 'Hédzranawoé', count: 0, target: 100 },
      { name: 'Adidogomé', shortName: 'Adidogomé', count: 0, target: 100 },
      { name: 'Avedji', shortName: 'Avedji', count: 0, target: 100 },
      { name: 'Vakpossito', shortName: 'Vakpossito', count: 0, target: 100 }
    ],
    topReferrers: []
  };

  let stats = loadLocalStats();
  let backendMode = GOOGLE_SCRIPT_URL ? 'google_sheets' : 'auto';
  let toastTimer = null;
  let eventSource = null;

  /* -------------------------------------------------------------------
   * 1. STOCKAGE LOCAL SÉCURISÉ
   * ------------------------------------------------------------------- */
  function safeGetItem(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }
  function safeSetItem(key, value) {
    try { localStorage.setItem(key, value); } catch (e) {}
  }
  function safeRemoveItem(key) {
    try { localStorage.removeItem(key); } catch (e) {}
  }

  function loadLocalStats() {
    const raw = safeGetItem(STORAGE_KEYS.STATS);
    if (raw) {
      try {
        const parsed = JSON.parse(raw);
        if (parsed && typeof parsed.claimed === 'number' && Array.isArray(parsed.zones)) {
          return parsed;
        }
      } catch (e) {}
    }
    return JSON.parse(JSON.stringify(DEFAULT_STATS));
  }

  function saveLocalStats() {
    safeSetItem(STORAGE_KEYS.STATS, JSON.stringify(stats));
  }

  function applyStatsPayload(incoming) {
    if (!incoming || typeof incoming.claimed !== 'number') return;
    // Ancienne version du script Google : ses chiffres incluaient une base fictive -> ignorés.
    const isReal = Number(incoming.version) >= 2;
    if (!isReal) return;
    if (typeof incoming.realSignups === 'number') incoming.claimed = incoming.realSignups;
    stats = {
      totalSpots: incoming.totalSpots || TOTAL_FOUNDER_SPOTS,
      baseClaimed: incoming.baseClaimed || BASE_CLAIMED,
      claimed: Math.min(TOTAL_FOUNDER_SPOTS, Math.max(BASE_CLAIMED, incoming.claimed)),
      remaining: Math.max(0, (incoming.totalSpots || TOTAL_FOUNDER_SPOTS) - incoming.claimed),
      zones: Array.isArray(incoming.zones) && incoming.zones.length ? incoming.zones : stats.zones,
      topReferrers: Array.isArray(incoming.topReferrers) ? incoming.topReferrers : []
    };
    saveLocalStats();
    renderTopReferrers();
  }

  /* -------------------------------------------------------------------
   * 2. SYNCHRONISATION TEMPS RÉEL (GOOGLE SHEETS / SERVEUR EXCEL LOCAL)
   * ------------------------------------------------------------------- */
  function isHttpOrigin() {
    return window.location.protocol === 'http:' || window.location.protocol === 'https:';
  }

  async function fetchLiveStats() {
    if (GOOGLE_SCRIPT_URL) {
      try {
        const res = await fetch(GOOGLE_SCRIPT_URL, {
          method: 'GET',
          cache: 'no-store',
          redirect: 'follow'
        });
        const data = await res.json();
        if (data && data.ok) {
          backendMode = 'google_sheets';
          applyStatsPayload(data);
        }
      } catch (e) {}
      return;
    }

    if (isHttpOrigin()) {
      try {
        const res = await fetch('/api/stats', { method: 'GET', cache: 'no-store' });
        if (res.ok) {
          const data = await res.json();
          if (data && data.ok) {
            backendMode = 'excel_local';
            applyStatsPayload(data);
            connectSseStream();
            return;
          }
        }
      } catch (e) {}
    }

    backendMode = 'local_fallback';
  }

  function connectSseStream() {
    if (eventSource || !isHttpOrigin() || typeof EventSource === 'undefined') return;
    try {
      eventSource = new EventSource('/api/events');
      eventSource.addEventListener('stats', function (ev) {
        try {
          const data = JSON.parse(ev.data);
          applyStatsPayload(data);
        } catch (e) {}
      });
      eventSource.onerror = function () {
        if (eventSource) {
          eventSource.close();
          eventSource = null;
        }
      };
    } catch (e) {}
  }

  function startLiveSync() {
    fetchLiveStats();
    setInterval(function () {
      if (!document.hidden && (!eventSource || GOOGLE_SCRIPT_URL)) {
        fetchLiveStats();
      }
    }, POLL_INTERVAL_MS);

    document.addEventListener('visibilitychange', function () {
      if (!document.hidden) fetchLiveStats();
    });
  }

  /* -------------------------------------------------------------------
   * 3. RENDU DU TOP PARRAINS (ICÔNES SVG UNIQUEMENT)
   * ------------------------------------------------------------------- */
  function renderTopReferrers() {
    const container = document.getElementById('top-referrers-list');
    if (!container) return;
    const list = stats.topReferrers || [];
    if (!list.length) {
      container.innerHTML = '<p class="text-slate-500 bg-slate-50 border border-slate-200/70 rounded-xl px-3 py-2.5">Le classement s\'affichera dès les premiers parrainages. Partage ton lien pour prendre la tête !</p>';
      return;
    }

    container.innerHTML = list.map(function (item, idx) {
      const rank = item.rank || (idx + 1);
      const isFirst = rank === 1;
      const badgeClass = isFirst
        ? 'bg-bakko-gold text-bakko-dark'
        : (rank === 2 ? 'bg-slate-300 text-bakko-dark' : 'bg-amber-200/70 text-amber-900');

      return (
        '<div class="flex items-center justify-between ' +
        (isFirst ? 'bg-amber-50/80 border-amber-200' : 'bg-slate-50 border-slate-200/70') +
        ' border px-3 py-2 rounded-xl">' +
          '<div class="flex items-center gap-2.5 font-bold text-bakko-dark">' +
            '<span class="w-6 h-6 rounded-full ' + badgeClass + ' font-display font-black text-xs flex items-center justify-center shrink-0">' + rank + '</span>' +
            '<span>' + escapeHtml(item.name) + ' <span class="text-slate-500 font-medium text-xs">(' + escapeHtml(item.zone) + ')</span></span>' +
          '</div>' +
          '<div class="flex items-center gap-2">' +
            '<span class="font-bold text-slate-600">' + item.count + ' amis</span>' +
            '<span class="' + (isFirst ? 'bg-bakko-gold' : 'bg-slate-200') + ' text-bakko-dark font-black text-[11px] px-2 py-0.5 rounded-lg">' + escapeHtml(item.prize) + '</span>' +
          '</div>' +
        '</div>'
      );
    }).join('');
  }

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* -------------------------------------------------------------------
   * 4. PARRAINAGE URL & FORMATAGE TÉLÉPHONE
   * ------------------------------------------------------------------- */
  function getPersonalReferralLink(refCode) {
    const baseUrl = (window.location.origin && window.location.origin !== 'null' && window.location.protocol.indexOf('http') === 0)
      ? window.location.origin + window.location.pathname
      : 'https://sitebakko.vercel.app/';
    return baseUrl + '?ref=' + encodeURIComponent(refCode);
  }

  function initReferralParam() {
    try {
      const params = new URLSearchParams(window.location.search);
      const ref = params.get('ref');
      if (ref && ref.trim().length >= 3) {
        const cleanRef = ref.trim().toUpperCase().slice(0, 20);
        const input = document.getElementById('referralInput');
        if (input) input.value = cleanRef;
        const codeEl = document.getElementById('ref-detected-code');
        const bannerEl = document.getElementById('ref-detected-banner');
        if (codeEl) codeEl.textContent = cleanRef;
        if (bannerEl) bannerEl.classList.remove('hidden');
      }
    } catch (e) {}
  }

  function attachPhoneFormatter(inputId) {
    const el = document.getElementById(inputId);
    if (!el) return;
    el.addEventListener('input', function () {
      const digits = this.value.replace(/\D/g, '').slice(0, 8);
      this.value = digits.replace(/(\d{2})(?=\d)/g, '$1 ').trim();
    });
  }

  /* -------------------------------------------------------------------
   * 5. VRAI GÉNÉRATEUR DE QR CODE ISO/IEC 18004 (SVG + CANVAS)
   * ------------------------------------------------------------------- */
  function buildRealQrMatrix(text) {
    if (typeof window.qrcode !== 'function') {
      throw new Error('qrcode library missing');
    }
    const qr = window.qrcode(0, 'M');
    qr.addData(text, 'Byte');
    qr.make();
    const count = qr.getModuleCount();
    const matrix = [];
    for (let r = 0; r < count; r++) {
      const row = [];
      for (let c = 0; c < count; c++) {
        row.push(qr.isDark(r, c));
      }
      matrix.push(row);
    }
    return matrix;
  }

  function renderQrSvg(qrText) {
    const svg = document.getElementById('vip-qr-svg');
    if (!svg) return;
    const matrix = buildRealQrMatrix(qrText);
    const size = matrix.length;
    const qz = 3;
    const total = size + qz * 2;
    svg.setAttribute('viewBox', '0 0 ' + total + ' ' + total);
    svg.setAttribute('shape-rendering', 'crispEdges');

    let rects = '<rect x="0" y="0" width="' + total + '" height="' + total + '" fill="#FFFFFF" />';
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        if (matrix[r][c]) {
          rects += '<rect x="' + (c + qz) + '" y="' + (r + qz) + '" width="1" height="1" fill="#0F172A" />';
        }
      }
    }
    svg.innerHTML = rects;
  }

  /* -------------------------------------------------------------------
   * 6. CONFETTIS & AFFICHAGE DU PASS VIP
   * ------------------------------------------------------------------- */
  function triggerConfetti() {
    const colors = ['#00D26A', '#FACC15', '#0F172A', '#34D399', '#FFFFFF'];
    for (let i = 0; i < 32; i++) {
      const piece = document.createElement('div');
      piece.className = 'confetti-piece';
      piece.style.left = Math.random() * 100 + 'vw';
      piece.style.width = (7 + Math.random() * 6) + 'px';
      piece.style.height = (7 + Math.random() * 9) + 'px';
      piece.style.backgroundColor = colors[i % colors.length];
      piece.style.borderRadius = Math.random() > 0.5 ? '50%' : '3px';
      piece.style.animationDuration = (1.5 + Math.random() * 1.2) + 's';
      piece.style.animationDelay = (Math.random() * 0.3) + 's';
      document.body.appendChild(piece);
      setTimeout(function () { piece.remove(); }, 3200);
    }
  }

  // Les 500 premiers inscrits ont le Pass VIP ; les suivants sont sur la liste du lancement officiel.
  function isVipMember(member) {
    if (member && typeof member.vip === 'boolean') return member.vip;
    return Number(member && member.memberNumber) <= TOTAL_FOUNDER_SPOTS;
  }

  function showVipDashboard(member) {
    document.getElementById('signup-card').classList.add('hidden');
    document.getElementById('vip-dashboard').classList.remove('hidden');

    const numStr = '#' + String(member.memberNumber).padStart(4, '0');
    const vip = isVipMember(member);
    const setText = function (id, val) {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    };
    setText('vip-welcome-text', vip ? 'Ta place VIP est bloquée.' : 'Tu es inscrit(e) pour le lancement officiel.');
    setText('vip-welcome-sub', vip
      ? 'Télécharge ton Pass ci-dessous et garde-le dans ta galerie pour nos tournages à Lomé.'
      : 'On te prévient sur WhatsApp dès que l\'appli est disponible. En attendant, invite tes amis : les inscriptions continuent !');
    setText('vip-card-badge', vip ? '+500 FCFA VERROUILLÉS' : 'LISTE DE LANCEMENT');
    // Le jaune est réservé aux montants : badge doré pour le bonus VIP, vert sinon.
    const badge = document.getElementById('vip-card-badge');
    badge.classList.toggle('bg-bakko-gold', vip);
    badge.classList.toggle('bg-bakko-green', !vip);
    setText('vip-card-tier', vip ? 'Membre Fondateur • Lomé' : 'Membre • Lomé');
    setText('vip-card-status', vip ? 'Pass VIP Actif' : 'Inscription confirmée');
    setText('vip-card-footer', vip ? '500 Premiers Fondateurs' : 'Lancement officiel');
    setText('download-pass-label', vip ? 'Télécharger mon Pass (PNG)' : 'Télécharger ma carte (PNG)');
    document.getElementById('vip-welcome-name').textContent = member.firstName;
    document.getElementById('vip-member-number').textContent = numStr;
    document.getElementById('vip-card-name').textContent = member.firstName;
    document.getElementById('vip-card-neighborhood').textContent = member.neighborhood;
    document.getElementById('vip-card-refcode').textContent = member.refCode;

    const personalLink = getPersonalReferralLink(member.refCode);
    document.getElementById('personal-ref-link').value = personalLink;

    // Ce message est lu par de nouveaux visiteurs : il ne doit pas laisser croire qu'il reste des Pass VIP.
    const waMessage = (vip
      ? 'Salut ! Je suis Membre Fondateur ' + numStr + ' de BAKKO'
      : 'Salut ! Je viens de m\'inscrire sur BAKKO') +
      ', la nouvelle appli a Lome qui te rembourse du cash sur tes achats (convertible en forfaits internet et appel des 200 F ou Mixx/Flooz).\n\n' +
      'Les inscriptions continuent ! Inscris-toi gratuitement en 15 sec avec mon lien :\n' +
      personalLink;
    document.getElementById('whatsapp-share-btn').href = 'https://wa.me/?text=' + encodeURIComponent(waMessage);

    renderQrSvg(personalLink);
    renderTopReferrers();
  }

  /* -------------------------------------------------------------------
   * 7. SOUMISSION FORMULAIRE LISTE D'ATTENTE VIP
   * ------------------------------------------------------------------- */
  function showFormError(msg) {
    const errBox = document.getElementById('form-error-box');
    const errText = document.getElementById('form-error-text');
    if (errText) errText.textContent = msg;
    errBox.classList.remove('hidden');
    errBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  function setVipSubmitLoading(isLoading) {
    const btn = document.getElementById('submit-vip-btn');
    const label = document.getElementById('submit-vip-label');
    if (!btn || !label) return;
    btn.disabled = isLoading;
    btn.classList.toggle('opacity-80', isLoading);
    label.textContent = isLoading ? 'Enregistrement en cours...' : 'M\'inscrire gratuitement';
  }

  async function submitVipRegistration(payload) {
    // 1. Google Apps Script Web App si configuré
    if (GOOGLE_SCRIPT_URL) {
      const res = await fetch(GOOGLE_SCRIPT_URL, {
        method: 'POST',
        redirect: 'follow',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify({ action: 'vip', ...payload })
      });
      return res.json();
    }

    // 2. Serveur Node.js local temps réel (Excel + SSE) si servi en HTTP/HTTPS
    if (isHttpOrigin()) {
      try {
        const res = await fetch('/api/register', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        if (res.status !== 404 && res.status !== 405) {
          return res.json();
        }
      } catch (e) {}
    }

    // 3. Repli local offline (ouverture directe file:// sans backend)
    const cleanPrefix = payload.firstName
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-zA-Z]/g, '')
      .toUpperCase()
      .slice(0, 3) || 'LOM';

    // Les 500 places VIP sont prises : un nouvel inscrit vient toujours après.
    const nextNumber = Math.max(TOTAL_FOUNDER_SPOTS, stats.claimed) + 1;
    const nextClaimed = Math.min(TOTAL_FOUNDER_SPOTS, nextNumber);
    const updatedZones = stats.zones.map(function (z) {
      return z.name === payload.neighborhood ? { ...z, count: z.count + 1 } : z;
    });

    const member = {
      firstName: payload.firstName.charAt(0).toUpperCase() + payload.firstName.slice(1),
      phone: '+228 ' + payload.rawPhone.replace(/(\d{2})(?=\d)/g, '$1 ').trim(),
      neighborhood: payload.neighborhood,
      memberNumber: nextNumber,
      refCode: 'BAK-' + cleanPrefix + nextNumber,
      referredBy: payload.referredBy || null,
      createdAt: new Date().toISOString(),
      vip: false
    };

    return {
      ok: true,
      alreadyRegistered: false,
      member: member,
      stats: {
        totalSpots: TOTAL_FOUNDER_SPOTS,
        baseClaimed: BASE_CLAIMED,
        claimed: nextClaimed,
        remaining: Math.max(0, TOTAL_FOUNDER_SPOTS - nextClaimed),
        zones: updatedZones,
        topReferrers: stats.topReferrers
      }
    };
  }

  document.getElementById('waitlist-form').addEventListener('submit', async function (e) {
    e.preventDefault();
    document.getElementById('form-error-box').classList.add('hidden');

    const firstName = document.getElementById('firstName').value.trim();
    const rawPhone = document.getElementById('whatsapp').value.replace(/\D/g, '');
    const neighborhood = document.getElementById('neighborhood').value;
    const referredBy = document.getElementById('referralInput').value.trim().toUpperCase();
    const consent = document.getElementById('legalConsent').checked;

    if (firstName.length < 2) {
      showFormError('Merci d\'indiquer ton prénom (au moins 2 lettres).');
      return;
    }
    if (rawPhone.length !== 8) {
      showFormError('Entre un numéro WhatsApp togolais valide à 8 chiffres (ex : 90 12 34 56).');
      return;
    }
    if (!neighborhood) {
      showFormError('Choisis ton quartier à Lomé pour débloquer les partenaires près de chez toi.');
      return;
    }
    if (!consent) {
      showFormError('Merci de cocher la case d\'acceptation de la Politique de Confidentialité.');
      return;
    }

    setVipSubmitLoading(true);
    try {
      const result = await submitVipRegistration({
        firstName: firstName,
        rawPhone: rawPhone,
        phone: rawPhone,
        neighborhood: neighborhood,
        referredBy: referredBy || null,
        // anti-robot : champ piège + temps de remplissage
        website: (document.getElementById('website') || {}).value || '',
        fillMs: Date.now() - PAGE_OPENED_AT
      });

      if (!result || !result.ok) {
        track('vip_signup_failed', { full: !!(result && result.full) });
        if (result && result.stats) applyStatsPayload(result.stats);
        showFormError((result && result.error) || 'Une erreur est survenue lors de l\'inscription.');
        return;
      }

      if (result.stats) {
        applyStatsPayload(result.stats);
      }

      track('vip_signup_success', {
        neighborhood: neighborhood,
        has_referral: !!referredBy,
        already_registered: !!result.alreadyRegistered
      });

      const member = result.member;
      // Les 500 places VIP sont prises : seul un numéro déjà inscrit peut retrouver un Pass VIP.
      if (!result.alreadyRegistered) member.vip = false;
      safeSetItem(STORAGE_KEYS.USER, JSON.stringify(member));
      showVipDashboard(member);

      const memberNum = '#' + String(member.memberNumber).padStart(4, '0');
      const vip = isVipMember(member);
      if (result.alreadyRegistered) {
        showActionToast(vip
          ? 'Numéro déjà inscrit : ton Pass VIP ' + memberNum + ' a été restauré.'
          : 'Numéro déjà inscrit : ton inscription ' + memberNum + ' a été restaurée.');
      } else {
        triggerConfetti();
        showActionToast(vip
          ? 'Pass VIP ' + memberNum + ' activé. +500 FCFA verrouillés.'
          : 'Inscription ' + memberNum + ' confirmée. On te prévient au lancement officiel.');
      }

      document.getElementById('pass-vip-section').scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (err) {
      showFormError('Impossible de joindre le serveur. Vérifie ta connexion et réessaie.');
    } finally {
      setVipSubmitLoading(false);
    }
  });

  /* -------------------------------------------------------------------
   * 8. GÉNÉRATION PNG DU PASS VIP (SANS EMOJI, GÉOMÉTRIE VECTORIELLE)
   * ------------------------------------------------------------------- */
  window.downloadVipPassPng = function () {
    const raw = safeGetItem(STORAGE_KEYS.USER);
    if (!raw) return;
    const member = JSON.parse(raw);

    const canvas = document.getElementById('vip-pass-canvas');
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;

    const bgGrad = ctx.createLinearGradient(0, 0, W, H);
    bgGrad.addColorStop(0, '#0F172A');
    bgGrad.addColorStop(0.55, '#111D38');
    bgGrad.addColorStop(1, '#072A1C');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    const glow1 = ctx.createRadialGradient(W * 0.85, H * 0.14, 20, W * 0.85, H * 0.14, 480);
    glow1.addColorStop(0, 'rgba(0, 210, 106, 0.35)');
    glow1.addColorStop(1, 'rgba(0, 210, 106, 0)');
    ctx.fillStyle = glow1;
    ctx.fillRect(0, 0, W, H);

    const glow2 = ctx.createRadialGradient(W * 0.15, H * 0.85, 20, W * 0.15, H * 0.85, 420);
    glow2.addColorStop(0, 'rgba(250, 204, 21, 0.25)');
    glow2.addColorStop(1, 'rgba(250, 204, 21, 0)');
    ctx.fillStyle = glow2;
    ctx.fillRect(0, 0, W, H);

    function roundRect(x, y, w, h, r) {
      ctx.beginPath();
      ctx.moveTo(x + r, y);
      ctx.arcTo(x + w, y, x + w, y + h, r);
      ctx.arcTo(x + w, y + h, x, y + h, r);
      ctx.arcTo(x, y + h, x, y, r);
      ctx.arcTo(x, y, x + w, y, r);
      ctx.closePath();
    }

    roundRect(64, 64, W - 128, H - 128, 56);
    ctx.fillStyle = 'rgba(255, 255, 255, 0.04)';
    ctx.fill();
    ctx.lineWidth = 4;
    ctx.strokeStyle = 'rgba(0, 210, 106, 0.45)';
    ctx.stroke();

    roundRect(120, 128, 124, 124, 34);
    ctx.fillStyle = '#00D26A';
    ctx.fill();

    ctx.fillStyle = '#0F172A';
    ctx.font = '900 76px Outfit, Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('B', 182, 193);

    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 68px Outfit, Arial, sans-serif';
    ctx.fillText('bakko', 274, 196);

    ctx.fillStyle = '#00D26A';
    ctx.font = '700 26px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText('TON ARGENT REVIENT • LOME, TOGO', 276, 236);

    roundRect(120, 310, 520, 68, 34);
    ctx.fillStyle = 'rgba(0, 210, 106, 0.18)';
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#00D26A';
    ctx.stroke();

    // Puce vectorielle dans le badge
    ctx.beginPath();
    ctx.arc(156, 344, 8, 0, Math.PI * 2);
    ctx.fillStyle = '#00D26A';
    ctx.fill();

    ctx.fillStyle = '#00D26A';
    ctx.font = '800 26px "Plus Jakarta Sans", Arial, sans-serif';
    const vipPass = isVipMember(member);
    ctx.fillText(vipPass ? 'PASS VIP MEMBRE FONDATEUR' : 'MEMBRE • LANCEMENT OFFICIEL', 182, 353);

    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 28px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText('NUMERO OFFICIEL DE MEMBRE', 124, 456);

    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 138px Outfit, Arial, sans-serif';
    ctx.fillText('#' + String(member.memberNumber).padStart(4, '0'), 118, 588);

    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 26px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText(vipPass ? 'TITULAIRE DU PASS' : 'TITULAIRE DE LA CARTE', 124, 675);

    ctx.fillStyle = '#FFFFFF';
    ctx.font = '800 58px Outfit, Arial, sans-serif';
    ctx.fillText(member.firstName, 124, 742);

    ctx.fillStyle = '#6EE7B7';
    ctx.font = '700 32px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText('Quartier : ' + member.neighborhood + ' — Lome', 124, 798);

    roundRect(120, 860, W - 240, 108, 28);
    ctx.fillStyle = vipPass ? '#FACC15' : '#00D26A';
    ctx.fill();

    ctx.fillStyle = '#0F172A';
    ctx.textAlign = 'center';
    ctx.font = '900 38px Outfit, Arial, sans-serif';
    ctx.fillText(vipPass ? 'BONUS VERROUILLE : +500 FCFA' : 'INSCRIT POUR LE LANCEMENT', W / 2, 927);

    const qrBoxSize = 320;
    const qrBoxX = (W - qrBoxSize) / 2;
    const qrBoxY = 1015;
    roundRect(qrBoxX, qrBoxY, qrBoxSize, qrBoxSize, 28);
    ctx.fillStyle = '#FFFFFF';
    ctx.fill();

    const qrUrl = getPersonalReferralLink(member.refCode);
    const matrix = buildRealQrMatrix(qrUrl);
    const pad = 24;
    const cell = (qrBoxSize - pad * 2) / matrix.length;
    ctx.fillStyle = '#0F172A';
    for (let r = 0; r < matrix.length; r++) {
      for (let c = 0; c < matrix.length; c++) {
        if (matrix[r][c]) {
          const x = Math.floor(qrBoxX + pad + c * cell);
          const y = Math.floor(qrBoxY + pad + r * cell);
          const w = Math.ceil(qrBoxX + pad + (c + 1) * cell) - x;
          const h = Math.ceil(qrBoxY + pad + (r + 1) * cell) - y;
          ctx.fillRect(x, y, w, h);
        }
      }
    }

    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 26px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText('TON CODE D\'INVITATION PERSONNEL :', W / 2, 1396);

    ctx.fillStyle = '#FACC15';
    ctx.font = '900 50px monospace';
    ctx.fillText(member.refCode, W / 2, 1456);

    ctx.fillStyle = '#CBD5E1';
    ctx.font = '600 24px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText(vipPass
      ? 'Montre ce Pass a l\'equipe Bakko dans les rues de Lome.'
      : 'Fais scanner ce code pour inviter tes amis.', W / 2, 1515);

    try {
      const dataUrl = canvas.toDataURL('image/png');
      const link = document.createElement('a');
      link.download = (vipPass ? 'BAKKO-Pass-VIP-' : 'BAKKO-Carte-') + member.memberNumber + '.png';
      link.href = dataUrl;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      showActionToast(vipPass ? 'Ton Pass VIP PNG est téléchargé.' : 'Ta carte de membre est téléchargée.');
    } catch (err) {
      showActionToast(vipPass
        ? 'Fais une capture d\'écran de ton Pass VIP pour le garder.'
        : 'Fais une capture d\'écran de ta carte pour la garder.');
    }
  };

  /* -------------------------------------------------------------------
   * 9. COPIE CODE & LIEN PARRAINAGE, RÉINITIALISATION, MODALES, MENU MOBILE
   * ------------------------------------------------------------------- */
  async function copyTextWithFallback(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch (e) {}
    }
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      ta.setSelectionRange(0, 99999);
      const ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) {
      return false;
    }
  }

  window.copyReferralCode = async function () {
    track('referral_code_copied');
    const codeEl = document.getElementById('vip-card-refcode');
    const btn = document.getElementById('copy-code-btn');
    const label = document.getElementById('copy-code-label');
    if (!codeEl || !btn || !label) return;

    const code = codeEl.textContent.trim();
    const copied = await copyTextWithFallback(code);
    if (copied) {
      label.textContent = 'Copié';
      btn.classList.add('bg-bakko-green');
      btn.classList.remove('bg-white');
      showActionToast('Code parrain ' + code + ' copié.');
      setTimeout(function () {
        label.textContent = 'Copier le code';
        btn.classList.remove('bg-bakko-green');
        btn.classList.add('bg-white');
      }, 2200);
    } else {
      showActionToast('Sélectionne et copie ton code : ' + code);
    }
  };

  window.copyReferralLink = async function () {
    track('referral_link_copied');
    const input = document.getElementById('personal-ref-link');
    const btn = document.getElementById('copy-ref-btn');
    const label = document.getElementById('copy-ref-label');
    if (!input || !btn || !label) return;

    const copied = await copyTextWithFallback(input.value);
    if (copied) {
      label.textContent = 'Copié';
      btn.classList.add('bg-bakko-green', 'text-bakko-dark');
      btn.classList.remove('bg-bakko-dark', 'text-white');
      showActionToast('Lien de parrainage copié.');
      setTimeout(function () {
        label.textContent = 'Copier';
        btn.classList.remove('bg-bakko-green', 'text-bakko-dark');
        btn.classList.add('bg-bakko-dark', 'text-white');
      }, 2200);
    } else {
      showActionToast('Sélectionne et copie ton lien personnel ci-dessus.');
    }
  };

  window.resetRegistrationDemo = function () {
    safeRemoveItem(STORAGE_KEYS.USER);
    document.getElementById('vip-dashboard').classList.add('hidden');
    document.getElementById('signup-card').classList.remove('hidden');
    document.getElementById('waitlist-form').reset();
    showActionToast('Prêt pour une nouvelle inscription.');
  };

  window.showActionToast = function (message) {
    const el = document.getElementById('action-toast');
    document.getElementById('action-toast-msg').textContent = message;
    el.classList.remove('hidden');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      el.classList.add('hidden');
    }, 3600);
  };

  window.toggleFaq = function (button) {
    const item = button.closest('.faq-item');
    const wasOpen = item.classList.contains('open');
    document.querySelectorAll('#faq-accordion .faq-item').forEach(function (el) {
      el.classList.remove('open');
    });
    if (!wasOpen) item.classList.add('open');
  };

  window.toggleMobileMenu = function () {
    const menu = document.getElementById('mobile-menu');
    const btn = document.getElementById('mobile-menu-btn');
    if (!menu || !btn) return;
    const isHidden = menu.classList.toggle('hidden');
    btn.setAttribute('aria-expanded', String(!isHidden));
  };

  window.closeMobileMenu = function () {
    const menu = document.getElementById('mobile-menu');
    const btn = document.getElementById('mobile-menu-btn');
    if (menu) menu.classList.add('hidden');
    if (btn) btn.setAttribute('aria-expanded', 'false');
  };

  window.openModal = function (id) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  };

  window.closeModal = function (id) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.classList.add('hidden');
    document.body.style.overflow = '';
  };

  ['privacy-modal', 'terms-modal', 'legal-modal', 'merchant-modal'].forEach(function (id) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeModal(id);
    });
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      ['privacy-modal', 'terms-modal', 'legal-modal', 'merchant-modal'].forEach(closeModal);
      closeMobileMenu();
    }
  });

  /* -------------------------------------------------------------------
   * 10. FORMULAIRE DE PRÉ-INSCRIPTION COMMERÇANTS
   * ------------------------------------------------------------------- */
  async function submitMerchantLead(payload) {
    if (GOOGLE_SCRIPT_URL) {
      const res = await fetch(GOOGLE_SCRIPT_URL, {
        method: 'POST',
        redirect: 'follow',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify({ action: 'merchant', ...payload })
      });
      return res.json();
    }

    if (isHttpOrigin()) {
      try {
        const res = await fetch('/api/merchant', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        if (res.status !== 404 && res.status !== 405) {
          return res.json();
        }
      } catch (e) {}
    }

    return { ok: true, merchant: payload };
  }

  document.getElementById('merchant-form').addEventListener('submit', async function (e) {
    e.preventDefault();
    const err = document.getElementById('merchant-error');
    err.classList.add('hidden');

    const bizName = document.getElementById('m-name').value.trim();
    const category = document.getElementById('m-category').value;
    const zone = document.getElementById('m-zone').value;
    const phone = document.getElementById('m-phone').value.replace(/\D/g, '');
    const consent = document.getElementById('m-consent').checked;

    if (bizName.length < 2 || !category || !zone) {
      err.textContent = 'Merci de renseigner le nom, la catégorie et le quartier de votre commerce.';
      err.classList.remove('hidden');
      return;
    }
    if (phone.length !== 8) {
      err.textContent = 'Merci d\'indiquer un numéro WhatsApp togolais valide à 8 chiffres.';
      err.classList.remove('hidden');
      return;
    }
    if (!consent) {
      err.textContent = 'Merci de confirmer votre accord pour être recontacté sur WhatsApp.';
      err.classList.remove('hidden');
      return;
    }

    const submitBtn = document.getElementById('submit-merchant-btn');
    submitBtn.disabled = true;
    submitBtn.textContent = 'Enregistrement...';

    try {
      const res = await submitMerchantLead({
        bizName: bizName,
        category: category,
        zone: zone,
        phone: '+228 ' + phone.replace(/(\d{2})(?=\d)/g, '$1 ').trim(),
        // anti-robot : champ piège + temps de remplissage
        website: (document.getElementById('m-website') || {}).value || '',
        fillMs: Date.now() - PAGE_OPENED_AT
      });

      if (!res || !res.ok) {
        err.textContent = (res && res.error) || 'Erreur lors de l\'enregistrement.';
        err.classList.remove('hidden');
        return;
      }

      track('merchant_lead_success', { category: category, zone: zone });

      safeSetItem(STORAGE_KEYS.MERCHANT, JSON.stringify({
        bizName: bizName,
        category: category,
        zone: zone,
        phone: '+228 ' + phone,
        createdAt: new Date().toISOString()
      }));

      document.getElementById('m-success-biz').textContent = bizName;
      document.getElementById('merchant-form').classList.add('hidden');
      document.getElementById('merchant-success').classList.remove('hidden');
      showActionToast('Demande commerce partenaire enregistrée.');
    } catch (ex) {
      err.textContent = 'Impossible de joindre le serveur.';
      err.classList.remove('hidden');
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = 'Demander mon pack partenaire gratuit';
    }
  });

  /* -------------------------------------------------------------------
   * 11. INITIALISATION
   * ------------------------------------------------------------------- */
  renderTopReferrers();
  initReferralParam();
  attachPhoneFormatter('whatsapp');

  const waShareBtn = document.getElementById('whatsapp-share-btn');
  if (waShareBtn) waShareBtn.addEventListener('click', function () { track('whatsapp_share_click'); });
  attachPhoneFormatter('m-phone');
  startLiveSync();

  const savedUser = safeGetItem(STORAGE_KEYS.USER);
  if (savedUser) {
    try {
      const parsedUser = JSON.parse(savedUser);
      if (parsedUser && parsedUser.firstName && parsedUser.refCode) {
        showVipDashboard(parsedUser);
      }
    } catch (e) {}
  }
})();


