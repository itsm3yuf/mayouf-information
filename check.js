// Checks the English bank and the Arabic text line up and are well formed.
const fs = require("fs");
const src = ["data/en1.js","data/en2.js","data/en3.js","data/en4.js","data/ar.js"].map(f=>fs.readFileSync(__dirname+"/"+f,"utf8")).join("\n") + "\nmodule.exports={BANK,AR};";
const m = {exports:{}}; new Function("module", src)(m);
const {BANK, AR} = m.exports; let n = 0, bad = 0; const seen = new Set(), seenAr = new Set();
const fail = (...a)=>{ bad++; console.log(...a); };
for(const [c, arr] of Object.entries(BANK)){
  if(!AR[c] || AR[c].length !== arr.length) fail("COUNT", c, arr.length, AR[c] && AR[c].length);
  arr.forEach((q,i)=>{ n++;
    if(q.length!==7 || q.some(x=>typeof x!=="string"||!x.trim())) fail("SHAPE", c, i);
    if(new Set(q.slice(1,5)).size!==4) fail("DUP OPT", c, i);
    if(seen.has(q[0])) fail("DUP Q", c, i); seen.add(q[0]);
    const a = AR[c] && AR[c][i]; if(!a) return;
    if(a.length!==6 || a.some(x=>typeof x!=="string"||!x.trim())) fail("AR SHAPE", c, i);
    if(new Set(a.slice(1,5)).size!==4) fail("AR DUP OPT", c, i, a.slice(1,5).join(" | "));
    if(seenAr.has(a[0])) fail("AR DUP Q", c, i, a[0]); seenAr.add(a[0]);
    if(!/[؟:]$/.test(a[0])) fail("AR Q END", c, i, a[0]);
    a.forEach(s=>{
      if(/[?;]/.test(s)) fail("AR LATIN PUNCT", c, i, s);
      if(/ـ/.test(s)) fail("AR TATWEEL", c, i, s);
      if(/  |^ | $| [،.؟]/.test(s)) fail("AR SPACING", c, i, s);
      if(/[؀-ۿ],|,[؀-ۿ ]/.test(s) && !/\d,\d/.test(s)) fail("AR LATIN COMMA", c, i, s);
      if((s.match(/\(/g)||[]).length !== (s.match(/\)/g)||[]).length) fail("AR BRACKETS", c, i, s);
    });
    // numbers in the correct answer should agree between the two languages
    const num = s => (s.match(/\d+(?:[.,]\d+)*/g)||[]).map(x=>x.replace(/,/g,"")).sort().join(" ");
    if(num(a[1]) && num(q[1]) !== num(a[1])) fail("NUM MISMATCH", c, i, q[1], "<>", a[1]);
  });
  console.log(c, arr.length);
}
console.log("total", n, "bad", bad); process.exit(bad ? 1 : 0);
