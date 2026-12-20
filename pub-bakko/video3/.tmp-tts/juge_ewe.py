import base64, json, os, sys, urllib.request, time
T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(T)))
from voix_google import load_env
key = load_env()["GEMINI_API_KEY"]
parts = [{"text": "Tu es un directeur artistique togolais, de langue maternelle éwé, à Lomé. Pour une vidéo TikTok, "
          "compare des prises de la même comédienne. Groupe W : la phrase « Woézo, mon frère ! Tu sais combien t'as dépensé "
          "cette année ? » (Woézo = bienvenue en éwé, woezɔ). Groupe A : le mot de fin « Akpé ! » (merci en éwé). "
          "Pour chaque extrait : transcription, la prononciation du mot éwé sonne-t-elle juste pour un Loméen (note /10), "
          "énergie et chaleur (note /10), défauts. Puis désigne le meilleur extrait de chaque groupe. "
          "Réponds uniquement en JSON : {W: [{extrait, transcription, prononciation, energie, defauts}], A: [...], meilleur_W, meilleur_A}."}]
for g, name in (("W", "woe"), ("A", "akpe")):
    for k in (0, 1, 2):
        parts.append({"text": f"Extrait {g}{k} :"})
        parts.append({"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(open(f"{T}/{name}_{k}.wav", "rb").read()).decode()}})
body = {"contents": [{"role": "user", "parts": parts}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
for i in range(4):
    try:
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent",
              data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(req, timeout=240)); break
    except Exception as e:
        print("retry", str(e)[:80]); time.sleep(25)
txt = d["candidates"][0]["content"]["parts"][0]["text"]
open(f"{T}/juge_ewe.json", "w", encoding="utf-8").write(txt)
print(json.dumps(json.loads(txt), ensure_ascii=False, indent=1))
