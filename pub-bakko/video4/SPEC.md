# Vidéo 4 v2 : « Sans Bakko / Avec Bakko »

Scénario C, retenu par le porteur du projet : deux téléphones, les mêmes achats. Celui de gauche ne fait que payer. Celui de droite (Bakko) rend une part.

## Changements depuis la v1
La v1 est archivée dans `generer_v1.py`, `assets/screens_v1/`, `assets/voice_v1/` et `renders/bakko-video4-v1.mp4`.

Ce que le porteur du projet a demandé :
- plus d'enthousiasme et de peps ;
- que la « team gauche » donne nettement moins envie ;
- remercier pour les 500 places fondateurs, parties en moins de 3 jours ;
- dire clairement que les inscriptions continuent et qu'il y aura des lots à gagner pour les inscrits.

Conséquence : les 500 places sont prises, donc un nouvel inscrit n'a plus le bonus de 500 F. Il est retiré partout :
- dans l'exemple : 150 + 200 + 60 = 410 F, au lieu de 910 F ;
- dans les écrans, recapturés sans bonus fondateur ;
- dans l'appel à l'action.

## Format
- 1080 × 1920, 30 i/s, 39,0 s. La voix dure 37,1 s ; 1,9 s de fin laissent la boucle se faire.
- Zone sûre TikTok pour le texte : x 120 à 888, y 288 à 1248. Les sous-titres sont à y 1158–1240.
- Couches :
  - `bg` : le fond ;
  - `film` : téléphones, écrans, autocollants, voile gris, flash ;
  - `cap` : sous-titres mot à mot.
- Tout est généré par `generer.py`. Ne pas modifier les fichiers HTML à la main.

## Voix
- Laomedeia (Gemini TTS), prise 1 sur 3, en français standard, sans accent imité.
- Accélérée de 7 % par `accelerer.py` (atempo, hauteur conservée).
- Le jeu de la voix :
  - à gauche, blasée, plus lente, avec un « Même pas merci » boudeur et un « la tristesse » pince-sans-rire ;
  - à droite, explosive ;
  - « Et merci à vous » chaleureux.
- Note du juge pour la prise 1 : énergie 9, émotion 9, clarté 10, naturel 8,5, envie de s'inscrire 9. Texte respecté au mot près.
- Neuf répliques (`voix.py`) dans `assets/voice/l01..l09.wav`. Le minutage au mot est dans `audio_meta.json` (`realigner.py`, puis `accelerer.py`).

## Musique et sons
- Musique : amapiano à 112 BPM (catalogue HeyGen, `bgm_002`). Elle boucle sur 8 mesures, calée sur les temps, au-delà des 30 s du morceau.
- Étouffée (passe-bas à 420 Hz) pendant « À gauche… je paie », puis pendant « Et à gauche ? Toujours zéro… ».
- Coupée sur « et rien » (6,56 s), avec un tape stop.
- Repart sur « hop » (11,41 s), à partir d'un temps fort du morceau (5,31 s dans le fichier source).
- Volume 0,55 sous la voix, 0,65 après le « hop », 0,95 pendant la fin. EQ puis limiteur.
- Sons, côté gauche :
  - boing mou sur « rien » ;
  - boom grave sur « Toujours zéro » ;
  - trombone triste « wah wah wah waaah » sur « la tristesse » (`sad.wav`, synthétisé par `sad.py`) ;
  - boing sur « zéro » au bilan et sur « team gauche ».
- Sons, côté droit :
  - riser vers le « hop », puis impact, pièces et tiroir-caisse sur le « hop » ;
  - tintement sur +200 et sur +60 ;
  - impact, pièces et tiroir-caisse sur 410 ;
  - clic et notification sur le forfait.
- Sons, fin :
  - impact et pièces sur « merci » ;
  - riser court sur la barre des places, boom sur « COMPLET » ;
  - pop sur bakko.win, tiroir-caisse et pièces sur « lots ».

## Téléphones
- Maquette en CSS : cadre de 418 × 916 « px appli » mis à l'échelle 0,9, soit 376 × 824. Barre d'état à 19:24 et encoche.
- Gauche : x 148 ; droite : x 556 ; haut : y 470. La caméra zoome à 1,38 sur un téléphone à la fois.
- Gauche : une appli de paiement générique, sans marque, en gris ardoise : Payer, puis Paiement envoyé (Récupéré 0 F), puis le récapitulatif du jour (dépensé 6 000 F, récupéré 0 F).
- Droite : les vrais écrans de la démo Bakko, sans bonus fondateur, capturés à 1170 × 2532 (`capture/capture.mjs`), plus trois séquences filmées (gain1, barbier-gain, jus-gain).

## Ce qui rend la gauche triste
- Un voile ardoise (`#veil`) sur toute l'image pendant les moments « à gauche ».
- L'écran gauche grisé (`#L-grey`).
- Le téléphone gauche qui s'affaisse (il descend et penche) sur « Même pas merci », « la tristesse », « zéro » et « team gauche ».
- Les autocollants gris « +0 F » et « Toujours 0 F », qui tombent.
- Les mots perdus surlignés en gris dans les sous-titres : 2 500 F, rien, merci, 0 F, tristesse, gauche.

## Ce qui rend la droite excitante
- Un flash blanc et une secousse sur le « hop » et sur 410.
- Une pluie de pièces Bakko.
- Les autocollants dorés +150, +200, +60 et 410 F.
- Un halo vert derrière le téléphone droit.
- Le fond qui vire au vert à 410.

## Déroulé
| Réplique | Ce qu'on voit |
|---|---|
| l01 « Même shawarma… » | Photo du shawarma et « Même shawarma » dès la 1re image. Les deux téléphones montent. Sur « un seul », le droit s'allume et le gauche grisonne. |
| l02 « À gauche… et rien. Même pas merci. » | Zoom à gauche, voile, musique étouffée. Tap sur Payer, puis « Paiement envoyé ». Sur « rien » : la musique coupe et « +0 F » tombe. Sur « merci » : le téléphone s'affaisse. |
| l03 « À droite… hop ! 150 » | Zoom à droite, billets et « Payé en espèces ». Scanner (comptoir, chevalet QR), montant 2 500 F, Envoyer, séquence « Achat validé ». Sur le « hop » : flash, secousse, pièces, « +150 F », la musique repart. |
| l04 barbier, jus | Retour aux deux téléphones. À gauche −2 500 puis −1 000, avec un « +0 F » gris à chaque fois. À droite les séquences +200 et +60. Compteur Avec Bakko : 150 → 350 → 410 F. |
| l05 « Et à gauche ? Toujours zéro… la tristesse. » | Gros plan à gauche, voile, musique étouffée, « Toujours 0 F ». Le téléphone coule et le trombone triste joue. |
| l06 bilan | Récap gris et gros « 0 F » à gauche, « Mes gains 410 F » à droite. Sur « quatre cent dix » : fond vert, flash, pièces, gros « 410 F ». Puis zoom sur le forfait internet 200 F, tap, notification « Forfait internet activé · 200 F · payé avec tes gains ». |
| l07 « Merci à vous… » | Les téléphones tombent. « Merci ! » et des pièces. La carte « Places fondateurs » se remplit jusqu'à 500 / 500. « COMPLET » claque sur « parties », puis « en moins de 3 jours ». |
| l08 « Les inscriptions continuent… » | « Les inscriptions continuent ! », « bakko.win », « L'appli arrive bientôt », puis « Des lots à gagner pour les inscrits » avec une icône cadeau et des pièces. |
| l09 « Team gauche ou team droite ? » | Les deux téléphones reviennent : gauche gris (0 F), droite sur l'accueil (410 F). « Team gauche » tombe de travers, « Team droite » claque avec des pièces. « Dis-le en commentaire ↓ », puis la pause de fin. |

## Honnêteté
- La mention « Aperçu de l'app · boutiques, taux et montants d'exemple » est affichée pendant les vues à deux téléphones et pendant la fin.
- Les taux sont ceux de la démo : 6 %, 8 % et 6 %. Le calcul : 150 + 200 + 60 = 410 F. Il n'y a plus de bonus de bienvenue.
- Les affirmations viennent de la FAQ du site ou du porteur du projet :
  - l'appli arrive bientôt (FAQ) ;
  - les forfaits dès 200 F (FAQ) ;
  - 500 places fondateurs parties en moins de 3 jours (porteur du projet) ;
  - les inscriptions continuent et des lots sont à gagner pour les inscrits (porteur du projet). La vidéo ne donne aucune valeur de lot.
- Aucun nombre d'inscrits au-delà des 500 places, aucun numéro de carte membre. Le faux numéro de démo est masqué en « 90 •• •• •• ».

## Images et crédits
- Écrans et photos (shawarma, comptoir) : application Bakko.
- Billet de 1 000 F CFA : Nicholas Gemini, CC BY-SA 3.0. Le crédit va dans la légende du post.
- Pièce de 500 F : CC0.
- Icône cadeau : Lucide (ISC).
