# Deploy to Vercel

Use this inner project folder as the Vercel project root. `vercel.json` builds the Vite frontend and sends `/api/*` to a single Python/Flask function. Both run on the same HTTPS origin so login cookies work.

## Connect the services

1. Sign in at https://vercel.com and create/link the project (Vite preset).
2. In Vercel Storage / Marketplace connect a PostgreSQL provider, such as Neon. Choose a plan yourself; no paid subscription is created by these scripts. Use the pooled SSL connection URL as `DATABASE_URL` in both Preview and Production.
3. Create an account at https://data.gov.in, obtain your API key, and set `DATA_GOV_API_KEY` in Preview and Production.
4. Add `SESSION_SECRET` (a random secret of at least 32 bytes) and `PRICE_MODE=live`. Keep these server-side; never use a `VITE_` prefix. Vercel's `VERCEL=1` enables secure cookies and requires a stable secret.
5. The deployed backend initializes tables and the crop/market catalog automatically on its first database-backed request. Initialization uses a transaction and advisory lock and is safe to repeat. For a separate manual setup with locally configured `DATABASE_URL`, run `.venv\Scripts\python.exe backend/setup_production.py`. **Do not run seed_db.py against production**; it creates generated prices and clears existing price rows.
6. Run `npx vercel` for a preview, test signup/login, weather search, all language selectors, price reports and logout on the preview HTTPS URL. Then run `npx vercel --prod`.

## Actual data and limits

Weather is fetched server-side from Open-Meteo for the location the user selects. The free endpoint is for noncommercial use; a commercial deployment needs the provider's appropriate plan. Failed requests show retry controls; no fabricated weather is shown.

Mandi reports come from the OGD AGMARKNET resource `9ef84268-d588-465a-a308-a864a43d0070`. Up to 1,000 latest records are requested per crop, cached for 10 minutes in each function instance. The national report table shows market, district/state, variety and arrival date. Values reported in INR/quintal are divided by 100 for INR/kg. Reports older than seven days are marked. This daily feed is not a realtime buyer-demand service and does not supply future prices. Market plan prices require an exact known market match; missing markets do not borrow another city's price.

No API-key feed has been verified until a key is configured and tested. Data availability and commodity/market naming vary in the official resource. A missing key or unavailable upstream returns an explicit error, never sample data. Historical trend depth depends on what the source returns; six months of real history is not supplied by this daily endpoint.

Maps use OpenStreetMap market markers and Google Maps links/embedded satellite views. The catalog locations are approximate market areas. The local assistant supports the app's farm/weather/price tasks; general AI requires separate configured credentials. Browser speech depends on the device's supported recognition languages and installed voices.

`.vercelignore` excludes local databases, user credentials, session secrets, logs and virtual environments. Never upload the local PostgreSQL folder or `.env` files. Do not use the local test administrator in production.

## Manual price uploads (no API key)

Set `PRICE_MODE=uploaded` in Vercel Production and Preview, then redeploy. Signed-in users can upload CSV, TSV or XLSX in Prices. Reports belong only to the uploading account. Uploads accept up to 2,000 rows / 900 KB, store up to 20,000 rows per account and display up to 5,000 recent rows per selected crop.

Required headers: `crop` or `commodity`, `market`, `date` or `arrival_date`, `price` or `modal_price`. Optional: `state`, `district`, `variety`. Dates must be YYYY-MM-DD or DD/MM/YYYY (Excel date cells also work). Use the first Excel worksheet and UTF-8 CSV. Select the input price unit explicitly; INR/quintal is divided by 100 for displayed INR/kg. Old `.xls` files must be saved as CSV/XLSX.

All rows are validated before saving. Unknown crops, duplicate crop/market/location/variety/date rows, invalid/future dates, formulas in prices and nonpositive/nonfinite prices are rejected. Existing matching reports update their price and filename on re-upload. Reports are user-provided, not verified official quotes, and no forecast is generated. Use the chart market/location/variety selector to avoid combining different reports. Only exact known market matches populate existing market-plan estimates.
