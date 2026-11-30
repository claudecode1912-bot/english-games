# english-games: notes for Claude

- Each lesson or game lives in its own folder (for example `pet-house/index.html`) and is linked from the root `index.html`. GitHub Pages serves the site from `main`.
- Voice: always use "our" voice, the one from the phonics textbook (Sonia, `en-GB-SoniaNeural`). Every page loads `../voice.js` and speaks with `VOICE.speak(text)`. That plays the Sonia clips from `audio/`; the browser's British voice is only a fallback until the clips exist.
- For every text a page can speak, add it to `<folder>/voice.json` as `[text, kind]` (kind: `word`, `phrase`, `question` or `text`). After a push to `main`, `.github/workflows/voice.yml` runs `tools/voice_ci.py`, records the missing clips and commits them to `audio/` with `audio/manifest.json`. Nobody needs to run anything on their computer.
- The audio key is `akey()` from `voice.js`; `tools/voice_ci.py` has the same function in Python. Keep them identical.
- `.bat` files must be ASCII-only: Cyrillic text inside a `.bat` makes cmd run pieces of lines as commands.
