/**
 * BAKKO — Correctif des numéros WhatsApp qui s'affichent « #ERROR! » dans la feuille.
 *
 * Cause : Google Sheets lit « +228 90 89 68 58 » comme une formule (le « + » commence un calcul,
 * les espaces le cassent). L'apostrophe ajoutée devant ne suffit plus à l'en empêcher.
 *
 * À ajouter comme NOUVEAU fichier dans le projet Apps Script, à côté de Code.gs.
 * Il utilise getSpreadsheet() qui est déjà dans Code.gs.
 */

/**
 * Réécrit le numéro de la dernière ligne ajoutée en texte brut.
 * À appeler juste après chaque appendRow (le verrou de doPost garantit que c'est bien la bonne ligne).
 * col : numéro de la colonne du téléphone (A = 1) : 4 pour Inscriptions_VIP, 5 pour Commercants.
 */
function ecrireNumeroTexte(sheet, col, formatted) {
  var cell = sheet.getRange(sheet.getLastRow(), col);
  cell.setNumberFormat('@').setValue(formatted);
  verifierNumeroTexte_(cell, formatted);
}

/** Dernier recours : si la cellule affiche encore une erreur, on y met ="+228 …", qui affiche le texte tel quel. */
function verifierNumeroTexte_(cell, formatted) {
  SpreadsheetApp.flush();
  if (/^#/.test(cell.getDisplayValue())) {
    cell.setFormula('="' + String(formatted).replace(/"/g, '') + '"');
  }
}

/**
 * À lancer UNE fois à la main (bouton Exécuter) : répare les numéros déjà cassés.
 * Le numéro tapé est encore caché dans la cellule (dans sa « formule »), on le récupère de là.
 * Le résultat s'affiche dans le journal d'exécution.
 */
function reparerNumerosWhatsApp() {
  var ss = getSpreadsheet();
  var cibles = [['Inscriptions_VIP', 4], ['Commercants', 5]];
  var rapport = [];

  cibles.forEach(function (cible) {
    var sheet = ss.getSheetByName(cible[0]);
    if (!sheet || sheet.getLastRow() < 2) return;
    var n = sheet.getLastRow() - 1;
    var range = sheet.getRange(2, cible[1], n, 1);
    var formules = range.getFormulas();
    var affiches = range.getDisplayValues();

    for (var i = 0; i < n; i++) {
      if (!/^#/.test(affiches[i][0])) continue; // numéro déjà lisible : on n'y touche pas
      var ligne = i + 2;
      var digits = String(formules[i][0] || '').replace(/\D/g, '');
      if (digits.length === 11 && digits.indexOf('228') === 0) digits = digits.slice(3);
      if (digits.length !== 8) {
        rapport.push(cible[0] + ' ligne ' + ligne + ' : impossible à retrouver (contenu : ' + (formules[i][0] || 'vide') + ')');
        continue;
      }
      var formatted = '+228 ' + digits.replace(/(\d{2})(?=\d)/g, '$1 ').trim();
      var cell = sheet.getRange(ligne, cible[1]);
      cell.setNumberFormat('@').setValue(formatted);
      verifierNumeroTexte_(cell, formatted);
      rapport.push(cible[0] + ' ligne ' + ligne + ' : réparé -> ' + formatted);
    }
  });

  Logger.log(rapport.length ? rapport.join('\n') : 'Aucun numéro cassé trouvé.');
}

/**
 * À lancer à la main : renumérote les membres dans l'ordre d'inscription (#0001, #0002…),
 * sans la base de départ de 224. Les codes parrain (BAK-RAI225…) ne changent pas : ils restent valables.
 */
function renumeroterMembres() {
  var lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    var sheet = getSpreadsheet().getSheetByName('Inscriptions_VIP');
    var n = sheet.getLastRow() - 1;
    if (n < 1) return;
    var rows = sheet.getRange(2, 1, n, 7).getValues();

    // Avant de changer les numéros : certains amis ont tapé le numéro de membre (#0225) au lieu du code.
    // On remplace ces numéros par le vrai code parrain, et on corrige les codes mal tapés (0 au lieu de O).
    var codeParAncienNumero = {};
    rows.forEach(function (r) {
      var num = String(r[1] || '').replace(/\D/g, '');
      if (num && r[5]) codeParAncienNumero[parseInt(num, 10)] = normalizeRefCode(r[5]);
    });
    var parrains = [];
    var parrainsCorriges = 0;
    rows.forEach(function (r) {
      var brut = String(r[6] || '').trim();
      var code = brut;
      if (/^#?\d{1,4}$/.test(brut)) {
        code = codeParAncienNumero[parseInt(brut.replace(/\D/g, ''), 10)] || brut;
      } else if (brut) {
        code = normalizeRefCode(brut);
      }
      if (code !== brut) parrainsCorriges++;
      parrains.push([code]);
    });

    var numeros = [];
    var k = 0;
    var changes = 0;
    for (var i = 0; i < n; i++) {
      if (String(rows[i][0] || rows[i][2] || rows[i][3]).trim() === '') {
        numeros.push([rows[i][1]]);
        continue;
      }
      k++;
      var num = '#' + ('000' + k).slice(-4);
      if (String(rows[i][1]) !== num) changes++;
      numeros.push([num]);
    }
    sheet.getRange(2, 2, n, 1).setValues(numeros);
    sheet.getRange(2, 7, n, 1).setValues(parrains);
    SpreadsheetApp.flush();
    Logger.log(k + ' membres, ' + changes + ' numéros changés, ' + parrainsCorriges +
      ' codes parrain corrigés. Prochain numéro : #' + ('000' + (k + 1)).slice(-4));
  } finally {
    lock.releaseLock();
  }
}

/**
 * À lancer à la main : refait l'onglet Tableau_de_Bord avec uniquement les vraies inscriptions.
 * Tout est en formules : le tableau se met à jour tout seul à chaque inscription.
 */
function reconstruireTableauDeBord() {
  var ss = getSpreadsheet();
  var sh = ss.getSheetByName('Tableau_de_Bord') || ss.insertSheet('Tableau_de_Bord');
  sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).breakApart();
  sh.clear();

  // Les formules sont écrites avec « ; » entre les arguments (feuille en français).
  // Si la feuille est en anglais, on remet des « , » : on le détecte avec une petite formule test.
  sh.getRange('A1').setFormula('=MAX(1,2)');
  SpreadsheetApp.flush();
  var virgule = sh.getRange('A1').getValue() === 2;
  function F(formule) { return virgule ? formule.replace(/;/g, ',') : formule; }

  var V = 'Inscriptions_VIP!';
  sh.getRange('A1').setValue('BAKKO LOMÉ — SUIVI DES INSCRIPTIONS EN DIRECT (vraies inscriptions uniquement)');
  sh.getRange('A1:G1').merge();
  sh.getRange('A3:C3').setValues([['Indicateur', 'Valeur', 'Notes']]);
  sh.getRange('A4:C10').setValues([
    ['Capacité totale Pass VIP', 500, 'Plafond Membres Fondateurs'],
    ['Inscriptions réelles', '', 'Lignes de l\'onglet Inscriptions_VIP'],
    ['Places restantes', '', 'Avant clôture des 500 places'],
    ['Taux de remplissage', '', ''],
    ['Inscriptions aujourd\'hui', '', 'Date du jour'],
    ['Inscrits venus par un parrain', '', 'Code parrain valide'],
    ['Demandes commerçants', '', 'Onglet Commercants']
  ]);
  sh.getRange('B5').setFormula('=COUNTA(' + V + 'A2:A)');
  sh.getRange('B6').setFormula(F('=MAX(0;B4-B5)'));
  sh.getRange('B7').setFormula(F('=IF(B4=0;0;B5/B4)'));
  // La date peut être une vraie date ou un texte « 2026-12-14 08:04:59 » : on gère les deux.
  sh.getRange('B8').setFormula(F('=ARRAYFORMULA(SUMPRODUCT(--(IFERROR(IF(ISNUMBER(' + V + 'A2:A);INT(' + V + 'A2:A);' +
    'DATEVALUE(LEFT(' + V + 'A2:A;10)));0)=TODAY())))'));
  sh.getRange('B9').setFormula(F('=ARRAYFORMULA(SUMPRODUCT((' + V + 'G2:G<>"")*(COUNTIF(' + V + 'F2:F;' + V + 'G2:G)>0)))'));
  sh.getRange('B10').setFormula('=COUNTA(Commercants!A2:A)');

  sh.getRange('A12:C12').setValues([['Quartier (Lomé)', 'Inscrits', 'Part']]);
  sh.getRange('A13').setFormula(F('=IFERROR(QUERY(' + V + 'E2:E;"select E, count(E) where E <> \'\' group by E order by count(E) desc label E \'\', count(E) \'\'";0);"")'));
  for (var r = 13; r <= 40; r++) {
    sh.getRange('C' + r).setFormula(F('=IF(B' + r + '="";"";B' + r + '/$B$5)'));
  }

  sh.getRange('E12:G12').setValues([['Top parrains (code)', 'Amis inscrits', 'Prénom du parrain']]);
  sh.getRange('E13').setFormula(F('=IFERROR(QUERY(' + V + 'G2:G;"select G, count(G) where G <> \'\' group by G order by count(G) desc limit 15 label G \'\', count(G) \'\'";0);"")'));
  for (var p = 13; p <= 27; p++) {
    sh.getRange('G' + p).setFormula(F('=IF(E' + p + '="";"";IFERROR(INDEX(' + V + 'C2:C;MATCH(E' + p + ';' + V + 'F2:F;0));"code inconnu"))'));
  }

  // Mise en forme
  sh.getRange('A1').setFontSize(14).setFontWeight('bold').setFontColor('#FFFFFF').setBackground('#0F172A');
  [sh.getRange('A3:C3'), sh.getRange('A12:C12'), sh.getRange('E12:G12')].forEach(function (r) {
    r.setFontWeight('bold').setFontColor('#FFFFFF').setBackground('#00A651');
  });
  sh.getRange('B4:B10').setFontWeight('bold').setHorizontalAlignment('center');
  sh.getRange('B7').setNumberFormat('0.0%');
  sh.getRange('C13:C40').setNumberFormat('0.0%');
  // Nombres entiers (sinon Sheets affiche parfois 144 en « 14400 % »).
  ['B4:B6', 'B8:B10', 'B13:B40', 'F13:F27'].forEach(function (a1) { sh.getRange(a1).setNumberFormat('0'); });
  sh.setColumnWidth(1, 260);
  sh.setColumnWidth(2, 90);
  sh.setColumnWidth(3, 260);
  sh.setColumnWidth(4, 30);
  sh.setColumnWidth(5, 170);
  sh.setColumnWidth(6, 110);
  sh.setColumnWidth(7, 170);
  SpreadsheetApp.flush();
  Logger.log('Tableau_de_Bord refait : ' + sh.getRange('B5').getDisplayValue() + ' inscriptions réelles.');
}
