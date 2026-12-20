/**
 * BAKKO Lomé — Google Apps Script Web App
 * Synchronisation entre le site web et le Google Sheet officiel.
 *
 * Spreadsheet ID : 1gnp2dTapBaByb2w_o6w5u5OrQEDTaxZezjDdvaji0cM
 *
 * Tous les chiffres affichés sur le site sont calculés à partir des vraies lignes
 * du Sheet : aucune base fictive, aucun faux parrain.
 *
 * Anti-abus (Apps Script ne donne pas l'IP du visiteur) :
 *  - champ piège (honeypot) + délai minimum de remplissage du formulaire ;
 *  - limites via CacheService : par numéro, par code parrain et globale.
 */

var SPREADSHEET_ID = '1gnp2dTapBaByb2w_o6w5u5OrQEDTaxZezjDdvaji0cM';
var TOTAL_SPOTS = 1000;

// Délai minimum entre l'affichage du formulaire et l'envoi (un humain met plus de 3 s).
var MIN_FILL_MS = 3000;

// Limites anti-spam : [nombre max, fenêtre en secondes]
var LIMIT_PER_PHONE = [5, 600];       // 5 tentatives / 10 min pour un même numéro
var LIMIT_PER_REFCODE = [20, 3600];   // 20 filleuls / heure pour un même code parrain
var LIMIT_GLOBAL = [60, 60];          // 60 inscriptions / minute pour tout le site

var PRIZES = ['25 000 F', '15 000 F', '10 000 F'];
var REF_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; // sans 0/O ni 1/I

var GENERIC_ERROR = 'Inscription impossible pour le moment. Réessaie dans quelques minutes.';

function getSpreadsheet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  if (ss) return ss;
  return SpreadsheetApp.openById(SPREADSHEET_ID);
}

function jsonResponse(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function pad4(n) {
  var s = String(n);
  while (s.length < 4) s = '0' + s;
  return s;
}

function normalizePhone(raw) {
  var digits = String(raw || '').replace(/\D/g, '');
  if (digits.length === 11 && digits.indexOf('228') === 0) {
    digits = digits.slice(3);
  }
  if (digits.length !== 8) return null;
  return {
    digits: digits,
    formatted: '+228 ' + digits.replace(/(\d{2})(?=\d)/g, '$1 ').trim()
  };
}

function cleanPrefix(firstName) {
  var ascii = String(firstName || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-zA-Z]/g, '')
    .toUpperCase()
    .slice(0, 3);
  return ascii || 'LOM';
}

function randomSuffix(len) {
  var out = '';
  for (var i = 0; i < len; i++) {
    out += REF_ALPHABET.charAt(Math.floor(Math.random() * REF_ALPHABET.length));
  }
  return out;
}

/** Code parrain non prévisible : BAK-KOF-X7QF (vérifié unique). */
function generateRefCode(firstName, existingCodes) {
  var prefix = 'BAK-' + cleanPrefix(firstName) + '-';
  for (var attempt = 0; attempt < 20; attempt++) {
    var code = prefix + randomSuffix(4);
    if (!existingCodes[code]) return code;
  }
  return prefix + randomSuffix(6);
}

/**
 * Limite simple par fenêtre fixe via CacheService.
 * Renvoie true si la limite est dépassée (et n'incrémente plus dans ce cas).
 */
function isRateLimited(key, limit) {
  var cache = CacheService.getScriptCache();
  var current = parseInt(cache.get(key) || '0', 10);
  if (current >= limit[0]) return true;
  cache.put(key, String(current + 1), limit[1]);
  return false;
}

/** Contrôles anti-robot communs aux deux formulaires. */
function looksLikeBot(payload) {
  if (String(payload.website || '').trim() !== '') return true; // honeypot rempli
  var elapsed = Number(payload.elapsedMs);
  if (!isFinite(elapsed) || elapsed < MIN_FILL_MS) return true;
  return false;
}

function readVipRows(ss) {
  var vipSheet = ss.getSheetByName('Inscriptions_VIP');
  if (!vipSheet || vipSheet.getLastRow() < 2) return [];
  return vipSheet.getRange(2, 1, vipSheet.getLastRow() - 1, 9).getValues().filter(function (row) {
    return String(row[0] || row[2] || row[3]).trim() !== '';
  });
}

function computeStats(ss, vipRows) {
  var rows = vipRows || readVipRows(ss);
  var merchSheet = ss.getSheetByName('Commercants');

  var realSignups = rows.length;
  var claimed = Math.min(TOTAL_SPOTS, realSignups);
  var remaining = Math.max(0, TOTAL_SPOTS - claimed);

  var memberByCode = {};
  rows.forEach(function (row) {
    var refCode = String(row[5] || '').trim().toUpperCase();
    if (refCode) {
      var zone = String(row[4] || '').trim();
      memberByCode[refCode] = {
        name: String(row[2] || '').trim(),
        zone: zone === 'Agoè Assiyéyé / Cacavéli' ? 'Agoè' : zone
      };
    }
  });

  // Seuls les codes appartenant à un vrai membre sont comptés (pas d'auto-parrainage).
  var referralCounts = {};
  rows.forEach(function (row) {
    var referredBy = String(row[6] || '').trim().toUpperCase();
    var ownCode = String(row[5] || '').trim().toUpperCase();
    if (referredBy && referredBy !== ownCode && memberByCode[referredBy]) {
      referralCounts[referredBy] = (referralCounts[referredBy] || 0) + 1;
    }
  });

  var topReferrers = Object.keys(referralCounts)
    .map(function (code) {
      return { name: memberByCode[code].name, zone: memberByCode[code].zone, count: referralCounts[code] };
    })
    .sort(function (a, b) { return b.count - a.count; })
    .slice(0, 3)
    .map(function (item, idx) {
      return { rank: idx + 1, name: item.name, zone: item.zone, count: item.count, prize: PRIZES[idx] || '' };
    });

  var merchantsCount = 0;
  if (merchSheet && merchSheet.getLastRow() > 1) {
    var merchRows = merchSheet.getRange(2, 1, merchSheet.getLastRow() - 1, 1).getValues();
    merchantsCount = merchRows.filter(function (r) { return String(r[0] || '').trim() !== ''; }).length;
  }

  return {
    totalSpots: TOTAL_SPOTS,
    realSignups: realSignups,
    claimed: claimed,
    remaining: remaining,
    topReferrers: topReferrers,
    merchantsCount: merchantsCount,
    updatedAt: new Date().toISOString()
  };
}

function doGet(e) {
  try {
    var stats = computeStats(getSpreadsheet());
    stats.ok = true;
    stats.source = 'google_sheets';
    return jsonResponse(stats);
  } catch (err) {
    return jsonResponse({ ok: false, error: err.message });
  }
}

function handleMerchant(ss, payload) {
  var bizName = String(payload.bizName || '').trim().slice(0, 80);
  var category = String(payload.category || '').trim().slice(0, 60);
  var zone = String(payload.zone || '').trim().slice(0, 60);
  var mPhone = normalizePhone(payload.phone);

  if (bizName.length < 2 || !category || !zone) {
    return jsonResponse({ ok: false, error: 'Nom, catégorie et quartier requis.' });
  }
  if (!mPhone) {
    return jsonResponse({ ok: false, error: 'Numéro WhatsApp togolais à 8 chiffres requis.' });
  }
  if (isRateLimited('m_phone_' + mPhone.digits, LIMIT_PER_PHONE) || isRateLimited('m_global', LIMIT_GLOBAL)) {
    return jsonResponse({ ok: false, error: GENERIC_ERROR });
  }

  var merchSheet = ss.getSheetByName('Commercants');
  var mNow = Utilities.formatDate(new Date(), 'Africa/Lome', 'yyyy-MM-dd HH:mm:ss');
  merchSheet.appendRow([mNow, bizName, category, zone, "'" + mPhone.formatted, 'En attente']);
  SpreadsheetApp.flush();

  return jsonResponse({
    ok: true,
    source: 'google_sheets',
    merchant: { bizName: bizName, category: category, zone: zone, phone: mPhone.formatted, createdAt: mNow }
  });
}

function rowToMember(row, fallbackNumber) {
  return {
    firstName: String(row[2] || ''),
    phone: String(row[3] || ''),
    neighborhood: String(row[4] || ''),
    memberNumber: parseInt(String(row[1] || '').replace(/\D/g, ''), 10) || fallbackNumber,
    refCode: String(row[5] || ''),
    referredBy: String(row[6] || '') || null,
    createdAt: String(row[0] || '')
  };
}

function handleVip(ss, payload) {
  var firstName = String(payload.firstName || '').trim().slice(0, 30);
  var neighborhood = String(payload.neighborhood || '').trim().slice(0, 60);
  var referredBy = String(payload.referredBy || '').trim().toUpperCase().slice(0, 20);
  var vPhone = normalizePhone(payload.phone || payload.rawPhone);

  if (firstName.length < 2) {
    return jsonResponse({ ok: false, error: 'Merci d\'indiquer un prénom valide (au moins 2 lettres).' });
  }
  if (!vPhone) {
    return jsonResponse({ ok: false, error: 'Entre un numéro WhatsApp togolais valide à 8 chiffres.' });
  }
  if (!neighborhood) {
    return jsonResponse({ ok: false, error: 'Choisis ton quartier à Lomé.' });
  }
  if (isRateLimited('v_phone_' + vPhone.digits, LIMIT_PER_PHONE)) {
    return jsonResponse({ ok: false, error: 'Trop de tentatives avec ce numéro. Réessaie dans 10 minutes.' });
  }

  var rows = readVipRows(ss);
  var existingCodes = {};
  var maxNumber = 0;

  for (var i = 0; i < rows.length; i++) {
    var code = String(rows[i][5] || '').trim().toUpperCase();
    if (code) existingCodes[code] = true;
    var num = parseInt(String(rows[i][1] || '').replace(/\D/g, ''), 10) || 0;
    if (num > maxNumber) maxNumber = num;

    // Doublon sur le numéro : on restaure le Pass existant.
    var rowDigits = String(rows[i][3] || '').replace(/\D/g, '');
    if (rowDigits.length === 11 && rowDigits.indexOf('228') === 0) rowDigits = rowDigits.slice(3);
    if (rowDigits === vPhone.digits) {
      return jsonResponse({
        ok: true,
        source: 'google_sheets',
        alreadyRegistered: true,
        member: rowToMember(rows[i], i + 1),
        stats: computeStats(ss, rows)
      });
    }
  }

  if (rows.length >= TOTAL_SPOTS) {
    return jsonResponse({ ok: false, full: true, error: 'Les 1 000 places Membre Fondateur sont complètes.', stats: computeStats(ss, rows) });
  }

  // Un code parrain inconnu est ignoré (pas d'erreur bloquante pour l'utilisateur).
  if (referredBy && !existingCodes[referredBy]) referredBy = '';

  if (isRateLimited('v_global', LIMIT_GLOBAL) ||
      (referredBy && isRateLimited('v_ref_' + referredBy, LIMIT_PER_REFCODE))) {
    return jsonResponse({ ok: false, error: GENERIC_ERROR });
  }

  var formattedName = firstName.charAt(0).toUpperCase() + firstName.slice(1);
  var memberNumber = Math.max(maxNumber, rows.length) + 1;
  var refCode = generateRefCode(formattedName, existingCodes);
  var nowStr = Utilities.formatDate(new Date(), 'Africa/Lome', 'yyyy-MM-dd HH:mm:ss');

  var vipSheet = ss.getSheetByName('Inscriptions_VIP');
  var newRow = [nowStr, '#' + pad4(memberNumber), formattedName, "'" + vPhone.formatted, neighborhood, refCode, referredBy, 500, 'Inscrit (à activer)'];
  vipSheet.appendRow(newRow);
  SpreadsheetApp.flush();
  rows.push(newRow);

  return jsonResponse({
    ok: true,
    source: 'google_sheets',
    alreadyRegistered: false,
    member: {
      firstName: formattedName,
      phone: vPhone.formatted,
      neighborhood: neighborhood,
      memberNumber: memberNumber,
      refCode: refCode,
      referredBy: referredBy || null,
      createdAt: nowStr
    },
    stats: computeStats(ss, rows)
  });
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    var rawBody = (e && e.postData && e.postData.contents) ? e.postData.contents : '{}';
    if (rawBody.length > 8192) return jsonResponse({ ok: false, error: GENERIC_ERROR });
    var payload = JSON.parse(rawBody);

    // Robot détecté : réponse générique, rien n'est écrit dans le Sheet.
    if (looksLikeBot(payload)) {
      return jsonResponse({ ok: false, error: GENERIC_ERROR });
    }

    lock.waitLock(10000);
    var ss = getSpreadsheet();
    return payload.action === 'merchant' ? handleMerchant(ss, payload) : handleVip(ss, payload);
  } catch (err) {
    return jsonResponse({ ok: false, error: GENERIC_ERROR });
  } finally {
    try { lock.releaseLock(); } catch (e) {}
  }
}
