// Prints, as JSON, every Arabic sentence the app can speak, with the clip name for each.
const fs = require("fs"), path = require("path"), root = path.join(__dirname, "..");
const VT = require(path.join(root, "voice-text.js"));
const src = fs.readFileSync(path.join(root, "data/ar.js"), "utf8") + "\nmodule.exports=AR;";
const m = { exports: {} }; new Function("module", src)(m); const AR = m.exports;
const out = new Map(), add = s => { const c = VT.clean(s); if (c) out.set(VT.key(c), c); };
// Fixed phrases: keep in step with T.ar.spoken and T.ar.ans in src.html
const numbers = ["واحد", "اثنان", "ثلاثة", "أربعة"];
numbers.forEach(n => { add(n); add("الإجابة الصحيحة رقم " + n); });
for (const arr of Object.values(AR)) for (const a of arr) a.forEach(add);
process.stdout.write(JSON.stringify([...out].map(([key, text]) => ({ key, text }))));
