# Windows setup — Q10 Multibagger Desk

## 1. Install prerequisites

1. Install **Python 3.11+** from https://www.python.org/downloads/  
   - Tick **Add python.exe to PATH**
2. Install **Node.js 20+ LTS** from https://nodejs.org/
3. Open **PowerShell** or **Windows Terminal**

## 2. Get the project

```powershell
cd $HOME\Projects
git clone <your-repo-url> Fundamentals
cd Fundamentals
git checkout cursor/quality-multibagger-desk-ac50
```

## 3. Start the backend (Terminal 1)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --app-dir . --host 0.0.0.0 --port 8000
```

API docs: http://localhost:8000/docs

## 4. Start the frontend (Terminal 2)

```powershell
cd frontend
npm install
npm run dev
```

UI: http://localhost:5173

## 5. Using the desk

| Screen | Purpose |
| --- | --- |
| Home | Mandate + highest conviction |
| Top 10 | Watchlist with Q10 scores |
| Stress-Test | Filter by score / theme; live quotes |
| Themes | Defence, Power, EMS, Specialty Chem… |
| 50+ Params | Full parameter catalogue + hard gates |
| Stock detail | Gates, ownership, results, category scorecard |

## 6. CLI export

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
cd ..
python scripts\screen.py --top10 --csv $env:USERPROFILE\Desktop\q10.csv
```

## Troubleshooting

| Issue | Fix |
| --- | --- |
| `uvicorn` not found | Activate `.venv` first |
| Frontend API errors | Ensure backend is on port 8000; Vite proxies `/api` |
| Execution policy blocks venv | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Live quotes empty | Yahoo may rate-limit; retry later — desk priors still score |

Educational use only — not investment advice.
