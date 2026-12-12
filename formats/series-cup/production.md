# The Cup Hears — production runbook

`series-cup`: IDs `cup_NNN`, slot **20:30 ET**, experiment on top of the 4/day floor (never counts toward it, never replaces a floor slot). Two paper cups on a surface overhear a native speaker and a learner; the cup explains the mistake. One language + one false friend / mistake per episode. Audience: Americans learning a foreign language, so the narrator speaks English and every foreign line must be understandable to someone who knows zero of the language.

Upload: `python3 upload_queue.py series-cup <YYYY-MM-DD>` (no playlist). Yaml lifecycle as everywhere else; title pattern `X does NOT mean Y | The Cup Hears (Language)`, category 27, tags in the learned language (never "learn english").

Episodes so far: 001 Italian, 002 Italian (Sono caldo), 003 Spanish (Éxito ≠ exit), 004 French (Librairie ≠ library), 005 Portuguese (Puxe ≠ push), 006 French (Blessé ≠ blessed; hospital waiting room, blue URGENCES sign, wheelchair + crutches as set dressing), 007 German (Gift ≠ gift; supermarket shelf between detergents and insecticides, yellow hanging sign with ☠ GIFT).

Scripts for the whole pipeline are in `tools/` (copies of the lab scripts from `~/qwen-edit-lab/cup/<lang>/`; they use those lab paths, copy and adapt per episode). Premiss key comes from the environment (`PREMISS_API_KEY`, wooden-roll `.env`), never write it into files.

## Rules learned from user feedback (apply to every new episode)

1. **Same cups in every shot.** Generate ONE wide master frame per episode, then make every other shot from it with expression-only edits ("Keep this image exactly as it is… Change only the facial expressions… both cups upright", `tools/frames_variants.py`). Close-ups come from Ken Burns zoom (`ZP` in `build_cup.py`), never from a new generation. (Ep. 2 feedback: "стаканы все время разные".)
2. **Interesting, concrete background that fits the joke** (trash bin by an evacuation plan and an EXIT door for "exit"; not a generic bar). The user wants the setting to carry the gag. Cups sit in the lower part of the frame, so zoom 1.9–2.0 with cy ≈ .76 for close-ups and a gentle 1.0–1.15 shot to show the sign/plan.
3. **Any text in the image is overlaid programmatically.** Qwen garbles sign text (SAXIT, SALDA). Detect the green rectangle (HSV mask, upper half), fill it with the sign colour and draw the word in Arial Bold, font fitted to ≤ 82 % of the width (`tools/ov.py`).
4. **English translation under every foreign line.** A viewer who doesn't know the language can't get the joke from the cups alone. Each foreign-language subtitle gets a second line with the English translation: ASS `\N{\fs72\i1\c&HE6E6E6&}translation` (`TR` dict in `build_cup.py`). Narrator lines are already English and need none. The closing card shows `phrase = meaning` pairs.
5. **Reading pauses.** A subtitle with a translation needs time to be read: add extra silence after each such line (`EXTRA` in `stitch.py`: ~0.8 s after the first lines, 0.6 after the correction line, 0.3 after the short ones) and extend that subtitle's `endSeconds` by the same amount so it stays on screen. Resulting length ≈ 41 s, fine for a Short.
6. **Hook text** on the first shot must be the episode's own (`hookText` in `build_cup.py`); don't leave the previous episode's hook in the template. Keep the subtitle band clear of the cups on the zoomed shots (adjust `ZP`). On wide shots where the cups sit low, move that line above them with `{\an5\pos(540,900)}` (and the closing card to y≈680); check frames of every shot before sending.
7. **French typography:** put a no-break space (U+00A0) before `?` and `!` in French subtitles (otherwise the mark wraps onto its own line); use the same string in the `TR` keys.
8. **Preview before upload**, as a CRF 25 copy (SendUserFile limit 30 MiB), and upload only after the user's OK and a date/slot. Don't delete the mp4 until the user asks.

## Pipeline

1. **Idea + script** (`lines.py`): 5–6 shots, learner / native / narrator / tag card. Narrator (Premiss `thomas`, phonetic respelling for foreign words, e.g. "ex-ee-toh means success.") explains in English; the native line gives the correct phrase. Show the idea/script to the user first; offer ~5 alternatives when asked (user rejects ideas that aren't clear to a non-speaker).
2. **Frames:** master (`frames_master.py`, 4 seeds, pick one by eye) → expression variants A–E (`frames_variants.py`, one seed each is enough; A learner asking, B native puzzled/learner proud, C learner confused + sweat drop, D native explaining, E relieved/warm) → pick S1..S6 (S6 = master) → text overlay → `final/S1..S6.png`.
   - Premiss image-edit can queue for a long time or the API can hang; `go()` in `frames_c1.py` silently returns None after its 30-minute poll timeout. Check `GET /api/v2/tasks` (status counts only; the list holds other jobs' data, don't read it) and re-submit only the missing variants.
3. **Voices:** `vo_kokoro.py` (native/learner and the card in the target language: `e` es, `i` it, `f` fr, `a` en; voices em_alex, am_michael, af_heart, if_sara, ff_siwis) + `vo_premiss.py` (narrator) → `stitch.py` (−20 LUFS, GAP 0.5, HOLD 2.0, `EXTRA` reading pauses) → `vo_full.wav`, `vo_tl.json`.
4. **Build:** `python3.11 build_cup.py <tag>` (Ken Burns backgrounds, xfades, yaml with subtitles/hook/outro) then `node src/pipeline.js <yaml>` in wooden-roll with `PATH=/opt/homebrew/opt/ffmpeg-full/bin:$PATH`.
5. **Metadata + upload:** yaml `youtube:` block in `formats/series-cup/configs/waiting_upload/cup_NNN.yaml`, mp4 to `output/videos/cup_NNN.mp4`, then `upload_queue.py series-cup <date>`.

## German
Kokoro has no German voices. Ep. 7 used macOS `say` (Eddy = learner, Anna = native; `say -o x.aiff`, then ffmpeg to 24 kHz mono) for German lines and Kokoro `af_heart` for the English words on the closing card; narrator stays Premiss `thomas`. Script: `~/qwen-edit-lab/cup/de7/vo_kokoro.py`. Sign overlay with a skull: `Apple Symbols.ttf` (☠) next to Arial Bold text (`de7/ov.py`).

## System notes
- `python3` is a shell alias to Homebrew 3.11; background jobs and subprocesses fall back to system 3.9 (no yaml) → use `sys.executable` or `/opt/homebrew/opt/python@3.11/bin/python3.11`.
- macOS BSD `sed -i ''`; no `timeout` command.
- Never ask the model for readable text inside images.

## Results log
- cup_001 (Italian): 10 views, 39.8 % avg viewed. cup_002: 7 views (Nov 2026). Reach is tiny; judge the format by retention and `subscribersGained` before investing in more episodes.
