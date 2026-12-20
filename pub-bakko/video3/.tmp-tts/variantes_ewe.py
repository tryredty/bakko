import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import dialogue_tts as T
L = T.LINES
woe_a = ("Ama", "Wo-é-zo, mon frère ! Tu sais combien t'as dépensé cette année ?",
         "starts with the Ewe welcome « Wo-é-zo »: three distinct syllables wo / é / zo, the o round and open, warm, "
         "bright and proud, like a Lomé girl greeting her friend; then a teasing question, leaning in")
akpe = ("Ama", "Akpé !", "bright, punchy, smiling sign-off to the camera, energetic and warm, like waving goodbye; "
        "« Akpé » is Ewe for thank you, two syllables ak / pé, no laugh, no hesitation")
jobs = {"woe": [woe_a, L[1]], "akpe": [L[13], akpe]}
for name, lines in jobs.items():
    for k in (1, 2):
        T.synth(lines, os.path.join(T.TMP, f"var_{name}_{k}.wav"))
