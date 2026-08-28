# AI Agent Instructions for this Workspace

## Overview
This workspace contains two distinct projects:

1. **Web-based 3D match-3 game**
   - Root-level static app served by `index.html`
   - Uses modern browser ES modules and Three.js via CDN
   - Core game logic is in `js/` with separate `engine/`, `game/`, `ui/`, and `audio/` folders

2. **Flask-based demo chatbot**
   - Under `sbi-chatbot/`
   - Simple Flask app with a rule-based chat endpoint at `/api/chat`
   - No external AI service integrated in source

## Key Files and Directories

- `index.html` — main game page and UI scaffolding
- `css/styles.css` — all game styling and layout
- `js/main.js` — application entry point
- `js/engine/Renderer3D.js` — Three.js renderer and canvas lifecycle
- `js/game/Board.js` — board state, matching, and win/lose logic
- `js/game/LevelManager.js` — level configuration and lookup
- `js/game/BoosterSystem.js` — booster controls and game interaction overrides
- `js/ui/UIManager.js` — HUD, modals, and screen transitions
- `js/ui/MapView.js` — map screen rendering and level selection
- `js/ui/TutorialOverlay.js` — tutorial flow for first-time levels
- `js/audio/SoundFX.js` — sound playback and mute state
- `js/engine/ParticleSystem.js` — particle effects used for confetti

- `sbi-chatbot/app.py` — Flask app routes and demo response logic
- `sbi-chatbot/requirements.txt` — Python dependency pinned to `Flask==2.3.4`
- `sbi-chatbot/templates/index.html` — chatbot frontend template

## Important Conventions

- The game is browser-first. Changes to module imports or static file paths should preserve the existing ES module structure.
- Three.js is imported via browser CDN using `importmap` in `index.html`.
- There is no JavaScript build tool or bundler in this workspace; use a static file server or direct browser serve.
- `ProgressManager` persists game preferences and coins; keep save logic consistent when changing game flow.
- UI events are wired in `js/main.js` rather than inline HTML event handlers.
- Chatbot responses are intentionally safe and static; do not assume any backend AI integration exists.

## Run / Dev Guidance

- Serve the static game from a local web server for correct ES module loading.
  - Example: `python -m http.server 8000` from the project root and open `http://localhost:8000`
- Run the Flask chatbot from `sbi-chatbot/`:
  - `python app.py`
  - Or with Flask CLI if desired: `python -m flask --app app run`
- Backend route of interest: `POST /api/chat`

## What to avoid

- Do not add a new JavaScript build pipeline unless requested.
- Do not remove the existing `importmap` or CDN-based Three.js imports unless replacing them with an equivalent module loading strategy.
- Do not assume the Flask app should be deployed as more than a simple demo; it is not currently wired to an external AI provider.

## Suggested future agent customization

- Create a dedicated `sbi-chatbot/AGENTS.md` or `.github/copilot-instructions.md` if this backend evolves into a separate service.
- Add a small task runner or README if build/run commands become more complex.
