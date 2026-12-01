# Recording new voice lines

All pre-recorded lines use the same voice so Mindvidia sounds like one person in English and Arabic.

- Service: Speko `audio.synthesize` (Speko MCP connector or API)
- Provider and model: Azure, `DragonHDLatestNeural`
- Voice: `en-US-AvaMultilingualNeural` (used for Arabic too)
- Request body:

```json
{"text":"<line>","intent":{"language":"en"},"voice":"en-US-AvaMultilingualNeural","model":"DragonHDLatestNeural","constraints":{"allowedProviders":{"tts":["azure"]}}}
```

Set `intent.language` to `ar` for Arabic. Convert the returned WAV to MP3:

```bash
ffmpeg -i speech.wav -ac 1 -b:a 64k app/vo/<lang>_<key>.mp3
```

File names follow `<lang>_<key>.mp3`; the page plays `vo/${lang}_${key}.mp3` for every scripted line (see `say(text, lang, key)` in `app/index.html`). The text shown on screen lives in the `L`, `ADV` and `ADVT` objects in `app/index.html`; keep the recording and the text identical.
