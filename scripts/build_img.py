"""Writes data/img.js from scripts/images.json."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = json.load(open(os.path.join(R, "scripts/images.json"), encoding="utf8"))
js = [{"n": x["name"], "c": x["credit"], "cat": x.get("cat"), "q": x.get("q")} for x in d]
open(os.path.join(R, "data/img.js"), "w", encoding="utf8").write("// Built from scripts/images.json. Each picture belongs to exactly one question: the first one in its chapter that matches q.\nconst IMG = " + json.dumps(js, ensure_ascii=False) + ";\n")
