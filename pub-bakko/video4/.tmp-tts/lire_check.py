import json, sys
from collections import Counter
s = open(sys.argv[1], encoding="utf-8").read()
d, _ = json.JSONDecoder().raw_decode(s[s.index("\n{") + 1:])
print("ok", d.get("ok"))
items = []
def walk(o):
    if isinstance(o, dict):
        if "severity" in o and ("code" in o or "rule" in o): items.append(o)
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(d)
print(Counter((i.get("severity"), i.get("code") or i.get("rule")) for i in items))
skip = set(sys.argv[2:])
for i in items:
    c = i.get("code") or i.get("rule")
    if i.get("severity") in ("error", "warning") and c not in skip:
        print(i.get("severity"), c, "|", str(i.get("message"))[:280])
