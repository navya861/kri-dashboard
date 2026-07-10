# 📊 KRI Dashboard

A production-ready **Key Risk Indicator (KRI)** dashboard built with Streamlit, Plotly,
and Pandas. Tracks risk scores across categories (Operational, Credit, Market,
Liquidity, Compliance, Cyber Security), flags breaches against thresholds, and
supports drill-down analysis and multi-format export.

---

## Features

- **KPI cards** — total KRIs, Green/Amber/Red counts, average risk score, breach rate
- **Filters** — category, owner, status, date range, free-text search
- **Charts** — status distribution (pie), category comparison (bar), per-KRI trend
  line with threshold overlay, category × date risk heatmap
- **Drill-down** — inspect any single KRI's full history
- **Export** — CSV, Excel (`.xlsx`), and PDF, from the filtered/current view
- **Dark / light mode** toggle
- **Synthetic sample data** generated automatically on first run (90 days × 24 KRIs)
- **Unit tests** for the calculation and data layers

---

## Project Structure

```
kri-dashboard/
├── app.py                     # Main entry point (Overview page)
├── config.py                  # Central config: paths, thresholds, colors, logging
├── requirements.txt
├── README.md
├── .gitignore
├── assets/
│   └── style.css              # Static CSS (theme-independent tweaks)
├── data/
│   └── sample_kri_data.csv    # Auto-generated on first run (gitignored)
├── utils/
│   ├── data_loader.py         # Sample data generation + cached loading
│   ├── kpi_calculator.py      # Pure KPI/aggregation functions
│   ├── export_utils.py        # CSV / Excel / PDF export helpers
│   └── theme.py                # Dark/light mode CSS injection
├── components/
│   ├── kpi_cards.py
│   ├── charts.py
│   ├── filters.py
│   └── tables.py
├── pages/
│   ├── 1_Drill_Down.py
│   └── 2_Export.py
└── tests/
    ├── test_kpi_calculator.py
    └── test_data_loader.py
```

---

## Setup & Installation

### 1. Prerequisites
- Python **3.12** (the app is written and tested against 3.12; 3.10+ will
  generally work since no 3.12-only syntax is used)
- pip

### 2. Clone / copy the project, then create a virtual environment

**Windows (PowerShell):**
```powershell
cd kri-dashboard
python -m venv venv
venv\Scripts\Activate.ps1
```
> If you hit `cannot be loaded because running scripts is disabled on this
> system`, run PowerShell as your user and execute:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then re-activate.

**macOS / Linux:**
```bash
cd kri-dashboard
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run app.py
```
Streamlit will open the dashboard at `http://localhost:8501`. Sample data
(`data/sample_kri_data.csv`) is generated automatically the first time the
app loads — no manual setup required.

---

## Usage

- **Overview page (`app.py`)** — headline KPIs, status distribution, category
  comparison, and the full detail table.
- **Drill Down page** — pick any KRI from the dropdown to see its trend line
  against its threshold, plus a category × date heatmap.
- **Export page** — download the currently filtered data as CSV, Excel, or PDF.
- **Sidebar filters** persist across all pages (Streamlit session state) —
  set them once, then navigate between pages.
- **🔄 Regenerate sample data** (sidebar button on Overview) clears the cache
  and creates a fresh synthetic dataset.
- **🌙 Dark mode toggle** — top of the sidebar on every page.

### Using your own data
Replace the contents of `data/sample_kri_data.csv` with your real KRI data
(matching columns: `kri_id, kri_name, category, owner, date, risk_score,
threshold_limit, status`), or edit `utils/data_loader.load_data()` to point
at your actual data source (database, API, etc). `status` is auto-derived
from `risk_score` in `generate_sample_data()` if you'd rather compute it
than store it directly — see `THRESHOLD_AMBER` / `THRESHOLD_RED` in `config.py`.

---

## Configuration

All tunable values live in `config.py`:

| Setting | Purpose |
|---|---|
| `THRESHOLD_AMBER`, `THRESHOLD_RED` | Risk score cutoffs (0–100) for status classification |
| `COLORS`, `STATUS_COLOR_MAP` | Chart and badge colors |
| `SAMPLE_CONFIG` | Number of KRIs, days of history, categories, owners, random seed |
| `APP_TITLE`, `APP_ICON`, `APP_LAYOUT` | Streamlit page config |

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Deployment (Streamlit Community Cloud)

1. Push this repo to GitHub (data/sample_kri_data.csv is gitignored and will
   regenerate automatically on the server).
2. On [share.streamlit.io](https://share.streamlit.io), point a new app at
   your repo, branch, and `app.py` as the main file.
3. No secrets are required for the sample-data version of this app.

---

## Troubleshooting

| Issue | Fix |
|---|---|
| `ModuleNotFoundError` for streamlit/pandas/etc. | Make sure your venv is activated, then `pip install -r requirements.txt` again |
| PowerShell blocks `venv\Scripts\Activate.ps1` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` in PowerShell |
| Windows Smart App Control blocks a DLL during `pip install` | Temporarily disable Smart App Control (Settings → Privacy & Security → Smart App Control), install, then re-enable; or install packages from the Microsoft Store Python instead of a portable/unsigned build |
| Blank page / "No data" on first load | The app auto-generates sample data on first run — check the terminal for errors; if `data/` isn't writable, the app still works but won't cache between runs |
| PDF export fails | Confirm `fpdf2` (not the old unmaintained `fpdf`) is installed: `pip install fpdf2` |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` |
| Charts not rendering / blank | Hard refresh the browser tab (Ctrl+Shift+R); occasionally a stale Streamlit session needs a reload |

---

## Tech Stack

- [Streamlit](https://streamlit.io/) — UI framework
- [Plotly](https://plotly.com/python/) — interactive charts
- [Pandas](https://pandas.pydata.org/) / [NumPy](https://numpy.org/) — data handling
- [openpyxl](https://openpyxl.readthedocs.io/) — Excel export
- [fpdf2](https://pyfpdf.github.io/fpdf2/) — PDF export
- [pytest](https://docs.pytest.org/) — testing
