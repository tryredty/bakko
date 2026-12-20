/**
 * Configuration BAKKO — Synchronisation Google Sheets
 *
 * GOOGLE_SHEET_URL  : tableau Google Sheets de suivi.
 * GOOGLE_SCRIPT_URL : URL Web App Google Apps Script (/exec).
 * SHOW_COUNTER_FROM : nombre de VRAIES inscriptions à partir duquel le compteur
 *                     « X / 1 000 places prises » s'affiche. En dessous, la page dit
 *                     simplement « 1 000 places Membre Fondateur », sans jauge.
 */
window.BAKKO_CONFIG = {
  GOOGLE_SCRIPT_URL: 'https://script.google.com/macros/s/AKfycby3uhhRRfP3NvQGbvhGCuS1X3B0fPK2etyz8BxBPt7kf4aH6jMgpSTfUzP4TDh-MFcEqA/exec',
  GOOGLE_SHEET_URL: 'https://docs.google.com/spreadsheets/d/1gnp2dTapBaByb2w_o6w5u5OrQEDTaxZezjDdvaji0cM/edit',
  SITE_URL: 'https://sitebakko.vercel.app/',
  TOTAL_SPOTS: 1000,
  BASE_CLAIMED: 0,
  SHOW_COUNTER_FROM: 50,
  POLL_INTERVAL_MS: 15000
};
