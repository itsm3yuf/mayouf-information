"""Makes one MP3 per Arabic sentence in voice/ar/, skipping clips that already exist.
Usage: node scripts/voice-list.js | python scripts/gen_voice.py"""
import asyncio, json, os, subprocess, sys, tempfile
import edge_tts

VOICE = os.environ.get("VOICE", "ar-AE-HamdanNeural")
OUT = os.path.join(os.path.dirname(__file__), "..", "voice", "ar")

async def one(item, sem, failed):
    dst = os.path.join(OUT, item["key"] + ".mp3")
    if os.path.exists(dst) and os.path.getsize(dst) > 500:
        return
    async with sem:
        for attempt in range(5):
            tmp = tempfile.mktemp(suffix=".mp3")
            try:
                await asyncio.wait_for(edge_tts.Communicate(item["text"], VOICE, rate="-4%").save(tmp), 60)
                # mono 24 kHz at 32 kbit/s keeps the whole set small enough for phones
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-ac", "1", "-ar", "24000", "-b:a", "32k", dst + ".part.mp3"], check=True)
                os.replace(dst + ".part.mp3", dst)
                return
            except Exception as e:  # network hiccup or throttling: wait and retry
                await asyncio.sleep(2 + attempt * 3)
            finally:
                if os.path.exists(tmp):
                    os.remove(tmp)
        failed.append(item["key"])

async def main():
    items = json.load(sys.stdin)
    os.makedirs(OUT, exist_ok=True)
    wanted = {i["key"] + ".mp3" for i in items}
    for f in os.listdir(OUT):  # drop clips whose sentence no longer exists
        if f.endswith(".mp3") and f not in wanted:
            os.remove(os.path.join(OUT, f))
    sem, failed = asyncio.Semaphore(int(os.environ.get("JOBS", "6"))), []
    await asyncio.gather(*(one(i, sem, failed) for i in items))
    have = sum(1 for f in os.listdir(OUT) if f.endswith(".mp3"))
    print(f"sentences {len(items)}, clips {have}, failed {len(failed)}")

asyncio.run(main())
