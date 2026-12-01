/**
 * BAKKO Lomé — Google Apps Script Web App
 * Synchronisation temps réel entre le site web et le Google Sheet officiel.
 *
 * Spreadsheet ID : 1gnp2dTapBaByb2w_o6w5u5OrQEDTaxZezjDdvaji0cM
 */

var SPREADSHEET_ID = '1gnp2dTapBaByb2w_o6w5u5OrQEDTaxZezjDdvaji0cM';
var TOTAL_SPOTS = 500;
var BASE_CLAIMED = 224;

var BASE_ZONES = [
  { name: 'Campus UL', shortName: 'Campus UL', base: 68, target: 100 },
  { name: 'Tokoin', shortName: 'Tokoin', base: 54, target: 100 },
  { name: 'Agoè Assiyéyé / Cacavéli', shortName: 'Agoè', base: 42, target: 100 },
  { name: 'Hédzranawoé', shortName: 'Hédzranawoé', base: 34, target: 100 },
  { name: 'Adidogomé', shortName: 'Adidogomé', base: 26, target: 100 }
];

var BASE_REFERRERS = [
  { name: 'Kodjo A.', zone: 'Campus UL', count: 14, prize: '25 000 F', refCode: 'BAK-KOD108' },
  { name: 'Afi M.', zone: 'Tokoin', count: 11, prize: '15 000 F', refCode: 'BAK-AFI134' },
  { name: 'Yao K.', zone: 'Agoè', count: 9, prize: '10 000 F', refCode: 'BAK-YAO162' }
];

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

  var zoneExtras = {};
  var memberByCode = {};
  var referralCounts = {};

  nonEmptyVip.forEach(function (row) {
    var zone = String(row[4] || '').trim();
    if (zone) {
      zoneExtras[zone] = (zoneExtras[zone] || 0) + 1;
    }

    var firstName = String(row[2] || '').trim();
    var refCode = String(row[5] || '').trim().toUpperCase();
    var referredBy = String(row[6] || '').trim().toUpperCase();

    if (refCode) {
      memberByCode[refCode] = {
        name: firstName,
        zone: zone === 'Agoè Assiyéyé / Cacavéli' ? 'Agoè' : zone,
        refCode: refCode
      };
    }
    if (referredBy) {
      referralCounts[referredBy] = (referralCounts[referredBy] || 0) + 1;
    }
  });

  var zones = BASE_ZONES.map(function (z) {
    var extra = zoneExtras[z.name] || 0;
    return {
      name: z.name,
      shortName: z.shortName,
      count: z.base + extra,
      target: z.target
    };
  });

  // Fusionner les parrains réels avec le classement de départ
  var combinedMap = {};
  BASE_REFERRERS.forEach(function (b) {
    combinedMap[b.refCode] = {
      name: b.name,
      zone: b.zone,
      count: b.count + (referralCounts[b.refCode] || 0),
      refCode: b.refCode
    };
  });

  Object.keys(referralCounts).forEach(function (code) {
    if (!combinedMap[code]) {
      var owner = memberByCode[code];
      combinedMap[code] = {
        name: owner ? owner.name : code,
        zone: owner ? owner.zone : 'Lomé',
        count: referralCounts[code],
        refCode: code
      };
    }
  });

  var prizes = ['25 000 F', '15 000 F', '10 000 F'];
  var topReferrers = Object.keys(combinedMap)
    .map(function (k) { return combinedMap[k]; })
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
      merchSheet.appendRow([mNow, bizName, category, zone, "'" + mPhone.formatted, 'En attente']);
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
    var referredBy = String(payload.referredBy || payload.usedRef || '').trim().toUpperCase().slice(0, 20);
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
        var existingNum = parseInt(String(existingRows[i][1] || '').replace(/\D/g, ''), 10) || (BASE_CLAIMED + i + 1);
        var existingMember = {
          firstName: String(existingRows[i][2] || firstName),
          phone: String(existingRows[i][3] || vPhone.formatted),
          neighborhood: String(existingRows[i][4] || neighborhood),
          memberNumber: existingNum,
          refCode: String(existingRows[i][5] || ''),
          referredBy: String(existingRows[i][6] || '') || null,
          createdAt: String(existingRows[i][0] || '')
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

    if (BASE_CLAIMED + realCount >= TOTAL_SPOTS) {
      return jsonResponse({
        ok: false,
        full: true,
        error: 'Les 500 places VIP sont complètes.',
        stats: computeStats(ss)
      });
    }

    var formattedName = firstName.charAt(0).toUpperCase() + firstName.slice(1);
    var memberNumber = BASE_CLAIMED + realCount + 1;
    var refCode = 'BAK-' + cleanPrefix(formattedName) + memberNumber;
    var nowStr = Utilities.formatDate(new Date(), 'Africa/Lome', 'yyyy-MM-dd HH:mm:ss');

    vipSheet.appendRow([
      nowStr,
      '#' + pad4(memberNumber),
      formattedName,
      "'" + vPhone.formatted,
      neighborhood,
      refCode,
      referredBy,
      500,
      'Confirmé'
    ]);
    SpreadsheetApp.flush();

    var member = {
      firstName: formattedName,
      phone: vPhone.formatted,
      neighborhood: neighborhood,
      memberNumber: memberNumber,
      refCode: refCode,
      referredBy: referredBy || null,
      createdAt: nowStr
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

