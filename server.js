/**
 * BAKKO Lomé — Serveur Node.js temps réel (zéro dépendance)
 * - Sert le site web
 * - Maintient la base locale (data/db.json)
 * - Met à jour en temps réel le fichier Excel (inscriptions_bakko.xlsx) et CSV (inscriptions_bakko.csv)
 * - Diffuse les mises à jour live à tous les navigateurs via Server-Sent Events (/api/events)
 * - Synchronise vers Google Sheets si GOOGLE_SCRIPT_URL est configuré dans config.js ou env
 */

'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { generateBakkoWorkbookBuffer } = require('./xlsx-writer');

const PORT = parseInt(process.env.PORT || '3000', 10);
const ROOT_DIR = __dirname;
const DATA_DIR = path.join(ROOT_DIR, 'data');
const DB_PATH = path.join(DATA_DIR, 'db.json');
const XLSX_PATH = path.join(ROOT_DIR, 'inscriptions_bakko.xlsx');
const CSV_PATH = path.join(ROOT_DIR, 'inscriptions_bakko.csv');

const TOTAL_SPOTS = 500;
const BASE_CLAIMED = 224;

const BASE_ZONES = [
  { name: 'Campus UL', shortName: 'Campus UL', base: 68, target: 100 },
  { name: 'Tokoin', shortName: 'Tokoin', base: 54, target: 100 },
  { name: 'Agoè Assiyéyé / Cacavéli', shortName: 'Agoè', base: 42, target: 100 },
  { name: 'Hédzranawoé', shortName: 'Hédzranawoé', base: 34, target: 100 },
  { name: 'Adidogomé', shortName: 'Adidogomé', base: 26, target: 100 }
];

const BASE_REFERRERS = [
  { name: 'Kodjo A.', zone: 'Campus UL', count: 14, refCode: 'BAK-KOD108' },
  { name: 'Afi M.', zone: 'Tokoin', count: 11, refCode: 'BAK-AFI134' },
  { name: 'Yao K.', zone: 'Agoè', count: 9, refCode: 'BAK-YAO162' }
];

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  '.csv': 'text/csv; charset=utf-8'
};

const sseClients = new Set();

function readBakkoConfig() {
  try {
    const cfgPath = path.join(ROOT_DIR, 'config.js');
    if (!fs.existsSync(cfgPath)) return {};
    const code = fs.readFileSync(cfgPath, 'utf8');
    const sandbox = { window: {} };
    vm.runInNewContext(code, sandbox);
    return sandbox.window.BAKKO_CONFIG || {};
  } catch (e) {
    return {};
  }
}

function ensureStorageDir() {
  if (!fs.existsSync(DATA_DIR)) {
    fs.mkdirSync(DATA_DIR, { recursive: true });
  }
  if (!fs.existsSync(DB_PATH)) {
    fs.writeFileSync(DB_PATH, JSON.stringify({ vip: [], merchants: [] }, null, 2), 'utf8');
  }
}

function loadDb() {
  ensureStorageDir();
  try {
    const parsed = JSON.parse(fs.readFileSync(DB_PATH, 'utf8'));
    return {
      vip: Array.isArray(parsed.vip) ? parsed.vip : [],
      merchants: Array.isArray(parsed.merchants) ? parsed.merchants : []
    };
  } catch (e) {
    return { vip: [], merchants: [] };
  }
}

function normalizePhone(raw) {
  let digits = String(raw || '').replace(/\D/g, '');
  if (digits.length === 11 && digits.startsWith('228')) {
    digits = digits.slice(3);
  }
  if (digits.length !== 8) return null;
  return {
    digits,
    formatted: '+228 ' + digits.replace(/(\d{2})(?=\d)/g, '$1 ').trim()
  };
}

function cleanPrefix(firstName) {
  const ascii = String(firstName || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-zA-Z]/g, '')
    .toUpperCase()
    .slice(0, 3);
  return ascii || 'LOM';
}

function computeStats(db) {
  const cfg = readBakkoConfig();
  const realSignups = db.vip.length;
  const claimed = Math.min(TOTAL_SPOTS, BASE_CLAIMED + realSignups);
  const remaining = Math.max(0, TOTAL_SPOTS - claimed);

  const zoneExtras = {};
  const memberByCode = {};
  const referralCounts = {};

  for (const m of db.vip) {
    zoneExtras[m.neighborhood] = (zoneExtras[m.neighborhood] || 0) + 1;
    if (m.refCode) {
      memberByCode[m.refCode.toUpperCase()] = {
        name: m.firstName,
        zone: m.neighborhood === 'Agoè Assiyéyé / Cacavéli' ? 'Agoè' : m.neighborhood
      };
    }
    if (m.referredBy) {
      const ref = m.referredBy.toUpperCase();
      referralCounts[ref] = (referralCounts[ref] || 0) + 1;
    }
  }

  const zones = BASE_ZONES.map((z) => ({
    name: z.name,
    shortName: z.shortName,
    count: z.base + (zoneExtras[z.name] || 0),
    target: z.target
  }));

  const combined = {};
  for (const b of BASE_REFERRERS) {
    combined[b.refCode] = {
      name: b.name,
      zone: b.zone,
      count: b.count + (referralCounts[b.refCode] || 0)
    };
  }
  for (const code of Object.keys(referralCounts)) {
    if (!combined[code]) {
      const owner = memberByCode[code];
      combined[code] = {
        name: owner ? owner.name : code,
        zone: owner ? owner.zone : 'Lomé',
        count: referralCounts[code]
      };
    }
  }

  const prizes = ['25 000 F', '15 000 F', '10 000 F'];
  const topReferrers = Object.values(combined)
    .sort((a, b) => b.count - a.count)
    .slice(0, 3)
    .map((item, idx) => ({
      rank: idx + 1,
      name: item.name,
      zone: item.zone,
      count: item.count,
      prize: prizes[idx] || ''
    }));

  return {
    ok: true,
    source: 'excel_local',
    totalSpots: TOTAL_SPOTS,
    baseClaimed: BASE_CLAIMED,
    realSignups,
    claimed,
    remaining,
    zones,
    topReferrers,
    merchantsCount: db.merchants.length,
    sheetUrl: cfg.GOOGLE_SHEET_URL || '',
    updatedAt: new Date().toISOString()
  };
}

function csvEscape(val) {
  const s = String(val == null ? '' : val);
  if (/[;"\n\r,]/.test(s)) {
    return '"' + s.replace(/"/g, '""') + '"';
  }
  return s;
}

function writeAtomic(targetPath, data) {
  const tmp = targetPath + '.tmp.' + process.pid;
  fs.writeFileSync(tmp, data);
  fs.renameSync(tmp, targetPath);
}

function persistAllExports(db) {
  ensureStorageDir();
  writeAtomic(DB_PATH, JSON.stringify(db, null, 2));

  const stats = computeStats(db);
  const xlsxBuf = generateBakkoWorkbookBuffer({
    stats,
    vip: db.vip,
    merchants: db.merchants
  });
  writeAtomic(XLSX_PATH, xlsxBuf);

  const csvLines = [
    ['Date_Heure', 'Numero_Membre', 'Prenom', 'WhatsApp', 'Quartier', 'Code_Parrain', 'Parraine_Par', 'Bonus_FCFA', 'Statut'].join(';')
  ];
  for (const m of db.vip) {
    csvLines.push([
      m.createdAt,
      '#' + String(m.memberNumber).padStart(4, '0'),
      m.firstName,
      m.phone,
      m.neighborhood,
      m.refCode,
      m.referredBy || '',
      500,
      'Confirmé'
    ].map(csvEscape).join(';'));
  }
  writeAtomic(CSV_PATH, '\uFEFF' + csvLines.join('\r\n'));

  return stats;
}

function broadcastStats(stats) {
  const payload = `event: stats\ndata: ${JSON.stringify(stats)}\n\n`;
  for (const res of sseClients) {
    try {
      res.write(payload);
    } catch (e) {
      sseClients.delete(res);
    }
  }
}

async function mirrorToGoogleSheets(payload) {
  const cfg = readBakkoConfig();
  const url = process.env.GOOGLE_SCRIPT_URL || cfg.GOOGLE_SCRIPT_URL;
  if (!url) return;
  try {
    await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify(payload)
    });
  } catch (e) {
    // Le stockage Excel local reste garanti même hors ligne
  }
}

function readJsonBody(req) {
  return new Promise((resolve, reject) => {
    let raw = '';
    req.on('data', (chunk) => {
      raw += chunk;
      if (raw.length > 65536) {
        reject(new Error('Payload trop volumineux'));
        req.destroy();
      }
    });
    req.on('end', () => {
      try {
        resolve(JSON.parse(raw || '{}'));
      } catch (e) {
        reject(new Error('JSON invalide'));
      }
    });
    req.on('error', reject);
  });
}

function sendJson(res, statusCode, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(statusCode, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store'
  });
  res.end(body);
}

// Initialisation des fichiers Excel & CSV au démarrage
const initialDb = loadDb();
persistAllExports(initialDb);

const server = http.createServer(async (req, res) => {
  const reqUrl = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
  const pathname = decodeURIComponent(reqUrl.pathname);

  // API : Statistiques temps réel
  if (req.method === 'GET' && pathname === '/api/stats') {
    const db = loadDb();
    return sendJson(res, 200, computeStats(db));
  }

  // API : Flux temps réel SSE
  if (req.method === 'GET' && pathname === '/api/events') {
    res.writeHead(200, {
      'Content-Type': 'text/event-stream; charset=utf-8',
      'Cache-Control': 'no-cache',
      Connection: 'keep-alive'
    });
    const db = loadDb();
    res.write(`event: stats\ndata: ${JSON.stringify(computeStats(db))}\n\n`);
    sseClients.add(res);
    const keepAlive = setInterval(() => {
      try { res.write(': ping\n\n'); } catch (e) {}
    }, 25000);
    req.on('close', () => {
      clearInterval(keepAlive);
      sseClients.delete(res);
    });
    return;
  }

  // API : Inscription VIP
  if (req.method === 'POST' && pathname === '/api/register') {
    try {
      const body = await readJsonBody(req);
      const firstName = String(body.firstName || '').trim();
      const neighborhood = String(body.neighborhood || '').trim();
      const referredBy = String(body.referredBy || '').trim().toUpperCase().slice(0, 20) || null;
      const phoneObj = normalizePhone(body.phone || body.rawPhone);

      if (firstName.length < 2) {
        return sendJson(res, 400, { ok: false, error: 'Merci d\'indiquer ton prénom (au moins 2 lettres).' });
      }
      if (!phoneObj) {
        return sendJson(res, 400, { ok: false, error: 'Entre un numéro WhatsApp togolais valide à 8 chiffres (ex: 90 12 34 56).' });
      }
      if (!neighborhood) {
        return sendJson(res, 400, { ok: false, error: 'Choisis ton quartier à Lomé.' });
      }

      const db = loadDb();
      const existing = db.vip.find((m) => {
        const d = normalizePhone(m.phone);
        return d && d.digits === phoneObj.digits;
      });

      if (existing) {
        return sendJson(res, 200, {
          ok: true,
          alreadyRegistered: true,
          member: existing,
          stats: computeStats(db)
        });
      }

      if (BASE_CLAIMED + db.vip.length >= TOTAL_SPOTS) {
        return sendJson(res, 409, {
          ok: false,
          full: true,
          error: 'Les 500 places VIP sont complètes.',
          stats: computeStats(db)
        });
      }

      const formattedName = firstName.charAt(0).toUpperCase() + firstName.slice(1);
      const memberNumber = BASE_CLAIMED + db.vip.length + 1;
      const member = {
        firstName: formattedName,
        phone: phoneObj.formatted,
        neighborhood,
        memberNumber,
        refCode: `BAK-${cleanPrefix(formattedName)}${memberNumber}`,
        referredBy,
        createdAt: new Date().toISOString().replace('T', ' ').slice(0, 19)
      };

      db.vip.push(member);
      const stats = persistAllExports(db);
      broadcastStats(stats);
      mirrorToGoogleSheets({ action: 'vip', ...member });

      return sendJson(res, 201, {
        ok: true,
        alreadyRegistered: false,
        member,
        stats
      });
    } catch (err) {
      return sendJson(res, 400, { ok: false, error: err.message });
    }
  }

  // API : Inscription Commerçant
  if (req.method === 'POST' && pathname === '/api/merchant') {
    try {
      const body = await readJsonBody(req);
      const bizName = String(body.bizName || '').trim();
      const category = String(body.category || '').trim();
      const zone = String(body.zone || '').trim();
      const phoneObj = normalizePhone(body.phone);

      if (bizName.length < 2 || !category || !zone) {
        return sendJson(res, 400, { ok: false, error: 'Merci de renseigner le nom, la catégorie et le quartier du commerce.' });
      }
      if (!phoneObj) {
        return sendJson(res, 400, { ok: false, error: 'Merci d\'indiquer un numéro WhatsApp togolais valide à 8 chiffres.' });
      }

      const db = loadDb();
      const merchant = {
        bizName,
        category,
        zone,
        phone: phoneObj.formatted,
        createdAt: new Date().toISOString().replace('T', ' ').slice(0, 19)
      };

      db.merchants.push(merchant);
      const stats = persistAllExports(db);
      broadcastStats(stats);
      mirrorToGoogleSheets({ action: 'merchant', ...merchant });

      return sendJson(res, 201, { ok: true, merchant, stats });
    } catch (err) {
      return sendJson(res, 400, { ok: false, error: err.message });
    }
  }

  // API : Télécharger le classeur Excel mis à jour
  if (req.method === 'GET' && pathname === '/api/export.xlsx') {
    const db = loadDb();
    persistAllExports(db);
    const data = fs.readFileSync(XLSX_PATH);
    res.writeHead(200, {
      'Content-Type': MIME_TYPES['.xlsx'],
      'Content-Disposition': 'attachment; filename="inscriptions_bakko.xlsx"',
      'Cache-Control': 'no-store'
    });
    return res.end(data);
  }

  // Fichiers statiques sécurisés
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    res.writeHead(405);
    return res.end('Method Not Allowed');
  }

  const relPath = pathname === '/' ? 'index.html' : pathname.replace(/^\/+/, '');
  const resolved = path.resolve(ROOT_DIR, relPath);

  // Bloquer traversal et accès direct à data/ ou google-apps-script/ ou server.js
  if (
    !resolved.startsWith(ROOT_DIR + path.sep) ||
    relPath.startsWith('data') ||
    relPath.startsWith('google-apps-script') ||
    relPath === 'server.js' ||
    relPath === 'xlsx-writer.js'
  ) {
    res.writeHead(403);
    return res.end('Forbidden');
  }

  if (!fs.existsSync(resolved) || fs.statSync(resolved).isDirectory()) {
    res.writeHead(404);
    return res.end('Not Found');
  }

  const ext = path.extname(resolved).toLowerCase();
  res.writeHead(200, { 'Content-Type': MIME_TYPES[ext] || 'application/octet-stream' });
  if (req.method === 'HEAD') return res.end();
  fs.createReadStream(resolved).pipe(res);
});

if (require.main === module) {
  server.listen(PORT, () => {
    console.log(`BAKKO live server running on http://localhost:${PORT}`);
    console.log(`Excel workbook synced at: ${XLSX_PATH}`);
  });
}

module.exports = { server, loadDb, persistAllExports, computeStats };

