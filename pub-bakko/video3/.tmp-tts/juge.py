"""Fait écouter une prise à Gemini : transcription française mot à mot + avis sur le jeu (clé jamais affichée)."""
import base64
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from voix_google import load_env  # noqa: E402

path = sys.argv[1]
script = open(sys.argv[2], encoding="utf-8").read()
key = load_env()["GEMINI_API_KEY"]
prompt = (
    "Tu es directeur artistique voix pour une pub TikTok en français destinée aux jeunes de Lomé (Togo). "
    "Écoute la prise jointe. 1) Transcris-la mot à mot en français, sans corriger (nombres en lettres). "
    "2) Compare au texte prévu ci-dessous et liste chaque mot mal prononcé, avalé ou différent "
    "(attention à « Bakko », « Mix », « Flooz », « bakko point win », « cinq cents », « deux cents »). "
    "3) Pour chaque ligne, dis en quelques mots si l'émotion demandée passe. "
    "4) Donne des notes sur 10 : energie, emotion, clarte, naturel, envie_de_s_inscrire. "
    "Réponds uniquement en JSON : {transcription, problemes: [..], lignes: [{ligne, avis}], notes: {...}, verdict}.\n\n"
    "Texte prévu et émotion voulue :\n" + script
)
body = {"contents": [{"role": "user", "parts": [
    {"text": prompt},
    {"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(open(path, "rb").read()).decode()}}]}],
    "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
req = urllib.request.Request(
    "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent",
    data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"})
d = json.load(urllib.request.urlopen(req, timeout=240))
txt = d["candidates"][0]["content"]["parts"][0]["text"]
print(json.dumps(json.loads(txt), ensure_ascii=False, indent=1))
