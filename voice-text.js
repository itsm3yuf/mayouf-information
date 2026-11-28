// Shared by the app and by scripts/voice-list.js: both must turn a sentence into the same clip name.
(function (g) {
  // An English term in brackets after an Arabic word is read aloud too: "الميسرة (Port)" is spoken "الميسرة Port".
  // Brackets that hold no letters, such as "(2)", only repeat a number for the eye and are not spoken.
  function clean(s) {
    return String(s).replace(/\s*\(([^()\u0600-\u06FF]*)\)/g, function (m, inner) { return /[A-Za-z]/.test(inner) ? " " + inner + " " : ""; })
      .replace(/\s+([،.؟:])/g, "$1").replace(/\s+/g, " ").trim();
  }
  // cyrb53: a small, fast 53-bit string hash. Good enough to name a few thousand clips without clashes.
  function key(s) {
    let h1 = 0xdeadbeef, h2 = 0x41c6ce57;
    for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); h1 = Math.imul(h1 ^ c, 2654435761); h2 = Math.imul(h2 ^ c, 1597334677); }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
    h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
    return (4294967296 * (2097151 & h2) + (h1 >>> 0)).toString(16).padStart(14, "0");
  }
  g.VoiceText = { clean: clean, key: key };
  if (typeof module !== "undefined") module.exports = g.VoiceText;
})(typeof globalThis !== "undefined" ? globalThis : this);
