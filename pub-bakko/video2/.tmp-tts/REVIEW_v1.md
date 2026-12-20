# Review : vidéo 2 « C'est quoi le piège ? »

Checked against SPEC.md, on the snapshots (0 to 29.35 s) and on the render.

## Fixed during review
- s2: the « JAMAIS » stamp covered the « 0 F ». It now hits the bottom of the card, so « 0 F » stays readable under it.
- s2: the frame at 2.7 s showed only the logo. The card « Dépôt à faire : 0 F » now comes in at the start of the scene.
- s3: the banknotes covered the receipt total. Now the receipt is on the left and the banknotes on the right, with « Prix normal » between them. The payment chips (Espèces, Mixx by Yas, Flooz) come in on « comme d'habitude », so they are on screen 2 s instead of 0.3 s.
- s4: the commission coins landed on the Bakko logo. They now land on the corner of its tile.
- s4: « Bakko t'en reverse » and « une grande partie » are now one two-line caption. The second line lights up on the word, so the caption holds 1.4 s.
- s5: the « Ta semaine » receipt was enlarged (rows 34 px, « Récupéré 0 F » 54 px in red).
- s6: the neighbourhood stickers now appear on « Lomé » instead of « quartier », so they stay on 1.3 to 1.9 s.
- s8: the end card holds 2.6 s after the URL, and it repeats « +500 F à ton 1er achat ». The 1st-purchase condition stays readable even if s7 goes by fast.
- Every text is inside the TikTok safe zone (`check --safe-zone tiktok`: 0 warnings).

## Accepted
- `line_unread` on the kinetic captions (s1 to s7): each caption is the spoken sentence, shown on the word and gone on the next one. That is how they should read; holding them longer would put them out of sync with the voice.
- `duplicate_media_discovery_risk`: the same logo and coin images are used several times on purpose.

## Defaults this film still uses
- The bottom of the frame (below 1 250 px) is mostly empty on the light and green grounds. That is deliberate: TikTok's caption and handle cover it.

## After the first render
- s6: the counter showed « 276 » for one frame before counting from 0. It now starts at 0 (fixed and re-rendered).
- Trap snap checked frame by frame (0.40–0.90 s and 15.70–16.20 s): the hammer swings over its hinge, bounces once and pins the banknote.
- Mix: −13.4 LUFS integrated. Gemini, listening to the final mix, transcribed every word correctly over the music, including « Bakko » and « bakko point win ».
