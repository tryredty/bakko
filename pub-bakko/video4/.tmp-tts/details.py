import json, sys
s = open(sys.argv[1], encoding="utf-8").read()
d, _ = json.JSONDecoder().raw_decode(s[s.index("\n{") + 1:])
codes = sys.argv[2].split(",")
def walk(o):
    if isinstance(o, dict):
        c = o.get("code") or o.get("rule")
        if c in codes and (o.get("severity") in (None, "error", "warning")):
            keep = {k: o[k] for k in ("severity", "time", "selector", "other", "otherSelector", "text", "otherText", "bbox", "message") if k in o}
            print(c, json.dumps(keep, ensure_ascii=False)[:420])
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(d)
