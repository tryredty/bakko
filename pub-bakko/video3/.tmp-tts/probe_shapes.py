import json, sys, urllib.request, urllib.error, base64, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import dialogue_tts as T
secret = T.key()
P = T.PROBE
def try_shape(name, content, extra_cfg=None):
    body = {"model": T.MODEL, "input": [{"type": "user_input", "content": content}],
            "response_format": {"type": "audio", "mime_type": "audio/wav"},
            "generation_config": {"speech_config": [{"voice": v, "speaker": s} for s, v in T.VOICES.items()]}, "store": False}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", data=json.dumps(body).encode(),
          method="POST", headers={"Content-Type": "application/json", "x-goog-api-key": secret})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            p = json.load(r)
        a = [c for st in p.get("steps", []) if st.get("type") == "model_output" for c in st.get("content", []) if c.get("type") == "audio"]
        if a:
            open(f".tmp-tts/probe_{name}.wav", "wb").write(base64.b64decode(a[0]["data"]))
        print(name, "OK", p.get("status"), len(a)); return True
    except urllib.error.HTTPError as e:
        print(name, e.code, e.read().decode()[:300].replace(secret, "[k]")); return False
st = {"type": "speech_metadata", "style": "lively friends"}
shapes = {
 "a_speaker_field": [{"type": "text", "text": t, "speaker": s} for s, t in P],
 "b_annot_speaker": [{"type": "text", "text": t, "annotations": [{"type": "speech_metadata", "speaker": s}]} for s, t in P],
 "c_annot_speaker_type": [{"type": "text", "text": t, "annotations": [{"type": "speaker", "speaker": s}]} for s, t in P],
}
for n, c in shapes.items():
    if try_shape(n, c): break
