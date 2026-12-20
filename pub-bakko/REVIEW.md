# Review — pub BAKKO 16:9 (v2)

- Check : ok, 0 erreur. Il ne reste que deux avertissements sans effet : « logo.svg utilisé plusieurs fois » et « phone3d.html fait 372 lignes ».
- Images vérifiées : 0, 1.5, 3.6, 4.9, 6.6, 8.2, 9.4, 10.6, 11.6, 12.6, 13.6, 15, 16.2, 17.3, 19.6, 20.9, 22, 23.4, 24.9, 25.4, 27.4, 30.6, 32, 33.2, 34.6, 36, 37, 38.4, 40, 41, 42.5, 43.6, 45, 46.5 et 50.9 s.
- Téléphone : modèle glTF réel (bloc registry vfx-iphone-device), repeint en graphite. L'écran est du HTML vivant copié dans une texture (HTML-in-Canvas).
  Trois pièges, tous corrigés :
  - Le Chrome de rendu exige `content="drawable"` sur le canvas et `drawable` sur chaque écran.
  - La copie attend l'événement `paint` pendant le seek (`hf-seek` + `waitUntil`).
  - `render()` est branché sur le `onUpdate` de la timeline, pas sur celui d'un tween. Sinon l'écran affichait l'état du seek précédent.
- Corrigé après la 1re passe :
  - Des éléments cachés par `tl.set` à 0 restaient visibles sur la 1re image de chaque scène ; ils sont maintenant cachés hors timeline.
  - L'ouverture était statique pendant plus de 3 s.
  - « Retrait Mixx by Yas » restait trop peu à l'écran.
  - Deux whooshes se superposaient ; durées des effets ajustées.
  - Le kicker « Tous les jours, à Lomé » doublonnait « Lomé. ».
  - Le billet s'envolait trop lentement.
- À savoir : les écrans de l'app sont des illustrations fidèles au fonctionnement décrit sur le site, pas des captures de la vraie app (pas encore publique). « +50 F » est un montant d'exemple, affiché comme tel. Les prix des tickets (1 500 / 1 000 / 15 000 F) sont illustratifs.
- Voix : Google Gemini TTS, voix « Sulafat », style pub chaleureuse (audio_request_gemini.json).
  - 11 lignes ont été faites avec gemini-3.8-flash-tts. l06 et l07 viennent de gemini-3.8-flash-lite-tts, car le quota gratuit est de 10 requêtes par jour et par modèle.
  - Chaque ligne est normalisée à -16 LUFS (« il part » à -17,5).
  - Le temps des mots-clés est estimé à partir des pauses détectées dans l'audio (pas de modèle de transcription installé).
  - L'ancienne voix Denise est gardée dans assets/voice/denise/.
- Après la voix Google : trois textes restaient trop peu à l'écran (« − 17 500 F », « Mixx by Yas », « Même en espèces »). Corrigé ; le check ne remonte plus aucun avertissement.
- Son : mesuré, pas écouté.

## Version Reels (9:16)

- Fichier : renders/pub-bakko-reels-9x16.mp4 (1080 x 1920, 30 fps, 54 s). Projet : reels/, généré par generer_reels.py.
- Même voix, même minutage et mêmes écrans de téléphone que la 16:9. Les plans sont recomposés à la verticale : texte en haut, téléphone 3D centré en dessous, carte de fin empilée (logo, « bakko », accroche, bouton, bakko.win).
- Tous les textes restent dans la zone que TikTok, Instagram Reels et YouTube Shorts laissent libre (y 288-1248, x 120-888). Le check le vérifie : aucun avertissement.
- Les pièces d'or montent moins haut qu'en 16:9 pour ne pas cacher « montant d'exemple ».
- Pas de sous-titres complets : les mots-clés de la voix sont déjà à l'écran.
- Après une nouvelle voix : `python generer_scenes.py && python generer_reels.py`.

## v3 : voix plus rythmée, 500 places + bonus, vrais billets

- Fichiers : renders/pub-bakko-v3-16x9.mp4 et renders/pub-bakko-v3-reels-9x16.mp4 (45,4 s au lieu de 54 s).
- Voix : tout le texte en une seule requête Gemini (voix_prise_unique.py), au lieu d'une requête par ligne. Le débit et l'intonation restent continus d'une phrase à l'autre.
  - Les pauses de plus de 0,42 s sont ramenées à 0,3 s, puis la prise est normalisée à -16 LUFS.
  - Gemini transcrit chaque morceau de parole. Le texte est aligné mot à mot sur le script pour couper les 14 lignes et dater chaque mot.
  - Modèle utilisé : gemini-3.8-flash-lite-tts. Le quota gratuit du jour de 3.8 Flash et de 2.5 Pro était épuisé. Pour refaire avec 3.8 Flash : `python voix_prise_unique.py --install`, puis régénérer les deux formats.
  - Ancienne voix ligne par ligne gardée dans assets/voice/gemini_v2/.
- Texte : deux phrases au lieu d'une pour la liste d'attente.
  - « L'appli arrive bientôt à Lomé, mais il n'y a que cinq cents places pour le lancement. »
  - « Inscris-toi sur la liste d'attente : tu reçois cinq cents francs de bonus de départ, débloqués dès ton premier achat. »
  - Conforme aux conditions du site : +500 F pour les 500 premiers inscrits, débloqués au 1er achat validé chez un partenaire.
- Écran S7 : « 500 places. » sur « cinq cents places », vraie pièce de 500 F + tampon « +500 F de bonus de départ », puis la condition.
- Billets : le billet dessiné est remplacé par de vraies photos (1 000 F en ouverture ; liasse 10 000 / 5 000 / 1 000 F sur « même en espèces »).
  - Les photos ont été détourées et redressées, puis le liseré blanc du scan a été rogné.
  - Crédits : assets/img/billets/CREDITS.md. La photo du 1 000 F est en CC BY-SA 3.0 : il faut citer l'auteur dans la légende du post.
- Ouverture : la voix étant plus rapide, « Shawarma / Barbier / Baskets » s'empilent au lieu de se remplacer. Seul le total « − 17 500 F » s'affiche.
- Check : aucun avertissement sur les deux formats (lisibilité et zone sûre Reels compris).
- Son : mesuré, pas écouté.

## v4 : plus de peps, solde expliqué, musique qu'on sent

- Fichiers : renders/pub-bakko-v4-16x9.mp4 et renders/pub-bakko-v4-reels-9x16.mp4 (49,5 s).
- Voix : nouvelle voix Gemini « Laomedeia » (classée « upbeat »), consignes de jeu d'une vraie pub.
  - Arc émotionnel : complice au début, soupir sur « il part », curiosité sur « Et s'il revenait ? », explosion de joie sur « Voici Bakko ! », urgence sur les 500 places, sourire à la fin.
  - Gemini a comparé les deux prises à l'aveugle : énergie 9/10 et émotion 8/10 pour la nouvelle, contre 6/10 et 6/10 pour l'ancienne (Sulafat). Accent français jugé natif.
  - Modèle : gemini-3.8-flash-lite-tts (quota du jour épuisé pour 3.8 Flash et 2.5 Pro).
  - Découpage en lignes : temps mot à mot de Parakeet (transcription locale), alignés sur le script. La transcription Gemini par morceaux se décalait sur ce débit rapide.
  - Ancienne voix gardée dans assets/voice/v3_sulafat/.
- Texte, partie cashback, réécrite pour être claire :
  - « Ton solde grimpe à chaque achat. Dès deux cents francs, tu le convertis en forfait internet ou appel. »
  - « Et dès deux mille francs, tu retires ton argent sur Mixx ou Flooz ! »
  - Écran S5 refait : « Ton solde Bakko », compteur qui monte (+50, +70, +80 F), jauge à deux paliers. 200 F débloque « Forfait internet ou appel », 2 000 F débloque « Retrait Mixx by Yas ou Flooz ». Le téléphone affiche les mêmes soldes (200 F, puis 2 000 F).
  - Autres touches : « Et boum ! » avant le cashback, « Réserve ta place sur bakko point win ! » en appel final.
- Musique : amapiano 122 BPM du catalogue HeyGen, choisie par Gemini parmi trois (joie 10/10, adaptée aux jeunes de Lomé 10/10).
  - Elle est remontée sur les mesures : intro allongée d'une mesure pour que le drop tombe pile sur « Voici Bakko ! », puis pleine jusqu'à la fin, avec un fondu de 1,3 s.
  - Mixage dans HyperFrames (modifiable dans le Studio). Un passe-bas étouffe la musique pendant « l'argent part » et s'ouvre en montée sur « Et s'il revenait ? ». La musique est plus forte sous la voix qu'avant (environ 6 LU sous la voix au lieu de 17), avec un creux à 300 Hz et 2,6 kHz pour laisser passer la voix. Elle est pleine sur la carte finale.
  - Nouveaux effets : un riser avant la révélation et un impact grave sur « Voici Bakko ! ».
  - Mix complet écouté par Gemini : présence de la musique 8/10, voix 9/10, drop 8/10, énergie 8/10, aucun raccord audible.
  - Niveau final -13 LUFS, crête -1 dBFS.
- Check : aucun avertissement sur les deux formats.
- Son : jugé par mesures et par Gemini, pas écouté par un humain.

## v5 : retrait dès 10 000 F, bonus mieux dit

- Fichiers : renders/pub-bakko-v5-16x9.mp4 et renders/pub-bakko-v5-reels-9x16.mp4 (48,4 s).
- Retrait sur Mixx by Yas ou Flooz : dès 10 000 F au lieu de 2 000 F (voix, jauge du solde, carte « dès 10 000 F », écran du téléphone « Retirer 10 000 F »).
- Bonus : « Inscris-toi vite sur la liste d'attente, et tu reçois cinq cents francs de bonus de départ ! Ils sont débloqués dès ton premier achat. »
- Voix : nouvelle prise complète (même voix Laomedeia, mêmes consignes).
  - Remplacer seulement les deux phrases dans la prise v4 s'entendait : rythme différent au raccord, et « Mixx » dit « micro ». J'ai donc gardé une prise entière.
  - Le texte lu écrit « Mix » (l'écran garde « Mixx by Yas ») : la prononciation est maintenant correcte, d'après Parakeet et Gemini.
  - Gemini, comparaison à l'aveugle avec la v4 : énergie 9/10 contre 8/10, émotion 9/10 contre 8/10, phrase du bonus 9/10, aucun mot mal dit.
  - Prise v4 gardée dans assets/voice/v4_laomedeia/.
- « le QR posé à la caisse » reste 0,12 s de plus à l'écran (la voix est plus rapide).
- Check : aucun avertissement sur les deux formats.
- Attention : le site (index.html) annonce encore le retrait Mixx by Yas / Flooz « dès 2 000 FCFA » (4 endroits).
