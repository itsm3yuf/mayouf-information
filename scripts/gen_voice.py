"""Makes one MP3 per Arabic sentence in voice/ar/, skipping clips that already exist.
Usage: node scripts/voice-list.js | python scripts/gen_voice.py

English terms inside an Arabic sentence (VHF, SOLAS, MAYDAY, CO2 ...) are read by an English voice and
joined into the same clip, because an Arabic voice mispronounces them."""
import asyncio, json, os, re, subprocess, sys, tempfile
import edge_tts

AR_VOICE = os.environ.get("VOICE", "ar-AE-HamdanNeural")
EN_VOICE = os.environ.get("EN_VOICE", "en-GB-RyanNeural")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "voice", "ar")
MIX_VERSION = "2"   # raise to re-record every clip that contains English terms

ROMAN = {"XI-2": "الحادي عشر، اثنان", "XI-1": "الحادي عشر، واحد", "II-2": "الثاني، اثنان", "II-1": "الثاني، واحد",
         "XII": "الثاني عشر", "VIII": "الثامن", "VII": "السابع", "III": "الثالث", "IX": "التاسع",
         "IV": "الرابع", "VI": "السادس", "II": "الثاني", "V": "الخامس"}
ROMAN_RE = re.compile(r"الفصل (" + "|".join(sorted(map(re.escape, ROMAN), key=len, reverse=True)) + r")(?![A-Za-z0-9])")
# An English run: words made of Latin letters and digits, joined by spaces, hyphens, dots or slashes
LATIN_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:[-./'][A-Za-z0-9]+)*(?: [A-Za-z][A-Za-z0-9]*(?:[-./'][A-Za-z0-9]+)*)*")
# A few names read better when spelled the way they sound
SAY_EN = {"SEELONCE": "see lonce", "FEENEE": "fee nee", "SECURITE": "say cure e tay", "ECDIS": "eck diss", "EPIRB": "ee purb",
          "IALA": "I A L A", "IMO": "I M O", "MMSI": "M M S I", "GMDSS": "G M D S S", "IMDG": "I M D G", "IMSBC": "I M S B C",
          "STCW": "S T C W", "ISPS": "I S P S", "ISM": "I S M", "DSC": "D S C", "AIS": "A I S", "VHF": "V H F", "MF": "M F", "HF": "H F",
          "GPS": "G P S", "TCPA": "T C P A", "CPA": "C P A", "UKC": "U K C", "SWL": "S W L", "ASD": "A S D", "HMPE": "H M P E",
          "BNWAS": "B N W A S", "LRIT": "L R I T", "SSAS": "S S A S", "VDR": "V D R", "ARPA": "arpa", "RCC": "R C C", "OSC": "O S C",
          "DPA": "D P A", "SSO": "S S O", "VOC": "V O C", "IOPP": "I O P P", "SEEMP": "seemp", "EEBD": "E E B D", "TPA": "T P A",
          "WNA": "W N A", "ENC": "E N C", "VRM": "V R M", "EBL": "E B L", "GM": "G M", "NT": "N T", "CO2": "C O 2", "H2S": "H 2 S",
          "EmS": "E M S", "MFAG": "M F A G", "WGS": "W G S", "OSGB": "O S G B", "ED": "E D", "LOA": "L O A", "LBP": "L B P", "TPC": "T P C", "FWA": "F W A", "CPP": "C P P", "TEU": "T E U",
          "LNG": "L N G", "CSO": "C S O", "PFSO": "P F S O", "MSC": "M S C", "MEPC": "M E P C", "SEA": "S E A", "TF": "T F",
          "LFl": "L F L", "Oc": "O C", "Fl": "F L", "DOC": "D O C", "SMC": "S M C", "PSC": "P S C", "MLC": "M L C", "BWM": "B W M",
          "LSA": "L S A", "FFA": "F F A", "SART": "sart", "NAVTEX": "nav tex", "COLREG": "col reg", "SOPEP": "so pep", "ISGOTT": "is got"}

def has_latin(text): return re.search(r"[A-Za-z]", text) is not None

def segments(text):
    """Splits a sentence into [(voice, words)] so each part is read in its own language."""
    text = ROMAN_RE.sub(lambda m: "الفصل " + ROMAN[m.group(1)], text)
    out, pos = [], 0
    for m in LATIN_RE.finditer(text):
        ar = text[pos:m.start()]
        if re.search("[\u0621-\u064A0-9]", ar): out.append((AR_VOICE, ar.strip()))
        en = " ".join(SAY_EN.get(w, w) for w in m.group(0).split(" "))
        out.append((EN_VOICE, en)); pos = m.end()
    ar = text[pos:]
    if re.search("[\u0621-\u064A0-9]", ar): out.append((AR_VOICE, ar.strip()))
    return out or [(AR_VOICE, text)]

async def tts(voice, words, path):
    await asyncio.wait_for(edge_tts.Communicate(words, voice, rate="-4%").save(path), 60)

async def one(item, sem, failed):
    dst = os.path.join(OUT, item["key"] + ".mp3")
    if os.path.exists(dst) and os.path.getsize(dst) > 500:
        return
    async with sem:
        for attempt in range(5):
            tmp = []
            try:
                for voice, words in segments(item["text"]):
                    p = tempfile.mktemp(suffix=".mp3"); tmp.append(p)
                    await tts(voice, words, p)
                cmd = ["ffmpeg", "-loglevel", "error", "-y"]
                for p in tmp: cmd += ["-i", p]
                if len(tmp) > 1:
                    cmd += ["-filter_complex", "".join(f"[{i}:a]" for i in range(len(tmp))) + f"concat=n={len(tmp)}:v=0:a=1[a]", "-map", "[a]"]
                # mono 24 kHz at 32 kbit/s keeps the whole set small enough for phones
                subprocess.run(cmd + ["-ac", "1", "-ar", "24000", "-b:a", "32k", dst + ".part.mp3"], check=True)
                os.replace(dst + ".part.mp3", dst)
                return
            except Exception:  # network hiccup or throttling: wait and retry
                await asyncio.sleep(2 + attempt * 3)
            finally:
                for p in tmp:
                    if os.path.exists(p): os.remove(p)
        failed.append(item["key"])

async def main():
    items = json.load(sys.stdin)
    os.makedirs(OUT, exist_ok=True)
    wanted = {i["key"] + ".mp3" for i in items}
    for f in os.listdir(OUT):  # drop clips whose sentence no longer exists
        if f.endswith(".mp3") and f not in wanted:
            os.remove(os.path.join(OUT, f))
    stamp = os.path.join(OUT, ".mix-version")
    if not os.path.exists(stamp) or open(stamp).read().strip() != MIX_VERSION:
        for i in items:  # the way English terms are read has changed: record those clips again
            p = os.path.join(OUT, i["key"] + ".mp3")
            if has_latin(i["text"]) and os.path.exists(p): os.remove(p)
    sem, failed = asyncio.Semaphore(int(os.environ.get("JOBS", "6"))), []
    await asyncio.gather(*(one(i, sem, failed) for i in items))
    if not failed: open(stamp, "w").write(MIX_VERSION + "\n")
    have = sum(1 for f in os.listdir(OUT) if f.endswith(".mp3"))
    print(f"sentences {len(items)}, clips {have}, failed {len(failed)}")

if __name__ == "__main__":
    asyncio.run(main())
