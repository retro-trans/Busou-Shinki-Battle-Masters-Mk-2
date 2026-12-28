"""Git-safe copies of the translations. python tools/strip_jp.py
work/translation/en/{scripts,tables}/X.json -> X.en.json (keys are record ids, no Japanese). Fails if Japanese script is left in any value. textlib.load_en reads either form."""
import glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); JP = re.compile("[\u3040-\u30fa\u30fc-\u30ff\u3400-\u9fff\uff66-\uff9f]"); bad = 0
for p in sorted(glob.glob("work/translation/en/scripts/*.json") + glob.glob("work/translation/en/tables/*.json")):
    if p.endswith(".en.json"): continue
    d = json.load(open(p, encoding="utf-8")); s = json.dumps(d, ensure_ascii=False, indent=1); b = [k for k, v in d.items() if JP.search(v)]
    if b: print("ERROR: Japanese left in", p, b[:5]); bad = 1; continue
    open(p[:-5] + ".en.json", "w", encoding="utf-8", newline="\n").write(s + "\n")
print("done"); sys.exit(bad)
