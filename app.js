(function () {
  'use strict';

  const cfg = window.BAKKO_CONFIG || {};
  const TOTAL_FOUNDER_SPOTS = Number(cfg.TOTAL_SPOTS) || 500;
  const GOOGLE_SCRIPT_URL = (cfg.GOOGLE_SCRIPT_URL || '').trim();
  const POLL_INTERVAL_MS = Number(cfg.POLL_INTERVAL_MS) || 15000;
  // Le compteur public ne s'affiche qu'à partir d'un vrai volume d'inscrits.
  const SHOW_COUNTER_FROM = Number.isFinite(Number(cfg.SHOW_COUNTER_FROM)) ? Number(cfg.SHOW_COUNTER_FROM) : 50;
  const SITE_URL = (cfg.SITE_URL || 'https://sitebakko.vercel.app/').trim();
  const PAGE_LOADED_AT = Date.now();

  const STORAGE_KEYS = {
    USER: 'bakko_vip_member_v2', // inchangée : les inscrits existants retrouvent leur Pass
    STATS: 'bakko_waitlist_stats_v3',
    MERCHANT: 'bakko_merchant_lead_v2'
  };

  // Aucune valeur fictive : tant que le serveur n'a pas répondu, on n'affiche aucun chiffre.
  const DEFAULT_STATS = {
    totalSpots: TOTAL_FOUNDER_SPOTS,
    claimed: 0,
    remaining: TOTAL_FOUNDER_SPOTS,
    topReferrers: []
  };

  // Seuls les TOTAL_FOUNDER_SPOTS premiers inscrits sont Fondateurs (bonus +500 FCFA).
  function isFounder(member) {
    return Number(member && member.memberNumber) <= TOTAL_FOUNDER_SPOTS;
  }

  // Numéro de membre affiché : 7 -> "#0007"
  function memberTag(member) {
    return '#' + String(member.memberNumber).padStart(4, '0');
  }

  // Petits utilitaires DOM (ignorent silencieusement un élément absent)
  function setText(id, val) {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
  }
  function toggleVisible(id, visible) {
    const el = document.getElementById(id);
    if (el) el.classList.toggle('hidden', !visible);
  }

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
        if (parsed && typeof parsed.claimed === 'number' && Array.isArray(parsed.topReferrers)) {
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
    const total = incoming.totalSpots || TOTAL_FOUNDER_SPOTS;
    const claimed = Math.min(total, Math.max(0, incoming.claimed));
    stats = {
      totalSpots: total,
      claimed: claimed,
      remaining: Math.max(0, total - claimed),
      topReferrers: Array.isArray(incoming.topReferrers) ? incoming.topReferrers : []
    };
    saveLocalStats();
    renderStatsAndZones();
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
   * 3. RENDU COMPTEURS & TOP PARRAINS (ICÔNES SVG UNIQUEMENT)
   * ------------------------------------------------------------------- */
  function renderStatsAndZones() {
    const total = stats.totalSpots || TOTAL_FOUNDER_SPOTS;
    const claimed = Math.min(total, Math.max(0, stats.claimed));
    const remaining = Math.max(0, total - claimed);
    const pct = ((claimed / total) * 100).toFixed(1);
    const full = remaining <= 0;
    // Jauge affichée seulement s'il y a un vrai volume, et masquée une fois complet
    // (on affiche « les inscriptions continuent » plutôt que « 500 / 500 »).
    const showCounter = claimed >= SHOW_COUNTER_FROM && !full;
    const fr = function (n) { return n.toLocaleString('fr-FR'); };

    setText('nav-spots-label', full
      ? 'Les inscriptions continuent'
      : (showCounter ? fr(claimed) + ' / ' + fr(total) + ' places' : fr(total) + ' places'));
    setText('hook-spots-label', full
      ? 'Les inscriptions continuent'
      : (showCounter
        ? 'Déjà ' + fr(claimed) + ' / ' + fr(total) + ' places prises'
        : fr(total) + ' places Membre Fondateur'));
    setText('hero-cta-label', full
      ? 'M\'inscrire gratuitement'
      : 'Réserver ma place gratuite (+500 F offerts)');

    setText('gauge-title', full ? 'Les inscriptions continuent' : fr(total) + ' Pass VIP disponibles');
    toggleVisible('live-gauge', showCounter);
    toggleVisible('gauge-placeholder', !showCounter && !full);
    toggleVisible('gauge-full', full);

    // Une fois les places Fondateur prises, on ne promet plus le bonus aux nouveaux inscrits.
    toggleVisible('perk-bonus', !full);
    toggleVisible('signup-bonus-badge', !full);
    setText('signup-title', full ? 'Inscris-toi gratuitement' : 'Réserve ton Pass VIP Gratuit');
    setText('perk-bonus-title', full ? 'Bonus Fondateur : places complètes' : '+500 FCFA offerts au lancement');
    setText('perk-bonus-text', full
      ? 'Les ' + fr(total) + ' premiers inscrits ont reçu +500 FCFA. Tu profites quand même du cashback chez tous les partenaires dès le lancement.'
      : 'Verrouillés sur ton compte Membre Fondateur et débloqués dès ton premier achat validé chez un partenaire à Lomé.');
    setText('hero-claimed', fr(claimed));
    setText('hero-total', fr(total));
    setText('hero-remaining', fr(remaining));
    setText('hero-percent', pct);

    const bar = document.getElementById('hero-progress-bar');
    if (bar) bar.style.width = pct + '%';

    // Les inscriptions restent ouvertes après les places Fondateur, mais sans bonus.
    const submitLabel = document.getElementById('submit-vip-label');
    const submitBtn = document.getElementById('submit-vip-btn');
    if (submitBtn && submitLabel && !submitBtn.dataset.loading) {
      submitLabel.textContent = submitIdleLabel();
    }
  }

  function submitIdleLabel() {
    const total = stats.totalSpots || TOTAL_FOUNDER_SPOTS;
    return Math.max(0, stats.claimed) >= total
      ? 'M\'inscrire (places Fondateur complètes, sans bonus)'
      : 'Réserver mon Pass VIP Gratuit';
  }

  function renderTopReferrers() {
    const container = document.getElementById('top-referrers-list');
    if (!container) return;
    const list = Array.isArray(stats.topReferrers) ? stats.topReferrers : [];

    if (!list.length) {
      container.innerHTML =
        '<p class="text-xs text-slate-500 bg-slate-50 border border-slate-200/70 rounded-xl px-3 py-2.5">' +
        'Aucun parrainage pour l\'instant. Partage ton lien : le classement s\'affiche dès les premières inscriptions.' +
        '</p>';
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
            '<span class="font-bold text-slate-600">' + Number(item.count || 0) + ' inscrits</span>' +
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
      : SITE_URL;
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

  function showVipDashboard(member) {
    document.getElementById('signup-card').classList.add('hidden');
    document.getElementById('vip-dashboard').classList.remove('hidden');

    const numStr = memberTag(member);
    const founder = isFounder(member);
    setText('vip-welcome-name', member.firstName);
    setText('vip-member-number', numStr);
    setText('vip-card-name', member.firstName);
    setText('vip-card-neighborhood', member.neighborhood);
    setText('vip-card-refcode', member.refCode);
    setText('vip-welcome-text', founder ? 'Ta place VIP est bloquée.' : 'Ton inscription est confirmée.');
    setText('vip-welcome-sub', founder
      ? 'Télécharge ton Pass ci-dessous et garde-le dans ta galerie pour nos tournages à Lomé.'
      : 'Les ' + TOTAL_FOUNDER_SPOTS + ' places Fondateur (avec bonus +500 FCFA) sont complètes, mais tu as bien ton accès au lancement. Télécharge ton Pass ci-dessous.');
    setText('vip-card-tier', founder ? 'Membre Fondateur • Lomé' : 'Membre • Lomé');
    setText('vip-card-footer', founder ? TOTAL_FOUNDER_SPOTS + ' Premiers Fondateurs' : 'Accès au lancement');
    toggleVisible('vip-bonus-badge', founder);

    const personalLink = getPersonalReferralLink(member.refCode);
    document.getElementById('personal-ref-link').value = personalLink;

    const waMessage = founder
      ? 'Salut ! Je viens de bloquer mon Pass VIP Membre Fondateur ' + numStr +
        ' sur BAKKO, la nouvelle appli a Lome qui te rembourse une partie de tes achats (convertible en forfaits internet et appel des 200 F, ou retrait Mixx/Flooz des 10 000 F).\n\n' +
        'Inscris-toi en 15 sec avec mon lien pour recevoir +500 FCFA offerts au lancement avant la cloture des places Fondateur :\n' +
        personalLink
      : 'Salut ! Je viens de m\'inscrire sur BAKKO, la nouvelle appli a Lome qui te rembourse une partie de tes achats (convertible en forfaits internet et appel des 200 F, ou retrait Mixx/Flooz des 10 000 F).\n\n' +
        'Inscris-toi en 15 sec avec mon lien pour etre pret au lancement :\n' +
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
    if (isLoading) {
      btn.dataset.loading = '1';
      btn.disabled = true;
      btn.classList.add('opacity-80');
      label.textContent = 'Enregistrement en cours...';
    } else {
      delete btn.dataset.loading;
      btn.disabled = false;
      btn.classList.remove('opacity-80');
      label.textContent = submitIdleLabel();
    }
  }

  async function parseJsonResponse(res) {
    try {
      return await res.json();
    } catch (e) {
      throw new Error('invalid_response');
    }
  }

  // Envoie l'inscription au vrai backend. Aucun repli local : si l'envoi échoue,
  // l'utilisateur voit une erreur et réessaie (rien n'est affiché comme réussi).
  async function postToBackend(action, payload, localPath) {
    if (GOOGLE_SCRIPT_URL) {
      const res = await fetch(GOOGLE_SCRIPT_URL, {
        method: 'POST',
        redirect: 'follow',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify({ action: action, ...payload })
      });
      return parseJsonResponse(res);
    }
    if (isHttpOrigin()) {
      const res = await fetch(localPath, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      return parseJsonResponse(res);
    }
    throw new Error('no_backend');
  }

  function antiBotFields(honeypotId) {
    const hp = document.getElementById(honeypotId);
    return { website: hp ? hp.value : '', elapsedMs: Date.now() - PAGE_LOADED_AT };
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
      const result = await postToBackend('vip', {
        firstName: firstName,
        phone: rawPhone,
        neighborhood: neighborhood,
        referredBy: referredBy || null,
        ...antiBotFields('vip-website')
      }, '/api/register');

      if (!result || !result.ok) {
        if (result && result.stats) applyStatsPayload(result.stats);
        showFormError((result && result.error) || 'Une erreur est survenue lors de l\'inscription.');
        return;
      }

      if (result.stats) {
        applyStatsPayload(result.stats);
      }

      const member = result.member;
      safeSetItem(STORAGE_KEYS.USER, JSON.stringify(member));
      showVipDashboard(member);

      if (result.alreadyRegistered) {
        showActionToast('Numéro déjà inscrit : ton Pass VIP ' + memberTag(member) + ' a été restauré.');
      } else {
        triggerConfetti();
        showActionToast(isFounder(member)
          ? 'Place ' + memberTag(member) + ' réservée. +500 FCFA à débloquer au lancement.'
          : 'Inscription ' + memberTag(member) + ' confirmée. Places Fondateur complètes : pas de bonus.');
      }

      document.getElementById('pass-vip-section').scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (err) {
      showFormError('Ton inscription n\'a pas pu être enregistrée. Vérifie ta connexion internet et réessaie dans un instant.');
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
    ctx.fillText(isFounder(member) ? 'PASS VIP MEMBRE FONDATEUR' : 'PASS MEMBRE BAKKO', 182, 353);

    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 28px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText('NUMERO OFFICIEL DE MEMBRE', 124, 456);

    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 138px Outfit, Arial, sans-serif';
    ctx.fillText(memberTag(member), 118, 588);

    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 26px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText('TITULAIRE DU PASS', 124, 675);

    ctx.fillStyle = '#FFFFFF';
    ctx.font = '800 58px Outfit, Arial, sans-serif';
    ctx.fillText(member.firstName, 124, 742);

    ctx.fillStyle = '#6EE7B7';
    ctx.font = '700 32px "Plus Jakarta Sans", Arial, sans-serif';
    ctx.fillText('Quartier : ' + member.neighborhood + ' — Lome', 124, 798);

    roundRect(120, 860, W - 240, 108, 28);
    ctx.fillStyle = '#FACC15';
    ctx.fill();

    ctx.fillStyle = '#0F172A';
    ctx.textAlign = 'center';
    ctx.font = '900 38px Outfit, Arial, sans-serif';
    ctx.fillText(isFounder(member) ? 'BONUS VERROUILLE : +500 FCFA' : 'ACCES AU LANCEMENT', W / 2, 927);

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
    ctx.fillText('Montre ce Pass a l\'equipe Bakko dans les rues de Lome.', W / 2, 1515);

    try {
      const dataUrl = canvas.toDataURL('image/png');
      const link = document.createElement('a');
      link.download = 'BAKKO-Pass-VIP-' + member.memberNumber + '.png';
      link.href = dataUrl;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      showActionToast('Ton Pass VIP PNG est téléchargé.');
    } catch (err) {
      showActionToast('Fais une capture d\'écran de ton Pass VIP pour le garder.');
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
  const merchantForm = document.getElementById('merchant-form');
  const merchantSteps = Array.from(merchantForm.querySelectorAll('[data-mstep]'));
  const merchantSubmitBtn = document.getElementById('submit-merchant-btn');
  let merchantStep = 0;
  let merchantSending = false;

  // Réponses qui arrêtent le parcours : on explique pourquoi et rien n'est envoyé.
  const MERCHANT_STOPS = {
    'm-role': {
      employe: ['Parlez-en d\'abord à votre patron', 'Devenir partenaire engage le commerce à verser une commission. C\'est donc au propriétaire ou au gérant de faire la demande. Envoyez-lui le lien du site.'],
      aucun: ['Cette partie est réservée aux commerçants', 'Pour gagner du cashback sur vos achats, inscrivez-vous comme client. C\'est gratuit.']
    },
    'm-place': {
      pasouvert: ['Revenez dès votre ouverture', 'Pour le lancement, nous choisissons des commerces qui reçoivent déjà des clients. Votre demande sera la bienvenue une fois le commerce ouvert.']
    },
    'm-fee': {
      non: ['Bakko ne va pas vous convenir pour l\'instant', 'C\'est la commission qui paie le cashback de vos clients. Sans elle, le partenariat ne peut pas fonctionner. Vous pouvez revenir et choisir un pourcentage plus bas.']
    }
  };

  function merchantValue(id) {
    const el = document.getElementById(id);
    if (el) return el.value.trim();
    const checked = merchantForm.querySelector('input[name="' + id + '"]:checked');
    return checked ? checked.value : '';
  }

  // Part gardée par Bakko, en points : à 10 % de commission, le client récupère 6 %.
  const BAKKO_MARGIN = 4;

  function renderMerchantSim() {
    const rate = Number(merchantValue('m-rate'));
    const basket = Number(merchantValue('m-basket'));
    const visits = Number(merchantValue('m-visits'));
    const money = function (n) { return Math.round(n).toLocaleString('fr-FR') + ' F'; };
    const set = function (id, text) { document.getElementById(id).textContent = text; };
    const sales = basket * visits;
    const fee = sales * rate / 100;
    set('m-rate-out', rate + ' %');
    set('m-basket-out', money(basket));
    set('m-visits-out', String(visits));
    set('sim-basket', money(basket));
    set('sim-cashback', money(basket * (rate - BAKKO_MARGIN) / 100));
    set('sim-keep', money(basket * (100 - rate) / 100));
    set('sim-sales', money(sales));
    set('sim-fee', money(fee));
    set('sim-net', money(sales - fee));
    if (merchantStep === 2) merchantSubmitBtn.textContent = 'Je propose ' + rate + ' %';
  }

  function showMerchantError(msg, focusId) {
    const err = document.getElementById('merchant-error');
    err.textContent = msg;
    err.classList.remove('hidden');
    err.scrollIntoView({ block: 'nearest' });
    const el = focusId && document.getElementById(focusId);
    if (el) el.focus();
  }

  function showMerchantStep(index) {
    // Sans boutique, la vente passe forcément par l'appli : on le remplit d'avance.
    if (index === 3 && merchantValue('m-place') === 'En ligne / livraison' && !merchantValue('m-channel')) {
      document.getElementById('m-channel').value = 'En ligne';
    }
    merchantStep = index;
    merchantSteps.forEach(function (el, i) { el.classList.toggle('hidden', i !== index); });
    merchantForm.classList.remove('hidden');
    document.getElementById('merchant-stop').classList.add('hidden');
    document.getElementById('merchant-error').classList.add('hidden');
    document.getElementById('merchant-back').classList.toggle('hidden', index === 0);
    document.getElementById('merchant-progress').textContent = 'Étape ' + (index + 1) + ' sur ' + merchantSteps.length;
    document.getElementById('merchant-bar').style.width = ((index + 1) / merchantSteps.length * 100) + '%';
    merchantSubmitBtn.textContent = index === 0 ? 'Je veux des clients Bakko'
      : (index === merchantSteps.length - 1 ? 'Envoyer ma demande' : 'Continuer');
    renderMerchantSim();
    document.getElementById('merchant-scroll').scrollTop = 0;
    merchantSteps[index].querySelector('h4').focus({ preventScroll: true });
  }

  function showMerchantStop(stop) {
    merchantForm.classList.add('hidden');
    document.getElementById('merchant-stop').classList.remove('hidden');
    document.getElementById('merchant-stop-title').textContent = stop[0];
    document.getElementById('merchant-stop-text').textContent = stop[1];
    document.getElementById('merchant-scroll').scrollTop = 0;
    document.getElementById('merchant-stop-title').focus({ preventScroll: true });
  }

  // Vérifie l'étape affichée. Renvoie true si on peut avancer.
  function checkMerchantStep() {
    const groups = [[], ['m-role', 'm-place'], ['m-quiz'], [], []][merchantStep];
    for (const name of groups) {
      const stop = (MERCHANT_STOPS[name] || {})[merchantValue(name)];
      if (stop) { showMerchantStop(stop); return false; }
    }
    if (groups.some(function (name) { return !merchantValue(name); })) {
      showMerchantError(merchantStep === 2 ? 'Répondez à la question pour continuer.' : 'Répondez aux deux questions pour continuer.');
      return false;
    }
    if (merchantStep === 2 && merchantValue('m-quiz') !== 'achat') {
      showMerchantError('Pas tout à fait. Bakko ne prend pas d\'abonnement et ne vous paie pas : vous versez une commission seulement quand un client Bakko achète chez vous. Corrigez votre réponse pour continuer.');
      return false;
    }
    if (merchantStep === 3) {
      const required = [
        ['m-name', 'Indiquez le nom de votre commerce.', 2],
        ['m-category', 'Choisissez une catégorie.', 1],
        ['m-zone', 'Choisissez votre quartier.', 1],
        ['m-channel', 'Choisissez comment vous voulez vendre avec Bakko.', 1],
        ['m-landmark', 'Indiquez un repère pour qu\'on puisse vous trouver.', 5],
        ['m-age', 'Indiquez depuis quand le commerce est ouvert.', 1],
        ['m-clients', 'Indiquez combien de clients vous recevez par jour.', 1]
      ];
      for (const field of required) {
        if (merchantValue(field[0]).length < field[2]) { showMerchantError(field[1], field[0]); return false; }
      }
    }
    if (merchantStep === 4) {
      if (merchantValue('m-owner').length < 3) { showMerchantError('Indiquez votre nom et votre prénom.', 'm-owner'); return false; }
      if (merchantValue('m-phone').replace(/\D/g, '').length !== 8) { showMerchantError('Indiquez un numéro WhatsApp togolais à 8 chiffres.', 'm-phone'); return false; }
      if (!merchantValue('m-goal')) { showMerchantError('Choisissez ce que vous attendez de Bakko.', 'm-goal'); return false; }
      if (!document.getElementById('m-visit').checked) { showMerchantError('Nous rencontrons chaque commerçant avant de l\'accepter. Cochez la case pour la rencontre.', 'm-visit'); return false; }
      if (!document.getElementById('m-consent').checked) { showMerchantError('Cochez la case pour qu\'on puisse vous contacter.', 'm-consent'); return false; }
    }
    return true;
  }

  window.goToClientSignup = function () {
    closeModal('merchant-modal');
    showMerchantStep(0);
    document.getElementById('pass-vip-section').scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  document.getElementById('merchant-back').addEventListener('click', function () {
    if (merchantStep > 0 && !merchantSending) showMerchantStep(merchantStep - 1);
  });
  document.getElementById('merchant-no-fee').addEventListener('click', function () {
    showMerchantStop(MERCHANT_STOPS['m-fee'].non);
  });
  ['m-rate', 'm-basket', 'm-visits'].forEach(function (id) {
    document.getElementById(id).addEventListener('input', renderMerchantSim);
  });
  renderMerchantSim();
  document.getElementById('merchant-stop-back').addEventListener('click', function () {
    showMerchantStep(merchantStep);
  });

  merchantForm.addEventListener('submit', async function (e) {
    e.preventDefault();
    if (merchantSending) return;
    document.getElementById('merchant-error').classList.add('hidden');
    if (!checkMerchantStep()) return;
    if (merchantStep < merchantSteps.length - 1) {
      showMerchantStep(merchantStep + 1);
      return;
    }

    const bizName = merchantValue('m-name');
    const lead = {
      formVersion: 4,
      bizName: bizName,
      category: merchantValue('m-category'),
      zone: merchantValue('m-zone'),
      phone: '+228 ' + merchantValue('m-phone'),
      ownerName: merchantValue('m-owner'),
      role: merchantValue('m-role'),
      place: merchantValue('m-place'),
      commissionRate: Number(merchantValue('m-rate')),
      averageBasket: Number(merchantValue('m-basket')),
      channel: merchantValue('m-channel'),
      landmark: merchantValue('m-landmark'),
      openSince: merchantValue('m-age'),
      clientsPerDay: merchantValue('m-clients'),
      goal: merchantValue('m-goal'),
      visitOk: true
    };

    merchantSending = true;
    merchantSubmitBtn.disabled = true;
    merchantSubmitBtn.textContent = 'Envoi...';
    try {
      const res = await postToBackend('merchant', { ...lead, ...antiBotFields('m-website') }, '/api/merchant');
      if (!res || !res.ok) {
        showMerchantError((res && res.error) || 'Votre demande n\'a pas pu être enregistrée. Réessayez.');
        return;
      }
      safeSetItem(STORAGE_KEYS.MERCHANT, JSON.stringify({ ...lead, createdAt: new Date().toISOString() }));
      document.getElementById('m-success-biz').textContent = bizName;
      document.getElementById('m-success-rate').textContent = lead.commissionRate + ' %';
      document.getElementById('merchant-progress').textContent = 'Demande envoyée';
      triggerConfetti();
      merchantForm.classList.add('hidden');
      document.getElementById('merchant-success').classList.remove('hidden');
    } catch (ex) {
      showMerchantError('Votre demande n\'a pas pu être enregistrée. Vérifiez votre connexion et réessayez.');
    } finally {
      merchantSending = false;
      merchantSubmitBtn.disabled = false;
      merchantSubmitBtn.textContent = 'Envoyer ma demande';
    }
  });

  /* -------------------------------------------------------------------
   * 11. INITIALISATION
   * ------------------------------------------------------------------- */
  renderStatsAndZones();
  renderTopReferrers();
  initReferralParam();
  attachPhoneFormatter('whatsapp');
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

