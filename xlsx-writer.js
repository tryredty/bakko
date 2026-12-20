/**
 * Pure Node.js OpenXML (.xlsx) multi-sheet workbook generator (zero dependencies).
 * Génère un vrai fichier Excel valide avec 3 onglets :
 * - Tableau_de_Bord (avec formules + valeurs calculées)
 * - Inscriptions_VIP
 * - Commercants
 */

'use strict';

const zlib = require('zlib');

// Table CRC32 pour format ZIP standard
const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf) {
  let crc = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    crc = CRC_TABLE[(crc ^ buf[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function escapeXml(val) {
  return String(val == null ? '' : val)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}

function colLetter(idx) {
  let s = '';
  let n = idx + 1;
  while (n > 0) {
    const rem = (n - 1) % 26;
    s = String.fromCharCode(65 + rem) + s;
    n = Math.floor((n - 1) / 26);
  }
  return s;
}

function makeCell(rowIdx, colIdx, spec) {
  const ref = colLetter(colIdx) + (rowIdx + 1);
  if (spec === null || spec === undefined || spec === '') {
    return `<c r="${ref}" t="inlineStr"><is><t></t></is></c>`;
  }

  let value = spec;
  let style = '';
  let formula = null;

  if (typeof spec === 'object' && !Array.isArray(spec)) {
    value = spec.v;
    if (spec.s !== undefined) style = ` s="${spec.s}"`;
    if (spec.f) formula = spec.f;
  }

  if (formula) {
    const numVal = typeof value === 'number' && Number.isFinite(value) ? value : 0;
    return `<c r="${ref}"${style}><f>${escapeXml(formula)}</f><v>${numVal}</v></c>`;
  }

  if (typeof value === 'number' && Number.isFinite(value)) {
    return `<c r="${ref}"${style}><v>${value}</v></c>`;
  }

  return `<c r="${ref}"${style} t="inlineStr"><is><t xml:space="preserve">${escapeXml(value)}</t></is></c>`;
}

function buildWorksheetXml({ rows, colWidths, freezeRow = 0, merges = [] }) {
  const colsXml = colWidths && colWidths.length
    ? `<cols>${colWidths.map((w, i) => `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`).join('')}</cols>`
    : '';

  const sheetViewsXml = freezeRow > 0
    ? `<sheetViews><sheetView workbookViewId="0"><pane ySplit="${freezeRow}" topLeftCell="A${freezeRow + 1}" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>`
    : '<sheetViews><sheetView workbookViewId="0"/></sheetViews>';

  const rowsXml = rows.map((row, rIdx) => {
    const cellsXml = row.map((cell, cIdx) => makeCell(rIdx, cIdx, cell)).join('');
    return `<row r="${rIdx + 1}">${cellsXml}</row>`;
  }).join('');

  const mergesXml = merges.length
    ? `<mergeCells count="${merges.length}">${merges.map((m) => `<mergeCell ref="${m}"/>`).join('')}</mergeCells>`
    : '';

  return (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">' +
    sheetViewsXml +
    '<sheetFormatPr defaultRowHeight="20"/>' +
    colsXml +
    `<sheetData>${rowsXml}</sheetData>` +
    mergesXml +
    '</worksheet>'
  );
}

function buildZip(entries) {
  const localParts = [];
  const centralParts = [];
  let offset = 0;

  for (const entry of entries) {
    const nameBuf = Buffer.from(entry.name, 'utf8');
    const dataBuf = Buffer.isBuffer(entry.data) ? entry.data : Buffer.from(entry.data, 'utf8');
    const compressed = zlib.deflateRawSync(dataBuf);
    const crc = crc32(dataBuf);

    // Local file header (30 bytes + name)
    const localHeader = Buffer.alloc(30);
    localHeader.writeUInt32LE(0x04034b50, 0);
    localHeader.writeUInt16LE(20, 4); // version needed
    localHeader.writeUInt16LE(0x0800, 6); // UTF-8 flag
    localHeader.writeUInt16LE(8, 8); // deflate
    localHeader.writeUInt16LE(0, 10); // mod time
    localHeader.writeUInt16LE(0, 12); // mod date
    localHeader.writeUInt32LE(crc, 14);
    localHeader.writeUInt32LE(compressed.length, 18);
    localHeader.writeUInt32LE(dataBuf.length, 22);
    localHeader.writeUInt16LE(nameBuf.length, 26);
    localHeader.writeUInt16LE(0, 28);

    localParts.push(localHeader, nameBuf, compressed);

    // Central directory header (46 bytes + name)
    const centralHeader = Buffer.alloc(46);
    centralHeader.writeUInt32LE(0x02014b50, 0);
    centralHeader.writeUInt16LE(20, 4); // version made by
    centralHeader.writeUInt16LE(20, 6); // version needed
    centralHeader.writeUInt16LE(0x0800, 8); // UTF-8 flag
    centralHeader.writeUInt16LE(8, 10); // deflate
    centralHeader.writeUInt16LE(0, 12);
    centralHeader.writeUInt16LE(0, 14);
    centralHeader.writeUInt32LE(crc, 16);
    centralHeader.writeUInt32LE(compressed.length, 20);
    centralHeader.writeUInt32LE(dataBuf.length, 24);
    centralHeader.writeUInt16LE(nameBuf.length, 28);
    centralHeader.writeUInt16LE(0, 30);
    centralHeader.writeUInt16LE(0, 32);
    centralHeader.writeUInt16LE(0, 34);
    centralHeader.writeUInt16LE(0, 36);
    centralHeader.writeUInt32LE(0, 38);
    centralHeader.writeUInt32LE(offset, 42);

    centralParts.push(centralHeader, nameBuf);
    offset += localHeader.length + nameBuf.length + compressed.length;
  }

  const centralDir = Buffer.concat(centralParts);
  const eocd = Buffer.alloc(22);
  eocd.writeUInt32LE(0x06054b50, 0);
  eocd.writeUInt16LE(0, 4);
  eocd.writeUInt16LE(0, 6);
  eocd.writeUInt16LE(entries.length, 8);
  eocd.writeUInt16LE(entries.length, 10);
  eocd.writeUInt32LE(centralDir.length, 12);
  eocd.writeUInt32LE(offset, 16);
  eocd.writeUInt16LE(0, 20);

  return Buffer.concat([...localParts, centralDir, eocd]);
}

function buildStylesXml() {
  // Style indices:
  // 0 = normal
  // 1 = dark header (#0F172A bg, white bold)
  // 2 = emerald subheader (#00D26A bg, #0F172A bold)
  // 3 = soft green highlight (#E6FBF0 bg, #0F172A bold)
  // 4 = bold integer (#,##0)
  // 5 = soft green bold integer
  // 6 = percentage (0.0%)
  // 7 = soft green bold percentage
  // 8 = integer (#,##0)
  return (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">' +
    '<numFmts count="1"><numFmt numFmtId="164" formatCode="0.0%"/></numFmts>' +
    '<fonts count="3">' +
      '<font><sz val="11"/><color rgb="FF0F172A"/><name val="Calibri"/></font>' +
      '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>' +
      '<font><b/><sz val="11"/><color rgb="FF0F172A"/><name val="Calibri"/></font>' +
    '</fonts>' +
    '<fills count="5">' +
      '<fill><patternFill patternType="none"/></fill>' +
      '<fill><patternFill patternType="gray125"/></fill>' +
      '<fill><patternFill patternType="solid"><fgColor rgb="FF0F172A"/></patternFill></fill>' +
      '<fill><patternFill patternType="solid"><fgColor rgb="FF00D26A"/></patternFill></fill>' +
      '<fill><patternFill patternType="solid"><fgColor rgb="FFE6FBF0"/></patternFill></fill>' +
    '</fills>' +
    '<borders count="2">' +
      '<border><left/><right/><top/><bottom/><diagonal/></border>' +
      '<border><left style="thin"><color rgb="FFE2E8F0"/></left><right style="thin"><color rgb="FFE2E8F0"/></right><top style="thin"><color rgb="FFE2E8F0"/></top><bottom style="thin"><color rgb="FFE2E8F0"/></bottom><diagonal/></border>' +
    '</borders>' +
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>' +
    '<cellXfs count="9">' +
      '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" applyBorder="1"/>' +
      '<xf numFmtId="0" fontId="1" fillId="2" borderId="1" applyFont="1" applyFill="1" applyBorder="1"><alignment horizontal="center" vertical="center"/></xf>' +
      '<xf numFmtId="0" fontId="2" fillId="3" borderId="1" applyFont="1" applyFill="1" applyBorder="1"/>' +
      '<xf numFmtId="0" fontId="2" fillId="4" borderId="1" applyFont="1" applyFill="1" applyBorder="1"/>' +
      '<xf numFmtId="3" fontId="2" fillId="0" borderId="1" applyNumberFormat="1" applyFont="1" applyBorder="1"/>' +
      '<xf numFmtId="3" fontId="2" fillId="4" borderId="1" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>' +
      '<xf numFmtId="164" fontId="0" fillId="0" borderId="1" applyNumberFormat="1" applyBorder="1"/>' +
      '<xf numFmtId="164" fontId="2" fillId="4" borderId="1" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>' +
      '<xf numFmtId="3" fontId="0" fillId="0" borderId="1" applyNumberFormat="1" applyBorder="1"/>' +
    '</cellXfs>' +
    '</styleSheet>'
  );
}

/**
 * Génère le Buffer binaire du classeur Excel (.xlsx) Bakko.
 * @param {object} data { stats, vip, merchants }
 * @returns {Buffer}
 */
function generateBakkoWorkbookBuffer({ stats, vip, merchants }) {
  const realCount = vip.length;
  const totalClaimed = stats.claimed;
  const remaining = stats.remaining;
  const fillRatio = totalClaimed / stats.totalSpots;

  const zoneCounts = {};
  for (const v of vip) {
    zoneCounts[v.neighborhood] = (zoneCounts[v.neighborhood] || 0) + 1;
  }

  const baseZones = [
    { name: 'Campus UL', base: 0 },
    { name: 'Tokoin', base: 0 },
    { name: 'Agoè Assiyéyé / Cacavéli', base: 0 },
    { name: 'Hédzranawoé', base: 0 },
    { name: 'Adidogomé', base: 0 }
  ];

  const mainZoneNewSum = baseZones.reduce((acc, z) => acc + (zoneCounts[z.name] || 0), 0);
  const otherZoneNew = Math.max(0, realCount - mainZoneNewSum);

  const dashboardRows = [
    [{ v: 'BAKKO LOME — SUIVI DES INSCRIPTIONS EN DIRECT', s: 1 }, { v: '', s: 1 }, { v: '', s: 1 }, { v: '', s: 1 }, { v: '', s: 1 }, { v: '', s: 1 }],
    [{ v: 'Indicateur', s: 2 }, { v: 'Valeur', s: 2 }, { v: 'Notes', s: 2 }],
    ['Capacité totale Pass VIP', { v: stats.totalSpots, s: 4 }, 'Plafond Membres Fondateurs'],
    ['Places prises de base', { v: 0, s: 4 }, 'Aucune base fictive : uniquement les vraies inscriptions'],
    ['Nouvelles inscriptions (temps réel)', { v: realCount, f: 'COUNTA(Inscriptions_VIP!A2:A1000)', s: 4 }, 'Calculé automatiquement depuis Inscriptions_VIP'],
    [{ v: 'Total places prises', s: 3 }, { v: totalClaimed, f: 'MIN(B3,B4+B5)', s: 5 }, { v: 'Actualisé automatiquement', s: 3 }],
    [{ v: 'Places restantes', s: 3 }, { v: remaining, f: 'MAX(0,B3-B6)', s: 5 }, { v: 'Avant clôture des places Fondateur', s: 3 }],
    ['Taux de remplissage', { v: fillRatio, f: 'B6/B3', s: 7 }, 'Pourcentage'],
    ['Demandes Commerçants', { v: merchants.length, f: 'COUNTA(Commercants!A2:A1000)', s: 4 }, 'Onglet Commercants'],
    [],
    [{ v: 'Quartier (Lomé)', s: 1 }, { v: 'Base', s: 1 }, { v: 'Nouveaux', s: 1 }, { v: 'Total en direct', s: 1 }, { v: 'Objectif', s: 1 }, { v: 'Progression', s: 1 }],
    ...baseZones.map((z, idx) => {
      const rowNum = 12 + idx;
      const newInZone = zoneCounts[z.name] || 0;
      const totalInZone = z.base + newInZone;
      return [
        z.name,
        { v: z.base, s: 8 },
        { v: newInZone, f: `COUNTIF(Inscriptions_VIP!E2:E1000,A${rowNum})`, s: 8 },
        { v: totalInZone, f: `B${rowNum}+C${rowNum}`, s: 4 },
        { v: 100, s: 8 },
        { v: totalInZone / 100, f: `D${rowNum}/E${rowNum}`, s: 6 }
      ];
    }),
    [
      'Autres quartiers',
      { v: 0, s: 8 },
      { v: otherZoneNew, f: 'MAX(0,COUNTA(Inscriptions_VIP!E2:E1000)-SUM(C12:C16))', s: 8 },
      { v: otherZoneNew, f: 'B17+C17', s: 4 },
      { v: 100, s: 8 },
      { v: otherZoneNew / 100, f: 'D17/E17', s: 6 }
    ],
    [
      { v: 'TOTAL', s: 3 },
      { v: 0, f: 'SUM(B12:B17)', s: 5 },
      { v: realCount, f: 'SUM(C12:C17)', s: 5 },
      { v: realCount, f: 'SUM(D12:D17)', s: 5 },
      { v: stats.totalSpots, s: 5 },
      { v: realCount / stats.totalSpots, f: 'D18/E18', s: 7 }
    ]
  ];

  const vipHeader = ['Date_Heure', 'Numero_Membre', 'Prenom', 'WhatsApp', 'Quartier', 'Code_Parrain', 'Parraine_Par', 'Bonus_FCFA', 'Statut']
    .map((h) => ({ v: h, s: 1 }));
  const vipRows = [
    vipHeader,
    ...vip.map((m) => [
      m.createdAt,
      '#' + String(m.memberNumber).padStart(4, '0'),
      m.firstName,
      m.phone,
      m.neighborhood,
      m.refCode,
      m.referredBy || '',
      { v: m.memberNumber <= stats.totalSpots ? 500 : 0, s: 8 },
      m.memberNumber <= stats.totalSpots ? 'Confirmé' : 'Confirmé (sans bonus)'
    ])
  ];

  const merchHeader = ['Date_Heure', 'Nom_Commerce', 'Categorie', 'Quartier', 'WhatsApp_Gerant', 'Statut']
    .map((h) => ({ v: h, s: 1 }));
  const merchRows = [
    merchHeader,
    ...merchants.map((m) => [
      m.createdAt,
      m.bizName,
      m.category,
      m.zone,
      m.phone,
      'En attente'
    ])
  ];

  const sheet1Xml = buildWorksheetXml({
    rows: dashboardRows,
    colWidths: [34, 16, 44, 18, 14, 16],
    merges: ['A1:F1']
  });

  const sheet2Xml = buildWorksheetXml({
    rows: vipRows,
    colWidths: [24, 18, 20, 20, 28, 18, 18, 14, 14],
    freezeRow: 1
  });

  const sheet3Xml = buildWorksheetXml({
    rows: merchRows,
    colWidths: [24, 28, 24, 26, 20, 14],
    freezeRow: 1
  });

  const contentTypesXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' +
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>' +
    '<Default Extension="xml" ContentType="application/xml"/>' +
    '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>' +
    '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' +
    '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' +
    '<Override PartName="/xl/worksheets/sheet3.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' +
    '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' +
    '</Types>';

  const rootRelsXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>' +
    '</Relationships>';

  const workbookXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">' +
    '<sheets>' +
    '<sheet name="Tableau_de_Bord" sheetId="1" r:id="rId1"/>' +
    '<sheet name="Inscriptions_VIP" sheetId="2" r:id="rId2"/>' +
    '<sheet name="Commercants" sheetId="3" r:id="rId3"/>' +
    '</sheets>' +
    '</workbook>';

  const workbookRelsXml =
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>' +
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>' +
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet3.xml"/>' +
    '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' +
    '</Relationships>';

  return buildZip([
    { name: '[Content_Types].xml', data: contentTypesXml },
    { name: '_rels/.rels', data: rootRelsXml },
    { name: 'xl/workbook.xml', data: workbookXml },
    { name: 'xl/_rels/workbook.xml.rels', data: workbookRelsXml },
    { name: 'xl/styles.xml', data: buildStylesXml() },
    { name: 'xl/worksheets/sheet1.xml', data: sheet1Xml },
    { name: 'xl/worksheets/sheet2.xml', data: sheet2Xml },
    { name: 'xl/worksheets/sheet3.xml', data: sheet3Xml }
  ]);
}

module.exports = { generateBakkoWorkbookBuffer };

