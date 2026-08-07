# NiveshLens — Windows Laptop Setup (Institutional Framework)

Use this guide on a **Windows 10/11** laptop. You need **two terminals**: one for the backend, one for the website.

---

## Step 1 — Install Python

1. Open: [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Download the latest **Python 3.12+** Windows installer.
3. Run the installer.
4. **Important:** tick **Add python.exe to PATH**.
5. Click **Install Now**.
6. Open **PowerShell** and check:

```powershell
python --version
```

You should see something like `Python 3.12.x`.

If `python` is not recognized, try:

```powershell
py --version
```

---

## Step 2 — Install Node.js

1. Open: [https://nodejs.org/](https://nodejs.org/)
2. Download the **LTS** Windows installer.
3. Install with default options.
4. Close and reopen PowerShell, then check:

```powershell
node --version
npm --version
```

Both should print version numbers.

---

## Step 3 — Install Git (to download the project)

1. Open: [https://git-scm.com/download/win](https://git-scm.com/download/win)
2. Install with default options.
3. Check:

```powershell
git --version
```

---

## Step 4 — Download the project

Open PowerShell and run:

```powershell
cd $HOME\Desktop
git clone https://github.com/surya2rjy-crypto/Fundamentals.git
cd Fundamentals
git checkout cursor/indian-stock-screener-74a3
```

If you already downloaded a ZIP from GitHub instead:

1. Extract the ZIP to Desktop.
2. In PowerShell:

```powershell
cd $HOME\Desktop\Fundamentals
```

(Use the real folder name if different.)

---

## Step 5 — Start the backend (Terminal 1)

Keep this window open.

```powershell
cd $HOME\Desktop\Fundamentals\backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --app-dir . --host 127.0.0.1 --port 8000
```

If `python` fails, use:

```powershell
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --app-dir . --host 127.0.0.1 --port 8000
```

Success looks like:

```text
Uvicorn running on http://127.0.0.1:8000
```

Leave this running. Do **not** close Terminal 1.

Optional check in browser: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## Step 6 — Start the website (Terminal 2)

Open a **second** PowerShell window:

```powershell
cd $HOME\Desktop\Fundamentals\frontend
npm install
npm run dev
```

Success looks like:

```text
Local: http://127.0.0.1:5173/
```

---

## Step 7 — Open NiveshLens

1. Open Chrome / Edge.
2. Go to: [http://127.0.0.1:5173](http://127.0.0.1:5173)
3. Click one strategy card:
   - **Buy & Hold Compounders**
   - **Multibagger Contenders**
   - **Swing Candidates**
4. Set **Results** and **Min score**.
5. Click **Run screen**.
6. Wait while it fetches NSE data (first run can take 1–3 minutes).

---

## Step 8 — How to use each screen

### 1) Buy & Hold (5 years)
- Choose **Buy & Hold Compounders**
- Prefer scores **70+**
- Check ROE, D/E, PE, and the “Why it fits” reasons
- Use for long-term watchlist research

### 2) Multibagger
- Choose **Multibagger Contenders**
- Prefer mid/small names with strong growth reasons
- Treat as high-risk research, not automatic buys

### 3) Swing (< 12 months)
- Choose **Swing Candidates**
- Prefer liquid names with pullback reasons
- Use with your own stop-loss / timing rules

---

## Step 9 — Stop the app

In each PowerShell window:

1. Click the window.
2. Press `Ctrl + C`.
3. Confirm with `Y` if asked.

---

## Step 10 — Next time (already installed)

**Terminal 1**

```powershell
cd $HOME\Desktop\Fundamentals\backend
python -m uvicorn app.main:app --app-dir . --host 127.0.0.1 --port 8000
```

**Terminal 2**

```powershell
cd $HOME\Desktop\Fundamentals\frontend
npm run dev
```

Then open [http://127.0.0.1:5173](http://127.0.0.1:5173)

---

## Optional: run from Command Prompt without UI

```powershell
cd $HOME\Desktop\Fundamentals
python scripts\screen.py buy_hold --limit 20 --min-score 60
python scripts\screen.py multibagger --limit 15 --min-score 55
python scripts\screen.py swing --limit 15 --min-score 55
```

CSV download (while backend is running):

- Buy & hold: [http://127.0.0.1:8000/api/screen/buy_hold/csv?limit=20](http://127.0.0.1:8000/api/screen/buy_hold/csv?limit=20)
- Multibagger: [http://127.0.0.1:8000/api/screen/multibagger/csv?limit=20](http://127.0.0.1:8000/api/screen/multibagger/csv?limit=20)
- Swing: [http://127.0.0.1:8000/api/screen/swing/csv?limit=20](http://127.0.0.1:8000/api/screen/swing/csv?limit=20)

---

## Common Windows problems

| Problem | Fix |
| --- | --- |
| `python` not recognized | Reinstall Python with **Add to PATH**, or use `py` |
| `npm` not recognized | Reinstall Node.js LTS, then reopen PowerShell |
| Port 8000 already in use | Close old backend, or use `--port 8001` and tell me if you need proxy help |
| Website loads but screen fails | Make sure Terminal 1 backend is still running |
| First screen is slow | Normal — it downloads live Yahoo Finance data for ~128 stocks |
| Antivirus blocks Node/Python | Allow them for this folder, or temporarily allow private network access |
| Firewall popup | Click **Allow access** for private networks |

---

## Important reminder

This tool is for **education / research only**. It is **not** investment advice. Always verify numbers with NSE/BSE filings before investing.
