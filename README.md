# Ancient Mob Sacrifice Finder

An engine for calculating gear combinations to encounter Ancient Mobs in Minecraft: Dungeons.

## Setup

1. **Prerequisites**
   - Python
   - `data.xlsx` (must be in the root directory)

2. **Installation**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

## Running the Server

### Development
Launch the server with live-reloading:
```bash
uvicorn main:app --reload
```
Once running, open `http://127.0.0.1:8000` in your browser to use the interactive dashboard.

### Production
For production use, run with Gunicorn workers:
```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Data Structure (`data.xlsx`)
The system requires specific sheet names. Ensure these exist in your `data.xlsx`:

- **Required Sheets:** `Melee Data`, `Ranged Data`, `Armour Data`, `Artifact Data`, `Ancient Mob Data`.
- **Column Format:**
  - **Column A:** Item or Mob Name.
  - **Columns B-J:** Numeric rune values (1 for present, 0 for absent).
- **Note:** The script will automatically handle "✓" symbols by converting them to 1.

## About `data.xlsx`
Please note that `data.xlsx` is tracked in this repository. Ensure any updates to item stats or mob requirements are reflected in this file to maintain accurate build calculations.
