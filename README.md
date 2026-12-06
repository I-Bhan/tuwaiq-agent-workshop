# Maker Agent

Maker Agent is a bilingual assistant for people who use 3D printers. It helps users inspect print problems, look up material guidance, and estimate printing costs and profit.

## What it can do

- **Visual inspection:** upload a JPEG, PNG, or WebP image (up to 5 MB) to receive visible observations, possible issues, safe checks, uncertainties, and approximate image regions when the model can localize evidence.
- **Guided troubleshooting:** answer short questions for stringing, bed adhesion, under-extrusion, warping, and layer shifting. The report separates user-reported answers from unverified causes.
- **Knowledge search:** retrieve passages from the documents in `Maker_Data` and cite their source in chat.
- **Cost and production estimates:** estimate filament and optional electricity costs, production totals, profit, and margin. Inputs must use the same currency; omitted costs such as waste and labor are called out.
- **Arabic and English:** switch language and text direction. New requests use the selected language; older conversations and saved reports retain their original content.
- **Saved reports:** completed diagnostic reports can be saved in this browser and reopened. The report text is saved locally; uploaded photos are not retained.
- **Smart Printer Map:** an illustrative, selectable K1C 3D schematic with ten component cards, safe checks, source links, and states derived from structured visual categories and guided answers. Explicit user check marks can be saved with a diagnostic report. The map has no live printer connection and does not confirm damage or health.

## Run locally on Windows

Create a virtual environment, install the Python dependencies, and copy `.env.example` to `.env`. Put your OpenAI key in `.env` locally; never commit or share that file.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

In one terminal, start the backend:

```powershell
$env:PORT='18793'
.\.venv\Scripts\python.exe chat_server.py
```

In another terminal:

```powershell
Set-Location frontend
npm install
$env:MAKER_API_URL='http://127.0.0.1:18793'
npm run dev -- --host 127.0.0.1 --port 5174
```

Open <http://127.0.0.1:5174/>. The backend indexes the configured knowledge folder at startup; the first start may take a little longer.

## Knowledge sources and limits

`Maker_Data/` is the default RAG corpus. It contains printer references and general troubleshooting material. `config.py` sets the OpenAI chat model, `text-embedding-3-small`, and the corpus path; `CORPUS_DIR` can override that path.

`Maker_Data/visual_fault_guide.md` is a text-only reference transcribed and summarized from the user-provided *Maker Agent Visual Fault Guide*. The PDF's screenshots are not included. Its own source notes say that screenshot provenance and image licenses have not been verified. Do not redistribute those images until their original sources and licenses are checked. The guide is supporting context, not proof that a fault is present.

Image analysis is an estimate from one image. A highlighted region is approximate. It cannot verify hidden components, temperature, wiring, or printer settings. Guided checks are general FDM advice and may not be a manufacturer repair procedure. Follow the printer and material makers' instructions, especially for hot or powered components.

The Smart Printer Map is built from original simplified geometry, not a copied CAD assembly. `printer_map.py` validates component IDs and maps structured categories/answers to `suspected`, `needs_inspection`, `user_checked`, or `not_assessed`. `user_checked` only records the user's statement that they inspected a part. The component card can request an optional excerpt from the existing `Maker_Data` RAG index; while the semantic index is warming up, it uses local keyword search on the curated K1C notes. Card checks do not rely on free-form LLM maintenance advice. `Maker_Data/k1c_component_reference.md` lists the manufacturer references and their limits. The supplied K1 STEP/F3D assembly was not added because it is a different printer. Creality and iTakeApart images/models are linked as references and are not bundled.

Cost estimates depend on the values provided. Electricity should be estimated only when a per-kWh price is supplied. These calculations can omit waste, labor, taxes, fees, and other operating costs; do not present them as a guaranteed selling price or profit.

## API routes

- `GET /api/health` — backend readiness and provider.
- `POST /api/chat` — chat, RAG, and tools such as material lookup and cost calculation.
- `POST /api/visual-diagnosis` — image inspection.
- `POST /api/diagnosis` — one step of guided troubleshooting.
- `POST /api/printer-map` — validated K1C component states and bilingual cards.
- `POST /api/printer-map/source` — optional RAG excerpt for a validated component ID.

## Checks

Run the local Python feature tests and frontend build:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
Set-Location frontend
npm test
npm run build
```

The visual-analysis tests mock the model response; they do not measure real-world vision accuracy. Validate box precision with a small, permission-cleared set of printer photos before claiming localization accuracy.

## Handoff for a new Codex session / تسليم العمل

This section is for continuing the project from another Codex session or account. The project is published at `I-Bhan/maker-agent-3d` on `main` and at `I-Bhan/tuwaiq-agent-workshop` on `maker-agent`. Start in `C:\work\tuwaiq`: read this README, run `git status --short`, and inspect the current files before editing. Preserve any new local changes. In this checkout, the Git remote named `github` points to `I-Bhan/tuwaiq-agent-workshop`. Do not commit or push unless the user asks.

### Current implementation

- `chat_server.py` exposes chat, image diagnosis, guided diagnosis, and health routes. `agent.py` runs the chat agent, `tools.py` contains its tool registry and cost/profit calculations, `rag.py` indexes and searches `Maker_Data/`, and `config.py` selects OpenAI for chat and `text-embedding-3-small` for embeddings.
- `visual_diagnostics.py` asks a vision-capable model for short observations, possible causes, safe checks, uncertainties, and approximate boxes. It rejects irrelevant images, avoids treating a photo as proof, and replaces unsafe hotend-blob suggestions with curated checks.
- `diagnostic_session.py` handles the K1C troubleshooting questions for stringing, bed adhesion, under-extrusion, warping, and layer shifting. Its report distinguishes user answers from possible and unverified causes and includes sources.
- `Maker_Data/visual_fault_guide.md` is a text-only reference derived from the user-provided PDF. It is cited in relevant diagnostic reports. The PDF images have **not** been copied into the repository; their original source and license still need verification.
- `frontend/src/App.jsx`, `frontend/src/i18n.js`, and `frontend/src/styles.css` provide the bilingual UI, light/dark themes, image upload, guided flow, chat, and report views. `frontend/src/reportStorage.js` saves report text in this browser's local storage; changing browsers or clearing site data removes that local copy. Uploaded images are not saved with reports.
- `harness.py` is the original workshop coding harness. It is not the runtime for the website's diagnosis or chat. Preserve it when changing the product agent or RAG.
- The old workshop document copies, university deadline data, and university evaluation notebook were removed. `eval/questions.json` now uses Maker Agent questions and `Maker_Data/` sources; `scripts/smoke_test.py` checks the Maker print cost tool instead of the old deadline tool.

### What has been checked

On 2026-12-05, `python -m unittest discover -s tests` passed 9 tests, `npm test` passed 4 tests, and `npm run build` passed. Earlier local browser checks exercised image upload through diagnosis and report retrieval, Arabic and English chat, and profit questions. The automated image tests use mocked model output, so they do not establish box accuracy or clinical/mechanical certainty on real photos.

### Best next improvement

Build a **small, repeatable evaluation set** before adding another large feature: real permission-cleared printer photos plus Arabic and English questions with expected visible observations, acceptable suspected causes, required uncertainty wording, relevant source passages, and tight regions. Run it against the current RAG and vision flow, record failures, then fix the most common retrieval, citation, or box errors. Keep the guide's unlicensed images out of that set until their rights are verified.

### First steps in the next session

1. Read `README.md`, `git status --short`, and the files relevant to the requested change. `.idea/` may be present locally but is unrelated to the project.
2. Keep `.env` and `.venv` local and out of Git. `.env` supplies `OPENAI_API_KEY` to the Python backend; the frontend does not need that key. Never paste the key into a prompt, log, README, or commit.
3. Run the Windows commands above to start both servers. The knowledge index can take time on startup. Use `GET /api/health` to check backend readiness.
4. Make a focused change, rerun the Python tests, frontend tests, and build, then check the affected user flow in the browser. Do not claim box accuracy from mocked tests alone.
