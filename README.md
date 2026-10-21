# FarmToMarket

React + Vite frontend, Flask backend and PostgreSQL.

## Run locally on this Windows machine

From this directory, run `powershell -ExecutionPolicy Bypass -File .\start.ps1`.
The script starts the existing project database and any stopped application servers in the background.
Open http://127.0.0.1:3000. The backend uses port 5001; the Vite proxy connects `/api` requests to it.
Logs from script-launched servers are in `.logs`.

Manual startup:

```powershell
# Frontend, from the project directory
npm run dev -- --host 127.0.0.1
# Backend, from the backend directory
..\.venv\Scripts\python.exe app.py
```

Install dependencies if needed: `npm install`, then `python -m venv .venv` and `.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt`.
Copy `backend/.env.example` to `backend/.env` and configure your own PostgreSQL connection on a new installation. Create tables with `.\.venv\Scripts\python.exe backend\init_db.py`. `seed_db.py` generates demonstration prices and **replaces market price rows**, so run it only when you want to reset sample data.

This machine uses `farmtomarket_utf8` on port 5433. The original `farmtomarket` database is preserved. The migration backup is `.local-postgres/before-unicode-migration.dump`.

## Features

- English, Hindi, Tamil, Telugu, Kannada and Malayalam interface translations, including crop names. Language and theme survive reloads.
- Signup, login, logout and HTTP-only session cookies. Profiles, market plans, notifications and preferences are stored per user in PostgreSQL.
- Farm profile with crop, quantity, harvest date, production/storage costs, location search, editable coordinates, and browser GPS. GPS needs the user's permission.
- Google Maps embeds, satellite imagery views and driving-direction links. Market maps and directions search Google by market name and city; seeded coordinates are used only for approximate distance estimates. Directions open Google Maps; straight-line distances and editable transport costs are estimates.
- Sample price history, simulated 15-day forecasts, crop/market filters and CSV exports. Prices are not connected to a live market feed.
- Open-Meteo current model weather and a six-day forecast at saved farm coordinates. Advisories are generated from rain, heat and wind thresholds; they are not official weather warnings. Internet access is required.
- Market plans use the saved crop quantity and the latest sample price. Estimated net proceeds subtract production/storage and optional transport costs. Recording a plan does not sell produce or book a carrier. A harvest profile can only be planned once until it changes.
- Proceeds charts and exports derive from saved plans, with no fabricated earnings.
- Notification navigation, dismissal and saved preferences. Sample price-change notices and forecast weather advisories appear when their relevant screens are loaded; this is not a background push service.
- Credential-free local assistant answers supported profile, sample-price, market and weather requests. It does not perform general AI inference or silently change farm records. Optional Azure OpenAI uses the deployment in `.env`.
- Voice input and read-aloud use browser speech APIs. Availability and language support depend on the browser/OS; the embedded browser may not offer microphone recognition. Use Chrome when needed.
- Satellite mode displays imagery. Automated crop-health/NDVI analysis needs an additional imagery provider and farm boundary data and is not implemented.

Public services: [Open-Meteo](https://open-meteo.com/en/docs), [Google Maps URLs](https://developers.google.com/maps/documentation/urls/get-started).

## Checks

```powershell
npm run typecheck
npm run test:ui
npm run build
.\.venv\Scripts\python.exe -m unittest discover -s backend -p test_features.py -v
```

Integration tests create and clean up only their own temporary users. They cover account isolation, Unicode profile persistence, validation, plan calculations, duplicate prevention, notification settings, local assistant behavior and external-service failures.

