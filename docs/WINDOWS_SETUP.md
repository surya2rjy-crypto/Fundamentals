# Windows setup — Q10 Live Screener

## 1. Install

- Python 3.11+ (tick **Add to PATH**)
- Node.js 20+ LTS

## 2. Backend (Terminal 1)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --app-dir . --host 0.0.0.0 --port 8000
```

## 3. Frontend (Terminal 2)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## 4. Usage

1. Open **Live Screen**
2. Set min promoter (default 55), min FII (default 5), min score
3. Click **Run screen** (or **Force refresh** after new quarterly filings)
4. Export CSV if needed

Results are computed from live Screener.in + Yahoo data. They are **not** a saved watchlist.

## 5. CLI

```powershell
.\.venv\Scripts\Activate.ps1
python ..\scripts\screen.py --min-score 7 --limit 20
python ..\scripts\screen.py --refresh --csv $env:USERPROFILE\Desktop\q10.csv
```

Educational use only — not investment advice.
