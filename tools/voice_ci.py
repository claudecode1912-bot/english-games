# -*- coding: utf-8 -*-
"""Automatic voice-over for english-games (runs on GitHub Actions).

Every lesson folder can contain voice.json: a list of [text, kind] pairs,
kind = "word" | "phrase" | "question" | "text". For each text the script makes
audio/<key>.mp3 with the textbook voice (en-GB-SoniaNeural, words -5%, the rest -10%)
and adds it to audio/manifest.json. The key is the same akey() as in voice.js,
so pages that use ../voice.js pick the clips up automatically.
"""
import asyncio, glob, json, os, re, sys, unicodedata

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "audio")
VOICE = os.environ.get("VOICE", "en-GB-SoniaNeural")
RATE = {"word": "-5%", "letter": "-5%", "phrase": "-10%", "question": "-10%", "text": "-10%"}


def akey(t):
    """Same as akey() in voice.js."""
    t = re.sub(r"\s+", " ", str(t).replace("*", "")).strip()
    if re.fullmatch(r"[A-Z]", t):
        return "letter-" + t.lower()
    n = t.lower()
    h = 0x811C9DC5
    for c in n:
        h ^= ord(c)
        h = (h * 16777619) & 0xFFFFFFFF
    s = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", n)).strip("-")[:40]
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    b36 = ""
    while True:
        h, r = divmod(h, 36)
        b36 = digits[r] + b36
        if h == 0:
            break
    return (s or "x") + "-" + b36


def collect():
    items = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "*", "voice.json"))):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for row in data:
            text, kind = (row[0], row[1] if len(row) > 1 else "phrase") if isinstance(row, list) else (row["text"], row.get("kind", "phrase"))
            items.setdefault(akey(text), (text, kind))
    return items


async def main():
    os.makedirs(AUDIO, exist_ok=True)
    man_path = os.path.join(AUDIO, "manifest.json")
    manifest = {}
    if os.path.exists(man_path):
        with open(man_path, encoding="utf-8") as f:
            manifest = json.load(f)
    items = collect()
    todo = [(k, t, kind) for k, (t, kind) in items.items()
            if not (manifest.get(k) and os.path.exists(os.path.join(AUDIO, f"{k}.{manifest[k]}")))]
    print(f"Voice {VOICE}: {len(items)} texts in voice.json files, {len(todo)} to record.", flush=True)
    failed = []
    sem = asyncio.Semaphore(4)

    async def one(k, text, kind):
        path = os.path.join(AUDIO, k + ".mp3")
        async with sem:
            for attempt in range(5):
                try:
                    tmp = path + ".part"
                    await edge_tts.Communicate(text, VOICE, rate=RATE.get(kind, "-10%")).save(tmp)
                    if os.path.getsize(tmp) < 500:
                        raise RuntimeError("empty file")
                    os.replace(tmp, path)
                    manifest[k] = "mp3"
                    return
                except Exception as e:  # network hiccups: wait and retry
                    if attempt == 4:
                        failed.append((k, text, repr(e)))
                    await asyncio.sleep(2 + attempt * 4)

    await asyncio.gather(*(one(*x) for x in todo))
    with open(man_path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(manifest.items())), f, ensure_ascii=False)
    print(f"Recorded {len(todo) - len(failed)} of {len(todo)}.")
    for k, t, e in failed[:20]:
        print(f"  failed: {t!r}: {e}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
