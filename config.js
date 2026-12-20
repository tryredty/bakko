/**
 * Configuration BAKKO
 *
 * GOOGLE_SCRIPT_URL : URL Web App Google Apps Script (/exec) qui enregistre les inscriptions.
 *   Le lien de la feuille Google n'est volontairement PAS ici : ce fichier est public.
 * TOTAL_SPOTS : nombre de Membres Fondateurs (Pass VIP + bonus de 500 FCFA). Ces 500 places sont
 *   toutes prises : la page ne les propose plus, ce nombre sert seulement à reconnaître leur Pass.
 */
window.BAKKO_CONFIG = {
  GOOGLE_SCRIPT_URL: 'https://script.google.com/macros/s/AKfycby3uhhRRfP3NvQGbvhGCuS1X3B0fPK2etyz8BxBPt7kf4aH6jMgpSTfUzP4TDh-MFcEqA/exec',
  SITE_URL: 'https://www.bakko.win/',
  TOTAL_SPOTS: 500,
  POLL_INTERVAL_MS: 30000,
  // Mesure d'audience PostHog (clé publique de projet, faite pour être dans le navigateur).
  // Si ton tableau de bord PostHog est sur eu.posthog.com, mets 'https://eu.i.posthog.com'.
  POSTHOG_KEY: 'phc_sUxhH8K8VfF3MayupeLoyXPMF4MDeDPPbMUyZ52L9kis',
  POSTHOG_HOST: 'https://us.i.posthog.com'
};
