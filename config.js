/**
 * Configuration BAKKO — Synchronisation Google Sheets & Excel
 *
 * 1. GOOGLE_SHEET_URL : Lien du tableau Google Sheets créé pour le suivi en direct.
 * 2. GOOGLE_SCRIPT_URL : URL Web App Google Apps Script (/exec) pour la synchro
 *    temps réel directe depuis n'importe quel hébergement statique.
 */
window.BAKKO_CONFIG = {
  GOOGLE_SCRIPT_URL: 'https://script.google.com/macros/s/AKfycby3uhhRRfP3NvQGbvhGCuS1X3B0fPK2etyz8BxBPt7kf4aH6jMgpSTfUzP4TDh-MFcEqA/exec',
  GOOGLE_SHEET_URL: 'https://docs.google.com/spreadsheets/d/1gnp2dTapBaByb2w_o6w5u5OrQEDTaxZezjDdvaji0cM/edit',
  TOTAL_SPOTS: 500,
  BASE_CLAIMED: 224,
  POLL_INTERVAL_MS: 15000
};

