# Revue, vidéo 3 v2 (dialogue)

- `check --safe-zone tiktok` : ok, 0 erreur. Avertissements restants : `duplicate_media_discovery_risk`
  (accepté), et une info `text_occluded`, voulue (le tampon « JAMAIS » chevauche « Dépôt ? » barré).
- Images vérifiées sur le rendu :
  - 0 s : « Cette année, t'as dépensé : 0 F » visible dès la première image ;
  - 0,3 s : « Woézon ! » ;
  - 5,8 s : « HEIN ?! » et 912 500 F en rouge ;
  - 11,6 s : 912 500 F et les billets ;
  - 14,3 s : « 0 F » sur fond rose ;
  - 17,25 s : envol dans l'ordre, sans chevauchement ;
  - 20 s : fond sombre et billets qui reviennent ;
  - 20,7 s : drop vert et logo ;
  - 22,8 s : moyens de paiement ;
  - 26,4 s : « Dépôt ? » barré et « JAMAIS » ;
  - 33 s : la question ;
  - 36,5 s : « Akpé ! », bakko.win et « Dis-le en commentaire ».
- Corrigé pendant la revue :
  - les bulles étaient toutes visibles en même temps (sélecteur sans `#`) ;
  - le fond sombre ne s'affichait pas (animation de couleur remplacée par des calques) ;
  - les billets recouvraient le total ;
  - l'envol des montants se croisait ;
  - le tampon cachait « Dépôt ? » ;
  - des textes de fin étaient trop courts.
- Son :
  - −12,5 LUFS intégré, crête −1,0 dBFS ;
  - juge Gemini sur le mixage final : énergie 9,5, émotion 9, clarté 9,5, naturel 9, envie de s'inscrire 9,
    verdict « prise validée pour diffusion » ;
  - deux remarques : Kossi dit « aïe » 5 fois au lieu de 3, et la fin de « beaucoup » est un peu rapide.

## Mise à jour : voix sans accent (prise 6)
- `check --safe-zone tiktok` : ok, 0 erreur. Il ne reste que `duplicate_media_discovery_risk`.
- Corrigé pendant cette revue :
  - les zooms rapides limités à 1,06, centrés à x = 300, pour que les textes calés à gauche restent dans la zone
    sûre ;
  - « HEIN ?! » décalé à gauche (son bord droit dépassait 888 px) ;
  - « Dépôt ? » décalé de 15 px ;
  - « 500 places seulement » affiché plus tôt ;
  - la carte d'inscription et la question ne se superposent plus.
- Son : −12,7 LUFS, crête −1,0 dBFS. Le mixage final n'a pas été jugé par Gemini (quota du jour atteint). Parakeet
  confirme le texte de la fin et « Akpé » entier.
