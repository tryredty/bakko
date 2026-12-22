/**
 * Page « Inscrire mon commerce » : une question par écran, en mots simples.
 * Les profils non éligibles sont arrêtés avec une explication, et rien n'est envoyé.
 */
(function () {
  'use strict';

  const SCRIPT_URL = ((window.BAKKO_CONFIG || {}).GOOGLE_SCRIPT_URL || '').trim();
  const PAGE_LOADED_AT = Date.now();
  const DRAFT_KEY = 'bakko_merchant_draft_v1';
  // Part gardée par Bakko, en points : à 10 %, le client récupère 6 %.
  const BAKKO_MARGIN = 4;
  const MIN_RATE = 6;
  const MAX_RATE = 20;
  const SHARE_TEXT = 'Vous vendez à Lomé, en boutique ou en ligne ? Inscrivez votre commerce sur Bakko : https://www.bakko.win/commercant';

  const $ = function (id) { return document.getElementById(id); };
  const money = function (n) { return Math.round(n).toLocaleString('fr-FR') + ' F'; };
  const esc = function (s) {
    return String(s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; });
  };

  const ICONS = {
    users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6M22 11h-6"/>',
    repeat: '<path d="m17 2 4 4-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14"/><path d="m7 22-4-4 4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/>',
    megaphone: '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    shop: '<path d="M3 9 5 3h14l2 6"/><path d="M3 9a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0"/><path d="M5 12v9h14v-9"/><path d="M10 21v-5h4v5"/>',
    key: '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/>',
    person: '<circle cx="12" cy="7" r="4"/><path d="M5 21v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2"/>',
    no: '<circle cx="12" cy="12" r="10"/><path d="m4.9 4.9 14.2 14.2"/>',
    stand: '<path d="M12 2v20"/><path d="M2 10a10 8 0 0 1 20 0Z"/><path d="M6 17h12"/>',
    phone: '<rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/>',
    truck: '<path d="M14 18V6H2v12h2"/><path d="M14 9h4l4 4v5h-2"/><path d="M10 18h4"/><circle cx="7" cy="18" r="2.2"/><circle cx="17" cy="18" r="2.2"/>',
    clock: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    food: '<path d="M3 2v7a3 3 0 0 0 6 0V2"/><path d="M6 2v20"/><path d="M21 15V2a5 5 0 0 0-5 5v6a2 2 0 0 0 2 2h3Zm0 0v7"/>',
    scissors: '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9"/><path d="M14.5 14.5 20 20"/><path d="M8.1 8.1 12 12"/>',
    shirt: '<path d="M20.4 3.5 16 2a4 4 0 0 1-8 0L3.6 3.5a2 2 0 0 0-1.3 2.2l.6 3.5a1 1 0 0 0 1 .8H6v10a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V10h2.2a1 1 0 0 0 1-.8l.6-3.5a2 2 0 0 0-1.4-2.2Z"/>',
    basket: '<path d="m15 11-1 9M19 11l-4-7M2 11h20M9 11l1 9M5 11l4-7"/><path d="m3.5 11 1.6 7.4a2 2 0 0 0 2 1.6h9.8a2 2 0 0 0 2-1.6L20.5 11"/>',
    ball: '<path d="m12 2 3 6.5 7 .9-5.1 4.9 1.3 7L12 17.8 5.8 21.3l1.3-7L2 9.4l7-.9Z"/>',
    dots: '<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/>',
    check: '<path d="M20 6 9 17l-5-5"/>'
  };
  function icon(name, cls) {
    return '<svg class="' + (cls || 'w-6 h-6') + '" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true">' + ICONS[name] + '</svg>';
  }

  const ZONES = ['Campus UL', 'Tokoin', 'Hédzranawoé', 'Agoè Assiyéyé / Cacavéli', 'Adidogomé', 'Avedji', 'Vakpossito', 'Bè / Dékon', 'Baguida / Avépozo', 'Nyékonakpoè / Kodjoviakopé', 'Autre quartier de Lomé'];

  let answers = { where: [], rate: 10 };
  let index = -1; // -1 = accueil
  let mode = 'intro'; // intro | question | stop | done
  let sending = false;
  let advanceTimer = null;

  const sellsOnSite = function () { return answers.where.indexOf('shop') >= 0 || answers.where.indexOf('stand') >= 0; };
  const sellsOnline = function () { return answers.where.indexOf('online') >= 0 || answers.where.indexOf('delivery') >= 0; };

  // type choice : on touche une réponse et on passe tout seul à la suite.
  const QUESTIONS = [
    { id: 'goal', type: 'choice', title: 'Qu\'est-ce que vous voulez pour votre commerce ?', help: 'Touchez la réponse la plus importante pour vous.', options: [
      { v: 'Avoir de nouveaux clients', t: 'Avoir de nouveaux clients', i: 'users' },
      { v: 'Faire revenir mes clients', t: 'Faire revenir mes clients', i: 'repeat' },
      { v: 'Me faire connaître', t: 'Me faire connaître à Lomé', i: 'megaphone' }
    ] },
    { id: 'role', type: 'choice', title: 'C\'est votre commerce ?', options: [
      { v: 'Propriétaire', t: 'Oui, c\'est mon commerce', i: 'key' },
      { v: 'Gérant décideur', t: 'Je le gère et je peux décider', i: 'shop' },
      { v: 'employe', t: 'J\'y travaille, le patron décide', i: 'person' },
      { v: 'aucun', t: 'Je n\'ai pas de commerce', i: 'no' }
    ] },
    { id: 'where', type: 'multi', title: 'Où est-ce que vous vendez ?', help: 'Vous pouvez toucher plusieurs réponses. Par exemple : boutique et en ligne.', options: [
      { v: 'shop', t: 'Dans une boutique ou un local', s: 'Magasin, restaurant, salon, maquis', i: 'shop' },
      { v: 'stand', t: 'À un stand ou une table', s: 'Toujours au même endroit', i: 'stand' },
      { v: 'online', t: 'En ligne', s: 'WhatsApp, TikTok, Facebook, Instagram', i: 'phone' },
      { v: 'delivery', t: 'En livraison', s: 'J\'envoie les commandes aux clients', i: 'truck' },
      { v: 'notyet', t: 'Je n\'ai pas encore commencé à vendre', i: 'clock', alone: true }
    ] },
    { id: 'category', type: 'choice', grid: true, title: 'Vous vendez quoi ?', options: [
      { v: 'Fast-Food / Maquis', t: 'À manger, à boire', i: 'food' },
      { v: 'Barbershop / Beauté', t: 'Coiffure, beauté', i: 'scissors' },
      { v: 'Mode / Sneakers', t: 'Habits, chaussures', i: 'shirt' },
      { v: 'Tech / Accessoires', t: 'Téléphones, accessoires', i: 'phone' },
      { v: 'Boutique / Alimentation', t: 'Boutique, alimentation', i: 'basket' },
      { v: 'Loisirs / Sport', t: 'Jeux, sport, sorties', i: 'ball' },
      { v: 'Autre', t: 'Autre chose', i: 'dots' }
    ] },
    { id: 'name', type: 'fields', title: 'Comment s\'appelle votre commerce ?', help: 'Écrivez le nom que vos clients connaissent.', fields: [
      { id: 'name', label: 'Nom du commerce', max: 80, min: 2, auto: 'organization', err: 'Écrivez le nom de votre commerce.' }
    ] },
    { id: 'basket', type: 'choice', grid: true, title: function () { return answers.name + ' : un client dépense combien en général ?'; }, help: 'Donnez une idée. Pas besoin d\'être exact.', options: [
      { v: 500, t: '500 F' }, { v: 1000, t: '1 000 F' }, { v: 2000, t: '2 000 F' }, { v: 5000, t: '5 000 F' }, { v: 10000, t: '10 000 F' }, { v: 20000, t: '20 000 F ou plus' }
    ] },
    { id: 'rate', type: 'rate', title: 'Vous voulez donner combien quand un client achète ?', help: 'C\'est vous qui choisissez. Vous donnez seulement quand un client Bakko achète.' },
    { id: 'quiz', type: 'quiz', title: 'Un mois, aucun client Bakko n\'achète chez vous. Vous payez combien ?', options: [
      { v: 'zero', t: 'Rien, 0 F' }, { v: 'abo', t: 'Un abonnement' }, { v: 'nsp', t: 'Je ne sais pas' }
    ] },
    { id: 'clients', type: 'choice', title: 'Vous avez combien de clients par jour ?', help: 'Tous vos clients, sur place et en ligne.', options: [
      { v: 'Moins de 10', t: 'Moins de 10' }, { v: '10 à 30', t: 'Entre 10 et 30' }, { v: '30 à 100', t: 'Entre 30 et 100' }, { v: 'Plus de 100', t: 'Plus de 100' }
    ] },
    { id: 'age', type: 'choice', title: 'Vous vendez depuis combien de temps ?', options: [
      { v: 'Moins de 6 mois', t: 'Moins de 6 mois' }, { v: '6 mois à 2 ans', t: 'Entre 6 mois et 2 ans' }, { v: 'Plus de 2 ans', t: 'Plus de 2 ans' }
    ] },
    { id: 'place', type: 'fields', title: function () { return sellsOnSite() ? 'Où se trouve votre commerce ?' : 'D\'où partent vos commandes ?'; }, help: 'On vient rencontrer chaque commerçant avant de commencer.', fields: [
      { id: 'zone', label: 'Quartier', options: ZONES, min: 1, err: 'Choisissez votre quartier.' },
      { id: 'landmark', label: 'C\'est à côté de quoi ?', ph: 'Ex : en face de la pharmacie', max: 120, min: 5, err: 'Écrivez un endroit connu à côté, pour qu\'on vous trouve.' }
    ] },
    { id: 'contact', type: 'fields', title: 'Dernière question : comment on vous appelle ?', help: 'On vous écrit sur WhatsApp si votre commerce est choisi.', fields: [
      { id: 'owner', label: 'Votre nom et prénom', max: 60, min: 3, auto: 'name', err: 'Écrivez votre nom et votre prénom.' },
      { id: 'phone', label: 'Votre numéro WhatsApp', ph: '90 00 00 00', tel: true, auto: 'tel-national', err: 'Le numéro doit avoir 8 chiffres. Ex : 90 00 00 00.' }
    ], consent: true }
  ];

  const STOPS = {
    employe: { title: 'Envoyez cette page à votre patron', text: 'C\'est le patron qui doit choisir, parce que le commerce donne un pourcentage à Bakko. Envoyez-lui le lien sur WhatsApp : il peut remplir en 2 minutes.', share: 'Envoyer au patron' },
    aucun: { title: 'Cette page est pour les vendeurs', text: 'Vous achetez à Lomé ? Inscrivez-vous comme client : c\'est gratuit et vous récupérez de l\'argent sur vos achats.', client: true },
    notyet: { title: 'Revenez quand vous commencez à vendre', text: 'Pour le moment, on choisit des commerces qui ont déjà des clients. Dès que vous vendez, revenez sur cette page.', client: true },
    fee: { title: 'Alors Bakko n\'est pas pour vous aujourd\'hui', text: 'C\'est ce pourcentage qui permet de rendre de l\'argent à vos clients. Sans lui, Bakko ne peut pas marcher. Vous pouvez revenir en arrière et choisir un petit pourcentage.', client: true }
  };

  /* ---------- Brouillon : on reprend où on était (sans nom ni numéro) ---------- */
  function saveDraft() {
    try {
      const copy = Object.assign({}, answers);
      delete copy.owner; delete copy.phone; delete copy.consent;
      localStorage.setItem(DRAFT_KEY, JSON.stringify({ answers: copy, index: index }));
    } catch (e) {}
  }
  function clearDraft() { try { localStorage.removeItem(DRAFT_KEY); } catch (e) {} }
  function loadDraft() {
    try {
      const d = JSON.parse(localStorage.getItem(DRAFT_KEY));
      if (d && d.answers && Array.isArray(d.answers.where) && d.index > 0 && d.index < QUESTIONS.length) return d;
    } catch (e) {}
    return null;
  }

  /* ---------- Écouter la question (si le téléphone a une voix française) ---------- */
  function frenchVoice() {
    if (!('speechSynthesis' in window)) return null;
    return speechSynthesis.getVoices().find(function (v) { return /^fr/i.test(v.lang); }) || null;
  }
  function stopSpeech() { if ('speechSynthesis' in window) speechSynthesis.cancel(); }
  function refreshListen() {
    const show = !!frenchVoice() && mode !== 'done';
    $('listen-btn').classList.toggle('hidden', !show);
    $('listen-btn').classList.toggle('inline-flex', show);
  }
  $('listen-btn').addEventListener('click', function () {
    stopSpeech();
    const source = mode === 'intro' ? $('intro') : $('quiz');
    const parts = Array.from(source.querySelectorAll('h1, h2, p, li, label, [data-say]'))
      .filter(function (el) { return el.offsetParent && el.id !== 'count' && !el.closest('[aria-hidden="true"]'); })
      .map(function (el) { return el.innerText.replace(/(\d)[\s\u202f\u00a0](?=\d{3})/g, '$1').replace(/ F\b/g, ' francs').replace(/\s+/g, ' ').trim(); });
    const u = new SpeechSynthesisUtterance(parts.filter(Boolean).join('. '));
    u.voice = frenchVoice();
    u.lang = 'fr-FR';
    u.rate = 0.95;
    speechSynthesis.speak(u);
  });
  if ('speechSynthesis' in window) speechSynthesis.addEventListener && speechSynthesis.addEventListener('voiceschanged', refreshListen);

  /* ---------- Affichage ---------- */
  function setNext(label, hint) {
    $('footer-bar').classList.toggle('hidden', !label);
    if (label) $('next-btn').textContent = label;
    $('next-hint').textContent = hint || '';
    $('next-hint').classList.toggle('hidden', !hint);
  }
  function showError(msg) {
    $('error').textContent = msg || '';
    $('error').classList.toggle('hidden', !msg);
    if (msg) $('error').scrollIntoView({ block: 'center' });
  }
  function optionButton(o, selected, grid) {
    const pic = o.i ? '<span class="opt-icon">' + icon(o.i) + '</span>' : '';
    return '<button type="button" data-value="' + esc(o.v) + '" aria-pressed="' + selected + '" class="opt' + (grid ? ' opt-grid' : '') + '">' + pic +
      '<span class="opt-text" data-say>' + esc(o.t) + (o.s ? '<small>' + esc(o.s) + '</small>' : '') + '</span>' +
      '<span class="opt-check">' + icon('check', 'w-4 h-4') + '</span></button>';
  }

  function render() {
    clearTimeout(advanceTimer);
    stopSpeech();
    showError('');
    $('intro').classList.toggle('hidden', mode !== 'intro');
    $('quiz').classList.toggle('hidden', mode === 'intro');
    $('back-btn').classList.toggle('hidden', mode === 'intro' || mode === 'done');
    $('back-btn').classList.toggle('inline-flex', mode !== 'intro' && mode !== 'done');
    $('home-link').classList.toggle('hidden', mode === 'question' || mode === 'stop');
    $('home-link').classList.toggle('flex', mode === 'intro' || mode === 'done');
    $('progress').classList.toggle('hidden', mode === 'intro');
    window.scrollTo(0, 0);
    refreshListen();

    if (mode === 'intro') {
      setNext(loadDraft() ? 'Reprendre où j\'étais' : 'Commencer', QUESTIONS.length + ' petites questions, environ 2 minutes');
      return;
    }
    const q = QUESTIONS[index];
    const pct = Math.round((index + 1) / (QUESTIONS.length + 1) * 100);
    $('progress-bar').style.width = pct + '%';
    $('progress').setAttribute('aria-valuenow', pct);
    $('count').textContent = 'Question ' + (index + 1) + ' sur ' + QUESTIONS.length;
    // espace insécable : le « ? » ne se retrouve jamais seul à la ligne
    $('title').textContent = (typeof q.title === 'function' ? q.title() : q.title).replace(/ ([?!:])/g, '\u00a0$1');
    $('help').textContent = q.help || '';
    $('help').classList.toggle('hidden', !q.help);
    const body = $('body');
    const value = answers[q.id];

    if (q.type === 'choice' || q.type === 'multi' || q.type === 'quiz') {
      body.innerHTML = '<div class="' + (q.grid ? 'grid grid-cols-2 gap-3' : 'space-y-3') + '">' + q.options.map(function (o) {
        return optionButton(o, q.type === 'multi' ? answers.where.indexOf(o.v) >= 0 : value === o.v, q.grid);
      }).join('') + '</div><div id="after"></div>';
      body.querySelectorAll('.opt').forEach(function (btn, i) {
        btn.addEventListener('click', function () { pick(q, q.options[i], btn); });
      });
      if (q.type === 'multi') setNext('Continuer');
      else setNext(value !== undefined ? 'Continuer' : '');
      if (q.type === 'quiz' && value !== undefined) explainQuiz(false);
    } else if (q.type === 'rate') {
      renderRate(body);
    } else {
      renderFields(q, body);
    }
    body.classList.remove('step-in');
    void body.offsetWidth;
    body.classList.add('step-in');
    $('title').focus({ preventScroll: true });
  }

  function pick(q, o, btn) {
    if (navigator.vibrate) { try { navigator.vibrate(12); } catch (e) {} }
    showError('');
    const all = $('body').querySelectorAll('.opt');
    if (q.type === 'multi') {
      const on = answers.where.indexOf(o.v) >= 0;
      if (on) answers.where = answers.where.filter(function (v) { return v !== o.v; });
      else answers.where = o.alone ? [o.v] : answers.where.filter(function (v) { return v !== 'notyet'; }).concat(o.v);
      all.forEach(function (b, i) { b.setAttribute('aria-pressed', String(answers.where.indexOf(q.options[i].v) >= 0)); });
      saveDraft();
      return;
    }
    answers[q.id] = o.v;
    all.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
    saveDraft();
    clearTimeout(advanceTimer);
    if (q.type === 'quiz') { explainQuiz(true); return; }
    advanceTimer = setTimeout(next, 380); // le temps de voir la coche
  }

  function explainQuiz(scroll) {
    const good = answers.quiz === 'zero';
    $('after').innerHTML = '<div class="step-in mt-4 rounded-2xl bg-bakko-greenSoft p-4 text-base font-medium text-slate-700"><strong class="block text-lg font-display text-bakko-dark">' +
      (good ? 'Oui, c\'est ça !' : 'Bonne nouvelle : vous ne payez rien.') + '</strong>' +
      'Il n\'y a pas d\'abonnement. Vous donnez vos ' + answers.rate + ' % seulement quand un client Bakko achète chez vous.</div>';
    setNext(good ? 'Continuer' : 'J\'ai compris');
    if (scroll) $('after').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  function renderRate(body) {
    body.innerHTML =
      '<div class="flex items-center justify-between gap-3">' +
        '<button type="button" class="step-btn" data-step="-1" aria-label="Donner moins">−</button>' +
        '<output id="rate-out" class="font-display font-black text-6xl text-bakko-greenDark tabular-nums"></output>' +
        '<button type="button" class="step-btn" data-step="1" aria-label="Donner plus">+</button>' +
      '</div>' +
      '<input type="range" id="rate" aria-label="Pourcentage" min="' + MIN_RATE + '" max="' + MAX_RATE + '" step="1" class="bakko-range w-full h-11 mt-2 cursor-pointer" />' +
      '<div class="mt-3 rounded-2xl border border-slate-200 p-4">' +
        '<p class="text-base font-bold text-bakko-dark">Un client achète pour ' + money(answers.basket) + ' :</p>' +
        '<div class="flex gap-1 h-4 mt-3" aria-hidden="true"><span id="bar-you" class="rounded-l-full bg-bakko-green transition-all duration-300"></span><span id="bar-client" class="bg-bakko-gold transition-all duration-300"></span><span id="bar-bakko" class="rounded-r-full bg-bakko-dark transition-all duration-300"></span></div>' +
        '<dl class="mt-3 space-y-2 text-base font-medium text-slate-700">' +
          '<div class="flex items-center gap-2.5" data-say><span class="w-3.5 h-3.5 rounded-full bg-bakko-green shrink-0"></span><dt class="flex-1">Vous gardez</dt><dd id="keep" class="font-display font-black text-2xl text-bakko-dark tabular-nums whitespace-nowrap"></dd></div>' +
          '<div class="flex items-center gap-2.5" data-say><span class="w-3.5 h-3.5 rounded-full bg-bakko-gold shrink-0"></span><dt class="flex-1">Le client récupère</dt><dd id="cash" class="font-bold text-bakko-dark tabular-nums whitespace-nowrap"></dd></div>' +
          '<div class="flex items-center gap-2.5" data-say><span class="w-3.5 h-3.5 rounded-full bg-bakko-dark shrink-0"></span><dt class="flex-1">Bakko garde</dt><dd id="bakko" class="font-bold text-bakko-dark tabular-nums whitespace-nowrap"></dd></div>' +
        '</dl>' +
      '</div>' +
      '<p id="rate-msg" class="mt-3 text-base font-bold text-bakko-dark"></p>' +
      '<p class="mt-1 text-sm font-medium text-slate-500">On confirme le pourcentage avec vous avant de commencer.</p>' +
      '<button type="button" id="no-fee" class="mt-2 py-2 text-base font-bold text-slate-600 underline underline-offset-4 cursor-pointer">Je ne veux rien donner</button>';
    const slider = $('rate');
    const update = function (r) {
      answers.rate = Math.min(MAX_RATE, Math.max(MIN_RATE, r));
      const back = answers.rate - BAKKO_MARGIN;
      slider.value = answers.rate;
      $('rate-out').textContent = answers.rate + ' %';
      $('keep').textContent = money(answers.basket * (100 - answers.rate) / 100);
      $('cash').textContent = money(answers.basket * back / 100);
      $('bakko').textContent = money(answers.basket * BAKKO_MARGIN / 100);
      $('bar-you').style.width = (100 - answers.rate) + '%';
      $('bar-client').style.width = back + '%';
      $('bar-bakko').style.width = BAKKO_MARGIN + '%';
      $('rate-msg').textContent = answers.rate < 9 ? 'Vous gardez plus, mais le client récupère peu.'
        : (answers.rate < 14 ? 'Vous gardez presque tout et le client est content.' : 'Le client récupère beaucoup. Il a une bonne raison de revenir.');
      setNext('Je choisis ' + answers.rate + ' %');
      saveDraft();
    };
    slider.addEventListener('input', function () { update(Number(slider.value)); });
    body.querySelectorAll('.step-btn').forEach(function (b) {
      b.addEventListener('click', function () { update(answers.rate + Number(b.dataset.step)); });
    });
    $('no-fee').addEventListener('click', function () { showStop('fee'); });
    update(answers.rate);
  }

  function renderFields(q, body) {
    body.innerHTML = '<div class="space-y-5">' + q.fields.map(function (f) {
      const label = '<label for="f-' + f.id + '" class="block text-base font-bold text-bakko-dark mb-1.5">' + esc(f.label) + '</label>';
      if (f.options) {
        return '<div>' + label + '<select id="f-' + f.id + '" class="field"><option value="" disabled selected>Touchez pour choisir</option>' +
          f.options.map(function (o) { return '<option>' + esc(o) + '</option>'; }).join('') + '</select></div>';
      }
      const input = '<input id="f-' + f.id + '" type="' + (f.tel ? 'tel' : 'text') + '"' + (f.tel ? ' inputmode="numeric"' : '') + ' maxlength="' + (f.tel ? 17 : f.max) + '" autocomplete="' + (f.auto || 'off') + '" placeholder="' + esc(f.ph || '') + '" class="' + (f.tel ? 'field-inner' : 'field') + '" />';
      return '<div>' + label + (f.tel ? '<div class="field-tel"><span>+228</span>' + input + '</div>' : input) + '</div>';
    }).join('') + (q.consent ?
      '<label class="flex items-start gap-3 rounded-2xl border-2 border-slate-200 p-4 text-base font-medium text-slate-700 cursor-pointer"><input type="checkbox" id="f-consent" class="mt-0.5 w-6 h-6 accent-[#00B359] shrink-0" /><span>Je suis d\'accord : Bakko peut m\'écrire sur WhatsApp et venir me rencontrer.</span></label>' +
      '<p class="text-sm font-medium text-slate-500">On garde vos réponses seulement pour étudier votre demande. <a href="./#confidentialite" target="_blank" rel="noopener" class="underline underline-offset-2">Confidentialité</a></p>' : '') + '</div>';
    q.fields.forEach(function (f) {
      const el = $('f-' + f.id);
      if (answers[f.id]) el.value = answers[f.id];
      const read = function () {
        if (f.tel) {
          let d = el.value.replace(/\D/g, '');
          if (d.length > 8 && d.indexOf('228') === 0) d = d.slice(3);
          el.value = d.slice(0, 8).replace(/(\d{2})(?=\d)/g, '$1 ');
        }
        answers[f.id] = el.value.trim();
        showError('');
        saveDraft();
      };
      el.addEventListener(f.options ? 'change' : 'input', read);
    });
    if (q.consent) {
      $('f-consent').checked = !!answers.consent;
      $('f-consent').addEventListener('change', function () { answers.consent = this.checked; showError(''); });
    }
    setNext(q.consent ? 'Envoyer ma demande' : 'Continuer');
  }

  function showStop(key) {
    const s = STOPS[key];
    mode = 'stop';
    clearTimeout(advanceTimer);
    stopSpeech();
    showError('');
    $('count').textContent = '';
    $('title').textContent = s.title;
    $('help').textContent = s.text;
    $('help').classList.remove('hidden');
    $('body').innerHTML = (s.share ? '<a class="cta" target="_blank" rel="noopener" href="https://wa.me/?text=' + encodeURIComponent(SHARE_TEXT) + '">' + s.share + '</a>' : '') +
      (s.client ? '<a class="cta" href="./#pass-vip-section">M\'inscrire comme client</a>' : '') +
      '<button type="button" id="change" class="mt-3 w-full min-h-[52px] rounded-2xl border-2 border-slate-200 text-base font-bold text-bakko-dark cursor-pointer">Changer ma réponse</button>';
    $('change').addEventListener('click', function () { mode = 'question'; render(); });
    setNext('');
    window.scrollTo(0, 0);
    $('title').focus({ preventScroll: true });
  }

  /* ---------- Navigation : le bouton retour du téléphone revient à la question d'avant ---------- */
  function go(i, push) {
    index = i;
    mode = i < 0 ? 'intro' : 'question';
    if (push) history.pushState({ i: i, pushed: true }, '');
    if (i >= 0) saveDraft();
    render();
  }
  window.addEventListener('popstate', function (e) {
    if (mode === 'done') return;
    go(e.state && typeof e.state.i === 'number' ? e.state.i : -1, false);
  });
  $('back-btn').addEventListener('click', function () {
    if (sending) return;
    if (mode === 'stop') { mode = 'question'; render(); return; }
    if (history.state && history.state.pushed && !history.state.resumed) { history.back(); return; }
    history.replaceState({ i: index - 1 }, '');
    go(index - 1, false);
  });

  function next() {
    if (sending || mode === 'stop') return;
    if (mode === 'done') { location.href = './'; return; }
    if (mode === 'intro') {
      const draft = loadDraft();
      if (!draft) { go(0, true); return; }
      answers = Object.assign({ where: [], rate: 10 }, draft.answers);
      history.pushState({ i: draft.index, pushed: true, resumed: true }, '');
      go(draft.index, false);
      return;
    }
    const q = QUESTIONS[index];
    if (q.id === 'role' && STOPS[answers.role]) { showStop(answers.role); return; }
    if (q.type === 'multi') {
      if (!answers.where.length) { showError('Touchez au moins une réponse.'); return; }
      if (answers.where.indexOf('notyet') >= 0) { showStop('notyet'); return; }
    }
    if (q.type === 'fields') {
      for (const f of q.fields) {
        const v = answers[f.id] || '';
        if (f.tel ? v.replace(/\D/g, '').length !== 8 : v.length < f.min) { showError(f.err); $('f-' + f.id).focus({ preventScroll: true }); return; }
      }
      if (q.consent && !answers.consent) { showError('Cochez la case pour qu\'on puisse vous écrire.'); return; }
    }
    if (index === QUESTIONS.length - 1) { send(); return; }
    go(index + 1, true);
  }
  $('next-btn').addEventListener('click', next);
  $('quiz').addEventListener('submit', function (e) { e.preventDefault(); next(); });

  /* ---------- Envoi ---------- */
  async function send() {
    const lead = {
      action: 'merchant',
      formVersion: 4,
      bizName: answers.name,
      category: answers.category,
      zone: answers.zone,
      phone: '+228 ' + answers.phone,
      ownerName: answers.owner,
      role: answers.role,
      place: answers.where.indexOf('shop') >= 0 ? 'Boutique / local' : (answers.where.indexOf('stand') >= 0 ? 'Stand fixe' : 'En ligne / livraison'),
      channel: sellsOnSite() && sellsOnline() ? 'Sur place et en ligne' : (sellsOnSite() ? 'Sur place' : 'En ligne'),
      commissionRate: answers.rate,
      averageBasket: answers.basket,
      landmark: answers.landmark,
      openSince: answers.age,
      clientsPerDay: answers.clients,
      goal: answers.goal,
      visitOk: true,
      website: $('m-website').value,
      elapsedMs: Date.now() - PAGE_LOADED_AT
    };
    sending = true;
    $('next-btn').disabled = true;
    $('next-btn').textContent = 'Envoi en cours...';
    try {
      const res = await fetch(SCRIPT_URL, { method: 'POST', redirect: 'follow', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(lead) });
      const data = await res.json();
      if (!data || !data.ok) { showError((data && data.error) || 'Ça n\'a pas marché. Touchez encore « Envoyer ma demande ».'); return; }
      showDone(!!data.alreadyRegistered);
    } catch (e) {
      showError('Pas de connexion. Vérifiez internet, puis touchez encore « Envoyer ma demande ». Vos réponses sont toujours là.');
    } finally {
      sending = false;
      $('next-btn').disabled = false;
      if (mode !== 'done') $('next-btn').textContent = 'Envoyer ma demande';
    }
  }

  function showDone(already) {
    mode = 'done';
    clearDraft();
    history.replaceState(null, '');
    $('back-btn').classList.add('hidden');
    $('back-btn').classList.remove('inline-flex');
    $('home-link').classList.remove('hidden');
    $('home-link').classList.add('flex');
    $('progress-bar').style.width = '100%';
    $('progress').setAttribute('aria-valuenow', 100);
    refreshListen();
    showError('');
    $('count').textContent = '';
    $('title').textContent = already ? 'On a déjà votre demande' : 'Bravo, c\'est envoyé !';
    $('help').textContent = already ? 'Ce numéro est déjà inscrit. Vous n\'avez rien d\'autre à faire.' : 'Merci. Voici la suite pour ' + answers.name + ' :';
    $('help').classList.remove('hidden');
    const steps = ['On regarde votre demande.', 'Si votre commerce est choisi, on vous écrit sur WhatsApp au ' + answers.phone + '.', 'On vient vous rencontrer et on confirme le pourcentage avec vous.'];
    $('body').innerHTML = '<ol class="space-y-3">' + steps.map(function (s, i) {
      return '<li class="flex items-center gap-3 rounded-2xl border border-slate-200 p-3.5 text-base font-medium text-slate-700"><span class="w-9 h-9 shrink-0 rounded-full bg-bakko-greenSoft text-bakko-greenDark font-display font-black flex items-center justify-center">' + (i + 1) + '</span><span>' + esc(s) + '</span></li>';
    }).join('') + '</ol><a class="cta mt-5" target="_blank" rel="noopener" href="https://wa.me/?text=' + encodeURIComponent(SHARE_TEXT) + '">Envoyer à un autre commerçant</a>';
    setNext('Retour au site');
    window.scrollTo(0, 0);
    $('title').focus({ preventScroll: true });
    if (!already) confetti();
  }

  function confetti() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const colors = ['#00D26A', '#FACC15', '#0F172A', '#34D399'];
    for (let i = 0; i < 32; i++) {
      const p = document.createElement('div');
      p.className = 'confetti-piece';
      p.style.cssText = 'left:' + Math.random() * 100 + 'vw;width:' + (7 + Math.random() * 6) + 'px;height:' + (7 + Math.random() * 9) + 'px;background-color:' + colors[i % 4] + ';border-radius:' + (i % 2 ? '50%' : '3px') + ';animation-duration:' + (1.5 + Math.random() * 1.2) + 's;animation-delay:' + Math.random() * 0.3 + 's';
      document.body.appendChild(p);
      setTimeout(function () { p.remove(); }, 3200);
    }
  }

  // Page rechargée au milieu : on repart de l'accueil, qui propose de reprendre.
  history.replaceState(null, '');
  render();
})();
