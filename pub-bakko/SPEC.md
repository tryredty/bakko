GOAL:    le spectateur retient « je paie comme d'habitude à Lomé, et une partie de mon argent revient sur mon téléphone », puis s'inscrit sur la liste d'attente du lancement (bakko.win).
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps ; version Reels 1080 x 1920 dans reels/ (generer_reels.py), textes dans la zone sûre TikTok/Reels/Shorts
TIME:    ~49,5 s (voix off + 2,6 s de carte finale ; les bornes des plans ci-dessous bougent avec la voix). La voix off est l'horloge : generer_scenes.py recalcule tout le minutage à partir des fichiers assets/voice/lXX.wav (et des temps de chaque mot si audio_meta.json existe).
VOICE:   Google Gemini TTS, voix Laomedeia (« upbeat »), UNE prise pour tout le texte, jouée comme une pub (voix_prise_unique.py). Découpée en 14 lignes avec les temps mot à mot de Parakeet (transcription locale). Durée 46,5 s.
MUSIC:   amapiano 122 BPM du catalogue HeyGen (assets/audio/amapiano_7777523a.wav), remontée sur les mesures par generer_scenes.py (musique_v4.wav) : drop pile sur « Voici Bakko ! », étouffée avant, pleine sur la carte finale.
BILLETS: vraies photos de billets et pièce BCEAO dans assets/img/billets/ (sources et licences dans CREDITS.md).
LOOK:    fond #F8FAFC et monde vert #00D26A ; encre #0F172A ; gris #64748B pour les accroches.
         Or #FACC15 rationné : pièces 3D du cashback et tampon « +500 F offerts ».
         Outfit 900, titres 140-240 px, tracking -4,5 % ; accroches Outfit 600 44 px. Tickets en JetBrains Mono.
         Aucune photo d'illustration du site (demande explicite) : tickets de caisse, billet 1 000 FCFA stylisé, vrai iPhone 3D.
OBJECTS: billet 1 000 FCFA (l'objet porteur), tickets de caisse thermiques, iPhone 3D réel (glTF, finition graphite) avec écran HTML vivant, pièces d'or 3D, logo Bakko.
MOTION:  entrées expo.out / power3.out 0,25-0,5 s ; téléphone power3.out 0,9 s, tour complet 1,15 s ; sorties flou 10 px 0,12-0,2 s.
SHOTS:   S1 0-9,9      « Chaque jour » : Lomé → Shawarma → Barbier → Baskets ; un ticket imprimé par lieu ; compteur « Dépensé aujourd'hui » ; le billet s'envole : « Parti. »
         S2 9,9-13,2   le billet revient (« Et si… ») ; « Voici Bakko » : il devient le logo, inondation verte, wordmark.
         S3 13,2-21,6  feuille blanche ; l'iPhone 3D entre : Paie (espèces, Mixx, Flooz) → Scanne (chevalet QR, ligne de scan) → Validé (anneau + coche).
         S4 21,6-24,8  inondation verte depuis le téléphone ; le billet plonge dans l'écran ; « +50 F » et pluie de pièces 3D (montant d'exemple).
         S5 24,8-31,7  le téléphone fait un tour (on voit le dos) ; 200 F → forfait internet / appel ; 2 000 F → retrait Mixx / Flooz.
         S6 31,7-35,3  whip ; « 100 % gratuit. » « Zéro abonnement. Zéro carte bancaire. » « Même en espèces. »
         S7 35,3-43,1  iris ; « L'app arrive. » → « 500 places. » + « +500 F offerts » ; le formulaire de liste d'attente se remplit → « Ta place est réservée » (Pass VIP #0225).
         S8 43,1-51,2  inondation verte ; lockup bakko ; « Ton argent revient. » ; bouton « Rejoins la liste d'attente » ; bakko.win.
BANNED:  photos du site, téléphone plat dessiné en CSS, vide sombre, glow/particules, dégradés violets, trois cartes en ligne, logo docké dans un coin, titres qui dérivent.
QA:      0 s (vignette lisible), 3,6, 9,4, 12,6, 17,3, 20,9, 23,4, 25,4, 27,4, 30,6, 33,2, 38,4, 40, 42,5, 46,5, 50,9.
