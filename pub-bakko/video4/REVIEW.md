# Vérification : vidéo 4 v2 « Sans Bakko / Avec Bakko »

## Vérification automatique
- `check --safe-zone tiktok` : ok, sans erreur.
- Avertissements restants, tous voulus :
  - `outside_safe_zone` : textes des écrans du téléphone qui sort du cadre pendant les gros plans ;
  - `line_unread` : petits textes de l'interface du téléphone, vus en passant ;
  - `nested_media_start_basis_ambiguous` : les séquences vidéo sont dans la composition `film`, qui commence à 0, donc le temps local est égal au temps global ;
  - `duplicate_media_discovery_risk`, `composition_file_too_large`, `text_below_floor` : l'interface de l'appli est petite par nature.
- Autocollants et sous-titres : marqués `data-layout-allow-overlap`, parce qu'ils passent volontairement par-dessus les écrans.

## Voix
- Trois prises Gemini jugées. La prise 1 est retenue : énergie 9, émotion 9, clarté 10, naturel 8,5, envie de s'inscrire 9, texte exact.
- La prise 3 était plus plate (naturel 7,5). La prise 2 avait un « je paie… et rien » moins blasé.
- La voix est accélérée de 7 % : 38,7 s ramenées à 36,1 s de parole, pour plus de rythme.

## Corrections faites après la lecture des images
1. Plusieurs textes restaient trop peu de temps à l'écran pour être lus. Ils ont été allongés :
   - la notification « Forfait internet activé » arrive 0,2 s plus tôt ;
   - « en moins de 3 jours » arrive dès « parties » ;
   - « L'appli arrive bientôt » arrive juste après « bakko.win » ;
   - le bloc « Merci / Places / COMPLET » reste 0,25 s de plus.
2. Les téléphones qui tombent pendant le remerciement dépassaient encore en bas de l'image. Ils descendent maintenant à y +1850, entièrement hors du cadre.

## Moments clés regardés
0,4 s (accroche), 2,9 s (deux téléphones, « un seul »), 6,2 s (gauche, voile), 7,3 s (+0 F, « rien »), 8,4 s (« Même pas merci », téléphone affaissé), 9,6 s (espèces), 10,9 s (scanner), 18,2 s et 19,4 s (« Toujours 0 F », « la tristesse »), 21,6 s (0 F), 22,7 s (410 F sur fond vert), 24,8 s (forfait 200 F activé), 26,4 s, 27,6 s et 28,6 s (Merci, 500 / 500, COMPLET, 3 jours), 30,4 s et 31,6 s (inscriptions, bakko.win), 35,3 s, 36,4 s et 38,8 s (team gauche ou droite, dernière image).

## Snapshot et séquences vidéo
L'outil `snapshot` sort parfois une image vide (l'état de départ) : ici à 12,8, 15,3, 16,6 et 33,2 s. Ces instants sont vérifiés dans le MP4 rendu (voir plus bas).

Images extraites du MP4 rendu : 11,6, 12,8, 14,6, 15,3, 15,6, 16,5, 16,6, 17,2, 33,2, 34 et 38,9 s. Toutes sont correctes : séquences de l'appli qui jouent, pièces, autocollants, sous-titres. Le défaut vient de l'outil d'aperçu, pas du rendu.

## Correction faite après la lecture du MP4
Le second « +0 F » gris (jus) cachait « −1 000 F » sur le téléphone gauche. Il est déplacé sur la ligne « Récupéré » (y 955) : le montant payé se lit, et le zéro tombe là où on n'a rien récupéré.

## Rendu
- `renders/bakko-video4-v2-9x16.mp4` : 1080 × 1920, 30 i/s, 39,0 s, 16,8 Mo, rendu en 2 min 36 s.
- Son : −13,0 LUFS intégrés, crête à −1,0 dBFS, LRA 4,6 LU.
- Juge Gemini sur le mix final : pas disponible (délai dépassé, puis erreur 503, service surchargé). La prise de voix avait été jugée avant le montage (énergie 9, émotion 9, clarté 10, naturel 8,5, envie 9, texte exact).
