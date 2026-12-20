# Vidéo 2 : « C'est quoi le piège ? » (TikTok 9:16)

GOAL:    the viewer who asked « c'est quoi le piège ? » feels reassured ("no deposit, ever"), then stung
         ("the real trap is spending without getting anything back"), then wants in ("276 people in Lomé already, my neighbourhood too")
         and goes to bakko.win.
OUTPUT:  HyperFrames, 1080 x 1920, 30 fps. Post it as a reply to the comment « c'est quoi le piège ».
TIME:    29.0 s x 30 = 870 frames. Music 140 BPM (beat 0.4287 s = 12.9 frames); the drop lands at 19.70 s, on « Déjà ».
SOUND:   Gemini voice Laomedeia, one take (voix.py, realigner.py). HeyGen amapiano track 8225d0d0, spliced (track 0→16.3 then 10.3→):
         full energy from 0 s with no muffled intro; lowpass at 500 Hz from 15.5 s (« Le vrai piège ? »); the track's own
         silence lands on « …rien récupérer »; the drop at 19.70. Trap snap on each « piège », stamp boom on « Jamais. », ding on the cashback,
         impact on the drop, pops on the neighbourhood stickers.
LOOK:    Bakko world: ground #F8FAFC or green #00D26A, ink #0F172A, grey #64748B; gold #FACC15 only on the 500 F coin;
         red #EF4444 only in the « vrai piège » shot (the 0 F recovered). Ink ground only for the twist (15.49–19.70), filled edge to edge.
         Display: Outfit 900, 110–190 px, tracking −4.5 %, line-height 0.92, left-aligned at x 130.
         Receipts: JetBrains Mono 24–34 px. Shadows: 0 24px 40px rgba(15,23,42,.22).
OBJECTS: a wooden mousetrap (pine base with grain and a visible thickness, steel U-shaped hammer, two coiled springs, a holding bar,
         a bait pedal), tilted 52° in 3D so the hammer really swings over its hinge; real BCEAO banknotes and a real 500 F coin
         (Wikimedia, credits in assets/img/billets/CREDITS.md); a shop till receipt; a striped-awning shop; the Bakko logo tile;
         a phone notification card « Cashback reçu » (amount marked « exemple »); neighbourhood stickers with the real counts.
MOTION:  enter power3.out / expo.out 0.22–0.4 s; snaps power4.in 0.09 s then back.out; stamps scale 2.4 → 1 in 0.12 s + 0.25 s frame shake
         (±10 px, seeded); kinetic captions swap on the spoken word (out 0.12 s, in 0.2 s); titles never move once landed.
SHOTS:   s1 0.00–2.26   green. Comment bubble « C'est quoi le piège ? » + armed trap with a 1 000 F note as bait already on frame 0.
                         SNAP at 0.60 (« piège »). « T'as raison de te méfier. »
         s2 2.26–6.13   white. bakko logo punches in on « Bakko »; captions « Tu ne déposes / jamais / un seul franc. »;
                         card « Dépôt à faire : 0 F »; stamp « JAMAIS » at 5.46.
         s3 6.13–9.20   green. Receipt prints (shawarma 1 500 F, « prix normal »); « Même prix. » « Même en espèces. »;
                         real banknotes + chips Espèces · Mixx by Yas · Flooz on « espèces ».
         s4 9.20–15.49  white. Shop → (commission, 3 coins) → Bakko → 2 coins down → notification « Cashback reçu +75 F (exemple) »
                         on « téléphone ». Captions follow the voice.
         s5 15.49–19.70 ink. « Le vrai piège ? » + the trap snaps again (callback). Long receipt of daily spending prints line by line,
                         total « Récupéré : 0 F » in red on « rien récupérer ». Slow push-in; music filtered then silent.
         s6 19.70–22.92 green, DROP. Counter 0 → 276 « inscrits à Lomé. »; « T'es de quel quartier ? » + 7 stickers (real counts).
         s7 22.92–25.34 white. « 500 places » + bar 276/500 (224 left); real 500 F coin flips in: « +500 F offerts, débloqués à ton 1er achat ».
         s8 25.34–29.00 green. Logo tile, « Réserve ta place », bakko.win typed, « Gratuit · sans dépôt », « Ton quartier en commentaire ».
TRUTH:   only claims from the site FAQ: no deposit ever, no fee, pay as usual (cash, Mixx by Yas, Flooz), merchants pay a commission
         and Bakko returns a large part, 500 F bonus unlocked at the first purchase, 500 places. No cashback rate. Amounts marked « exemple ».
         Never name CBC. No commenter name or avatar.
BANNED:  site photos; flat CSS phone; dark void with small floating things; glow, bloom, particles; purple/blue gradients; three cards in a row;
         logo docked in a corner; text that moves while read; everything fading up at once; muffled music intro.
QA:      0.0 (thumbnail reads: bubble + armed trap), 0.7 (snap), 2.6 (logo), 5.6 (stamp), 8.9 (cash + chips), 11.0 (commission),
         15.2 (notification), 16.0 (twist + snap), 19.2 (0 F red), 20.8 (counter), 22.7 (stickers), 24.8 (coin), 28.0 (end card).
         Every text inside 288–1248 px down, 120–888 across (120–780 below 840).
