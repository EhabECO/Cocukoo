# ConsultECO Live Host

Rebranded from the Mindware GITEX 2026 "Mindvidia" build (December 2026). Brand: ConsultECO (Midnight #071525, Jade #087761, Mint #34D6B5); logos in `source-assets/`. The GITEX intro film is archived in `archive/`; set `INTRO=true` in `app/index.html` once a ConsultECO film is published as `intro.mp4`. Customer proposal page: `quote-viewer/` -> public repo `EhabECO/consulteco-quote` (GitHub Pages). The old `EhabECO/mindware-quote` page stays live for links already given to GITEX visitors.

# Mindvidia Live Host: Mindware at GITEX Global 2026

Mindvidia is the live avatar host of the Mindware stand, **The AI Factory Live** (GITEX Global, 8–11 December 2026, Expo City Dubai). She checks visitors in, runs the four-minute, five-step AI Factory demo (one plain decision per step) in English and Arabic, answers questions by voice, runs an 8-question advisor session across the three pillars (Cybersecurity for AI, AI for Infrastructure, AI as a Service), sizes an AI factory and produces an indicative BOQ with an estimated cost.

The app is a single self-contained web page with no build step.

- Live version (Claude artifact): https://claude.ai/artifact/KZR8kyjqoh9QkNtdY3dmPj
- Owner: Ehab Adel, Director, Cybersecurity & AI Factory, Mindware (e.adel@mindware.net)

## Run it locally

```bash
cd app
python3 -m http.server 8000
# open http://localhost:8000 in Chrome
```

It must be served over HTTP. Opening `index.html` as a file blocks the audio analyser that drives the mouth. Use Chrome or Edge on the stand laptop, press the full-screen button, and click once anywhere so the browser allows audio.

## What is in the repo

```
app/
  index.html            The whole application: HTML, CSS and JavaScript (no framework, no build)
  mindvidia.webp        Avatar cutout (logo-free, Mindware symbol on the chest)
  stage.webp            Stage background plate (original robot painted out)
  quote_template.xlsx   Mindware Sales Quotation template (30 item lines); edit this, then regenerate the .json
  quote_template.json   Same template as base64, which the page loads (artifact hosting cannot serve .xlsx)
  vendor/jszip.min.js   JSZip 3.10.1 (MIT), bundled so quotations work offline
  intro.mp4             Main intro film "GTX26 MindVidia Version One" (720p, 2:32), played on the stage by the intro button
  vo/                   88 pre-recorded lines in Ava's voice, English and Arabic (<lang>_<key>.mp3)
  vo/manifest.json      Index of every voice line by key and language
source-assets/
  stage-render.jpg      Original stage render the avatar was cut from
  mindvidia-cutout.png  Full-resolution RGBA cutout
  mindware-symbol.png   Mindware symbol extracted from the deck logo
  stage-background-plate.jpg  Full-resolution background plate
tools/
  segment_avatar.py     Rebuilds the cutout (GrabCut, logo removal, chest symbol, mouth erase)
  make_background_plate.py  Rebuilds the robot-free background
  export_web_assets.py  Converts both to the WebP files in app/
  synthesize_voice.md   How to record new lines in the same voice
docs/
  Mindware_GITEX_2026_The_AI_Factory_Live_v2.pptx  Stand deck the content is based on
```

## How the page is organised (`app/index.html`)

| Section in the script | What it does |
|---|---|
| `L` | All on-screen text and scripted lines, `en` and `ar` |
| `SEGS` / `render()` | The seven steps: Welcome, Choose, Secure, Operate, Meter, Book, Advise |
| `say(text, lang, key)` | Plays `vo/<lang>_<key>.mp3`. Falls back to the Claude voice, then the browser voice |
| `playClip()` / `mouthOpen()` | Web Audio analyser that moves the visor mouth with the audio |
| `show()` / `autoAct()` | Run-of-show sequencing, visitor waits and the Autopilot attract loop |
| Live visitor mode | Check-in with consent and optional go-live date, greeting by name, sector hooks, one tap-to-answer priority question per sector, `speakLive()` |
| Advisor session | `ADV` (8 questions: workload, model, users, data, where/who operates, regulation, agent autonomy, SOC maturity), `advStart()`, `advAnswer()`, live advice, `advVoice()` voice-to-option |
| `sizeIt()` | Sizing engine and BOQ (see below) |
| Team panel | Lead list, CSV export, QR contact card, editable rate card |
| `vcard()` / `drawQR()` / `proposalText()` | Summary QR as a vCard 3.0 contact card. After an advisor session its NOTE carries the complete Mindware financial proposal (reference, client, solution, every BOQ line, totals in USD and AED, terms, contact). `qrFull()` shows it full screen for reliable scanning |

## Claude runtime features and fallbacks

When the page runs as a Claude artifact it uses `window.claude.use(...)`. Outside Claude each one returns nothing, and the page carries on with a fallback:

| Capability | Used for | Fallback outside Claude |
|---|---|---|
| `tts` | Claude voice for unscripted lines | Browser `speechSynthesis` |
| `sample` | Live answers, advice after each answer, blueprint summary, voice-to-option mapping | Prepared FAQ answers; advisor runs without the live advice |
| `dictation` | Visitor speaks to Mindvidia | Typed questions; mic button hidden |
| (removed) | Speko connector no longer used: live lines use the built-in `tts` voice | — |
| `db` + `user` | Lead list, contact card and rate card shared across devices | `localStorage` on the stand laptop |

Declared capabilities on the artifact: `tts`, `sample`, `dictation`, `user`, `db` (rules: `leads` read/write admin, `config` read view/write admin) and `downloads`. Speko is used only offline to record the voice lines (see tools/synthesize_voice.md).

If you host the page elsewhere and want live AI answers, replace the `sample` calls with your own backend call (for example the Anthropic Messages API behind a small server; never put an API key in the page).

## Sizing engine and BOQ (`sizeIt()`)

Inputs are the 8 advisor answers (training need is derived from workload and data volume; rack power is not asked, so own-data-centre deployments always include a facility readiness assessment; go-live comes from check-in). The rules are intentionally simple and transparent:

1. **Demand.** Peak concurrent streams come from peak users (10 / 80 / 600 / 2,000; ×1.3 for customer-facing). Model memory (FP8) is 16 / 80 / 450 / 800 GB with 30% KV-cache headroom.
2. **Platform.** RTX PRO 6000 (96 GB) for small or medium models up to 32 GPUs without large-scale training; otherwise B300 (288 GB). Above 64 B300 GPUs with liquid-ready power, colocation, hosting or GPUaaS, it moves to GB300 NVL72 racks; otherwise HGX B300 8-GPU servers.
3. **Replicas.** Replica capacity per model class (B300: 128 / 64 / 40 / 24 streams; RTX PRO: 48 / 16), plus one replica for resilience. Fine-tuning adds 25% (minimum 8 GPUs); training at scale adds max(32, current). Sovereign cloud starts at 64 GPUs.
4. **Facility.** kW per unit: RTX server 6.5, HGX B300 14, NVL72 rack 135. It flags a facility gap or a timeline risk when the answers conflict.
5. **BOQ.** Compute, storage (performance tier up to 500 TB, then capacity tier), fabric, NVIDIA AI Enterprise, DGX Spark dev kits, Keysight validation, then a security package driven by regulation, agent autonomy and SOC maturity (Secure Agent Assessment, OpenShell/NeMo Guardrails, approval workflow, Splunk, Vectra, Rubrik, RSA), then deployment services, colocation and managed operations.
6. **Totals.** One-time investment range (−10% / +15%), annual run-rate, 3-year TCO, and the same capacity as GPU as a Service for comparison, in USD and AED (3.6725).

### Rate card

Defaults live in `RATES_DEF` and can be edited on the stand under **Team → Rate card** (saved to the artifact database and the laptop). Researched references used for the defaults: HGX B300 8-GPU server set to $700K per node (Mindware rate; public street references were about $430K–$550K), NVIDIA AI Enterprise $4,500 per GPU per year list, colocation about $200 per kW per month. The GB300 NVL72 default ($4.0M per rack) is an estimate, and the security and services prices are placeholders. **Replace all of them with Mindware pricing before using the BOQ with customers.** Every screen labels the result as a budgetary estimate, not a quotation.

## Mindware Sales Quotation (.xlsx)

After an advisor session, **Download quotation (PDF)** builds the branded customer PDF with jsPDF (`quotePdf()`); **Editable Excel copy** fills the Mindware Sales Quotation template with the BOQ in USD: addressed-to, end user, date, valid until (+10 days), quote number (the proposal reference), lead time, every BOQ line (item, description, qty, unit price, total formula, product/vendor, one-time or annual), the total, end-user details and a budgetary special note. Unused item rows are hidden. `quoteXlsx()` edits the sheet XML directly with JSZip, so the logo, styles and terms are untouched.

To change the template: edit `app/quote_template.xlsx` (keep the item rows at 23–52 and the total at G53), then regenerate the JSON:

```bash
python3 -c "import base64,json;json.dump({'format':'xlsx','base64':base64.b64encode(open('app/quote_template.xlsx','rb').read()).decode()},open('app/quote_template.json','w'))"
```

## Data and privacy

- Visitor details are saved only when the visitor ticks consent. "Continue without saving" keeps nothing.
- Leads are stored in the artifact database (`leads/<id>`, readable only by the owner and editors) and in `localStorage` on the stand laptop.
- Do not commit exported lead CSVs to this repo (`.gitignore` blocks `leads*.csv`).

## Rebuilding the avatar assets

```bash
pip install opencv-python numpy pillow
cd source-assets
python ../tools/segment_avatar.py stage-render.jpg        # writes mindvidia-cutout.png, fullmask.png
python ../tools/make_background_plate.py stage-render.jpg fullmask.png
cd .. && python tools/export_web_assets.py source-assets/mindvidia-cutout.png source-assets/stage-background-plate.jpg
```

The page's mouth, blink and chest-glow overlay is an SVG with `viewBox="0 0 1000 940"`, matching the cutout's pixel size. If you change the crop, update the overlay coordinates and the `.botw` position (29.79% / 21.38% / 42.55% / 51.54% of the 2350×1824 stage).

## Before GITEX checklist

- [ ] Replace the rate card with Mindware pricing (Team → Rate card)
- [ ] Add the mobile number to the QR contact card (Team → Contact card)
- [ ] Rehearse once signed in to Claude on the stand laptop and allow Claude, the microphone and data saving
- [ ] Test live answers and advice on the venue network, and test the offline fallback
- [ ] Replace the sample receipt values with live DGX Spark endpoint counters
- [ ] Have a solution architect check three real customer profiles against the sizing output
