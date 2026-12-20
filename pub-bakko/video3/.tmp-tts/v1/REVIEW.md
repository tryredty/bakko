# Revue vidéo 3

- `check --safe-zone tiktok` : ok, 0 erreur. Avertissements acceptés : `line_unread` sur les sous-titres calés sur la voix ;
  `dead_stretch` 4,6–8,0 s faux positif (les lignes du ticket apparaissent sur chaque mot, mais le ticket est exclu de l'analyse) ;
  `duplicate_media_discovery_risk` (billets répétés).
- Corrigé après les images : « 0 F » rouge rentré dans la zone sûre ; « exemple » sur fond blanc (contraste) ; les billets
  sortent sous le compteur (masque en dégradé) et disparaissent avant « Récupéré » ; les billets qui reviennent arrivent par
  le bas, plus par-dessus le texte ; interligne de « et une partie / te revient » ; « Inscription gratuite » au lieu d'une
  2e « jamais de dépôt ».
- Vérifié sur le rendu : silence de la musique 11,7–12,1 s, drop à 13,04 s (le cercle vert part des billets), fin tenue 1,7 s.
- Son : −12,8 LUFS intégré, crête −1,0 dBFS. Gemini a transcrit le mix mot pour mot, sans problème (énergie 8,5, clarté 9,5).
- Rendu : `renders/bakko-video3-calcul-9x16.mp4`, h264 + aac, 1080×1920, 24,5 s, 6,8 Mo.
