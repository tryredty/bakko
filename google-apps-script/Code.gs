/**
 * BAKKO Lomé — Google Apps Script Web App
 * Synchronisation temps réel entre le site web et le Google Sheet officiel.
 *
 * Spreadsheet ID : 1gnp2dTapBaByb2w_o6w5u5OrQEDTaxZezjDdvaji0cM
 */

var SPREADSHEET_ID = '1gnp2dTapBaByb2w_o6w5u5OrQEDTaxZezjDdvaji0cM';
var API_VERSION = 3;
var TOTAL_SPOTS = 500;
// Tous les compteurs partent de zéro : seules les vraies inscriptions sont comptées.
var BASE_CLAIMED = 0;
// En dessous de ce délai (ms) entre l'ouverture du formulaire et l'envoi, on considère que c'est un robot.
var MIN_FILL_MS = 2500;

var ZONES = [
  { name: 'Campus UL', shortName: 'Campus UL', target: 100 },
  { name: 'Tokoin', shortName: 'Tokoin', target: 100 },
  { name: 'Agoè Assiyéyé / Cacavéli', shortName: 'Agoè', target: 100 },
  { name: 'Hédzranawoé', shortName: 'Hédzranawoé', target: 100 },
  { name: 'Adidogomé', shortName: 'Adidogomé', target: 100 },
  { name: 'Avedji', shortName: 'Avedji', target: 100 },
  { name: 'Vakpossito', shortName: 'Vakpossito', target: 100 }
];

/** Prénom + initiale seulement, pour ne jamais afficher un nom complet en public. */
function publicName(firstName) {
  var parts = String(firstName || '').trim().split(/\s+/);
  if (!parts[0]) return 'Membre';
  return parts.length > 1 ? parts[0] + ' ' + parts[1].charAt(0).toUpperCase() + '.' : parts[0];
}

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

/**
 * Remet un code parrain tapé à la main dans sa forme officielle : majuscules, sans espaces,
 * et un zéro tapé à la place de la lettre O dans les 3 lettres (BAK-GE0265 -> BAK-GEO265).
 */
function normalizeRefCode(raw) {
  var code = String(raw || '').trim().toUpperCase().replace(/\s+/g, '');
  var m = code.match(/^BAK-([A-Z0-9]{3})(\d+)$/);
  if (m) code = 'BAK-' + m[1].replace(/0/g, 'O') + m[2];
  return code;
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

function computeStats(ss) {
  var vipSheet = ss.getSheetByName('Inscriptions_VIP');
  var merchSheet = ss.getSheetByName('Commercants');

  var vipRows = [];
  if (vipSheet && vipSheet.getLastRow() > 1) {
    vipRows = vipSheet.getRange(2, 1, vipSheet.getLastRow() - 1, 9).getValues();
  }

  var nonEmptyVip = vipRows.filter(function (row) {
    return String(row[0] || row[2] || row[3]).trim() !== '';
  });

  var realSignups = nonEmptyVip.length;
  var claimed = Math.min(TOTAL_SPOTS, BASE_CLAIMED + realSignups);
  var remaining = Math.max(0, TOTAL_SPOTS - claimed);

  var zoneCounts = {};
  var memberByCode = {};
  var referralCounts = {};

  // 1er passage : quartiers + annuaire des codes parrains existants
  nonEmptyVip.forEach(function (row) {
    var zone = String(row[4] || '').trim();
    if (zone) {
      zoneCounts[zone] = (zoneCounts[zone] || 0) + 1;
    }
    var refCode = normalizeRefCode(row[5]);
    if (refCode) {
      memberByCode[refCode] = {
        name: publicName(row[2]),
        zone: zone === 'Agoè Assiyéyé / Cacavéli' ? 'Agoè' : zone
      };
    }
  });

  // 2e passage : on ne compte que les codes parrains qui existent vraiment, jamais son propre code
  nonEmptyVip.forEach(function (row) {
    var ownCode = normalizeRefCode(row[5]);
    var referredBy = normalizeRefCode(row[6]);
    if (referredBy && referredBy !== ownCode && memberByCode[referredBy]) {
      referralCounts[referredBy] = (referralCounts[referredBy] || 0) + 1;
    }
  });

  var zones = ZONES.map(function (z) {
    return {
      name: z.name,
      shortName: z.shortName,
      count: zoneCounts[z.name] || 0,
      target: z.target
    };
  });

  // Classement 100 % réel : uniquement des membres inscrits avec au moins 1 ami inscrit
  var prizes = ['25 000 F', '15 000 F', '10 000 F'];
  var topReferrers = Object.keys(referralCounts)
    .map(function (code) {
      return {
        name: memberByCode[code].name,
        zone: memberByCode[code].zone || 'Lomé',
        count: referralCounts[code]
      };
    })
    .sort(function (a, b) { return b.count - a.count; })
    .slice(0, 3)
    .map(function (item, idx) {
      return {
        rank: idx + 1,
        name: item.name,
        zone: item.zone,
        count: item.count,
        prize: prizes[idx] || ''
      };
    });

  var merchantsCount = 0;
  if (merchSheet && merchSheet.getLastRow() > 1) {
    var merchRows = merchSheet.getRange(2, 1, merchSheet.getLastRow() - 1, 1).getValues();
    merchantsCount = merchRows.filter(function (r) { return String(r[0] || '').trim() !== ''; }).length;
  }

  return {
    version: API_VERSION,
    totalSpots: TOTAL_SPOTS,
    baseClaimed: BASE_CLAIMED,
    realSignups: realSignups,
    claimed: claimed,
    remaining: remaining,
    zones: zones,
    topReferrers: topReferrers,
    merchantsCount: merchantsCount,
    updatedAt: new Date().toISOString()
  };
}

function doGet(e) {
  try {
    var ss = getSpreadsheet();
    var stats = computeStats(ss);
    return jsonResponse({
      ok: true,
      source: 'google_sheets',
      version: stats.version,
      totalSpots: stats.totalSpots,
      baseClaimed: stats.baseClaimed,
      realSignups: stats.realSignups,
      claimed: stats.claimed,
      remaining: stats.remaining,
      zones: stats.zones,
      topReferrers: stats.topReferrers,
      merchantsCount: stats.merchantsCount,
      updatedAt: stats.updatedAt
    });
  } catch (err) {
    return jsonResponse({ ok: false, error: err.message });
  }
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
    var rawBody = (e && e.postData && e.postData.contents) ? e.postData.contents : '{}';
    var payload = JSON.parse(rawBody);
    var ss = getSpreadsheet();

    // Anti-robot simple : champ caché rempli, ou formulaire envoyé trop vite. Rien n'est enregistré.
    var fillMs = Number(payload.fillMs);
    if (String(payload.website || '').trim() !== '' || (isFinite(fillMs) && fillMs > 0 && fillMs < MIN_FILL_MS)) {
      return jsonResponse({ ok: false, error: 'Merci de réessayer dans quelques secondes.' });
    }

    if (payload.action === 'merchant') {
      var bizName = String(payload.bizName || '').trim();
      var category = String(payload.category || '').trim();
      var zone = String(payload.zone || '').trim();
      var mPhone = normalizePhone(payload.phone);

      if (bizName.length < 2 || !category || !zone) {
        return jsonResponse({ ok: false, error: 'Nom, catégorie et quartier requis.' });
      }
      if (!mPhone) {
        return jsonResponse({ ok: false, error: 'Numéro WhatsApp togolais à 8 chiffres requis.' });
      }

      var merchSheet = ss.getSheetByName('Commercants');
      var mNow = Utilities.formatDate(new Date(), 'Africa/Lome', 'yyyy-MM-dd HH:mm:ss');
      // L'apostrophe force Google Sheets à garder "+228 ..." comme du texte (sinon le "+" est lu comme une formule).
      merchSheet.appendRow([mNow, bizName, category, zone, "'" + mPhone.formatted, 'En attente']);
      ecrireNumeroTexte(merchSheet, 5, mPhone.formatted); // voir Correctif_numeros.gs
      SpreadsheetApp.flush();

      return jsonResponse({
        ok: true,
        source: 'google_sheets',
        merchant: {
          bizName: bizName,
          category: category,
          zone: zone,
          phone: mPhone.formatted,
          createdAt: mNow
        },
        stats: computeStats(ss)
      });
    }

    // Inscription VIP
    var firstName = String(payload.firstName || '').trim();
    var neighborhood = String(payload.neighborhood || '').trim();
    var referredBy = normalizeRefCode(payload.referredBy || payload.usedRef).slice(0, 20);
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

    var vipSheet = ss.getSheetByName('Inscriptions_VIP');
    var lastRow = vipSheet.getLastRow();
    var existingRows = lastRow > 1 ? vipSheet.getRange(2, 1, lastRow - 1, 9).getValues() : [];

    // Vérifier doublon sur le numéro de téléphone (colonne D = index 3)
    for (var i = 0; i < existingRows.length; i++) {
      var rowDigits = String(existingRows[i][3] || '').replace(/\D/g, '');
      if (rowDigits.length === 11 && rowDigits.indexOf('228') === 0) {
        rowDigits = rowDigits.slice(3);
      }
      if (rowDigits === vPhone.digits) {
        // On ne restaure le Pass que si le prénom correspond : sinon n'importe qui pourrait
        // taper un numéro pour découvrir le prénom et le quartier de son propriétaire.
        var storedFirst = String(existingRows[i][2] || '').trim().split(/\s+/)[0].toLowerCase();
        var typedFirst = firstName.split(/\s+/)[0].toLowerCase();
        if (!storedFirst || storedFirst !== typedFirst) {
          return jsonResponse({
            ok: false,
            error: 'Ce numéro WhatsApp est déjà inscrit. Utilise le même prénom qu\'à ton inscription pour retrouver ton Pass.'
          });
        }
        var existingNum = parseInt(String(existingRows[i][1] || '').replace(/\D/g, ''), 10) || (BASE_CLAIMED + i + 1);
        var existingMember = {
          firstName: String(existingRows[i][2] || firstName),
          phone: String(existingRows[i][3] || vPhone.formatted),
          neighborhood: String(existingRows[i][4] || neighborhood),
          memberNumber: existingNum,
          refCode: String(existingRows[i][5] || ''),
          referredBy: String(existingRows[i][6] || '') || null,
          createdAt: String(existingRows[i][0] || ''),
          vip: existingNum <= TOTAL_SPOTS
        };
        return jsonResponse({
          ok: true,
          source: 'google_sheets',
          alreadyRegistered: true,
          member: existingMember,
          stats: computeStats(ss)
        });
      }
    }

    var realCount = existingRows.filter(function (r) {
      return String(r[0] || r[2] || r[3]).trim() !== '';
    }).length;

    // Les 500 Pass VIP sont partis : on continue d'inscrire pour le lancement officiel,
    // mais sans Pass VIP ni bonus de 500 FCFA (réservés aux 500 premiers).
    var isVip = BASE_CLAIMED + realCount < TOTAL_SPOTS;

    var formattedName = firstName.charAt(0).toUpperCase() + firstName.slice(1);
    var memberNumber = BASE_CLAIMED + realCount + 1;
    // Le code parrain doit être unique : les anciens codes (BAK-RAI225…) restent valables,
    // donc un nouveau code identique reçoit une lettre en plus (BAK-RAI225B).
    var usedCodes = {};
    existingRows.forEach(function (r) { usedCodes[normalizeRefCode(r[5])] = true; });
    var baseCode = 'BAK-' + cleanPrefix(formattedName) + memberNumber;
    var refCode = baseCode;
    for (var k = 0; usedCodes[refCode]; k++) refCode = baseCode + String.fromCharCode(66 + k);
    var nowStr = Utilities.formatDate(new Date(), 'Africa/Lome', 'yyyy-MM-dd HH:mm:ss');

    // Un code parrain inconnu (ou inventé) est ignoré : il ne compte pas dans le concours.
    if (referredBy) {
      var knownCode = !!usedCodes[referredBy];
      if (!knownCode) referredBy = '';
    }

    vipSheet.appendRow([
      nowStr,
      '#' + pad4(memberNumber),
      formattedName,
      vPhone.formatted,
      neighborhood,
      refCode,
      referredBy,
      isVip ? 500 : 0,
      isVip ? 'Confirmé' : 'Liste lancement'
    ]);
    ecrireNumeroTexte(vipSheet, 4, vPhone.formatted); // voir Correctif_numeros.gs
    SpreadsheetApp.flush();

    var member = {
      firstName: formattedName,
      phone: vPhone.formatted,
      neighborhood: neighborhood,
      memberNumber: memberNumber,
      refCode: refCode,
      referredBy: referredBy || null,
      createdAt: nowStr,
      vip: isVip
    };

    return jsonResponse({
      ok: true,
      source: 'google_sheets',
      alreadyRegistered: false,
      member: member,
      stats: computeStats(ss)
    });
  } catch (err) {
    return jsonResponse({ ok: false, error: err.message });
  } finally {
    try { lock.releaseLock(); } catch (e) {}
  }
}

