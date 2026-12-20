# Vidéo 3 v2 « Le calcul », en dialogue (9:16, 35,5 s)

Retour sur la v1 (monologue, 24,5 s) : « manque de peps, de dynamisme et d'enthousiasme ; il faut de l'émotion, de
l'authenticité, un mot en éwé, de l'engagement ». La v1 est gardée dans `.tmp-tts/v1/` et `assets/voice/v1_monologue/`.

## Voix
- Dialogue entre deux amis de Lomé, en une seule prise Gemini à deux voix (`dialogue_tts.py`), avec une émotion
  indiquée pour chaque réplique : Ama (Laomedeia, la voix de la vidéo 1) connaît Bakko ; Kossi (Puck) découvre ce
  qu'il dépense.
- Éwé : « Woézon ! » (bienvenue) en ouverture, « Akpé ! » (merci) en fin, chacun sous-titré à l'écran.
- Sans accent imité : la version avec accent africain a été refusée (« c'est pas trop ça »). Elle est gardée
  dans `assets/voice/v2_accent/` et `.tmp-tts/accent/`. Les voix parlent un français standard naturel ; seuls
  « Woézo » et « Akpé » sont dits à l'éwé.
- Prise 6 sur 3 nouvelles prises. Juge Gemini : énergie 7,5, émotion 8, clarté 9, naturel 8,5, aucun accent forcé.
  La prise 5 est écartée : Kossi y dit « Oh là là » au lieu de « Aïe aïe aïe ».
- « Akpé » : le « h » soufflé de l'attaque (0,05-0,16 s) est coupé et le « a » est gardé (vérifié par la mesure du
  voisement et par Parakeet, qui entend « A pee »).
- `serrer.py` :
  - blancs internes de plus de 0,16 s ramenés à 0,16 s (0,10 s dans le calcul) ;
  - tempo 1,06, et 1,12 pour le calcul ;
  - parole totale : 31,9 s.

## Rythme et son
- Amapiano de la vidéo 1 pris à son drop, donc à fond dès la première image, avec un « tap » du motif de fond sur
  chaque temps (122 BPM).
- « Et j'ai récupéré combien ? » : un scratch coupe la musique, puis 0,34 s de silence avant « Zéro. ».
- Fond rose pendant « Zéro / Aïe aïe aïe », sombre pour « Et si une partie te revenait ? », montée sonore, puis DROP
  sur « Avec BAKKO ! » : le fond devient vert et les billets explosent.
- Bruitages : boom, boing sur « Hein ?! » et « Dépôt ? », caisse, clac du tampon « JAMAIS », pop de message à chaque
  prise de parole.

## Image
- Bulles de dialogue en bas de la zone sûre : Ama en blanc à gauche, Kossi en jaune à droite. Chaque mot apparaît
  quand il est dit, et les mots forts sont surlignés dans la couleur de la personne qui parle.
- Au-dessus, ce dont on parle : compteur 0 → 912 500 F (« exemple : 2 500 F par jour »), « HEIN ?! », ticket
  (exemple), « × 365 », « 0 F », billets qui s'envolent puis reviennent, logo Bakko, Espèces / Mixx by Yas / Flooz,
  notification « +75 F, montant d'exemple », « Dépôt ? » barré par « JAMAIS », « C'est gratuit », bakko.win,
  « Inscription gratuite, 500 places seulement », la question, « Dis-le en commentaire ↓ », « Akpé ! ».
- Zooms rapides et secousses sur les mots forts.
- Règles de contenu respectées : aucun nom de plateforme concurrente, montants marqués « exemple », aucun taux de
  cashback inventé, aucun chiffre exact d'inscrits.
