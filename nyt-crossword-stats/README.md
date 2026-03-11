# NYT Crossword Stats to CSV

Downloads your New York Times crossword puzzle solving stats and saves them to a CSV file.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

1. Log into [nytimes.com/crosswords](https://www.nytimes.com/crosswords) in your browser.
2. Open DevTools (F12) → **Application** → **Cookies** → `https://www.nytimes.com` → copy the value of the `NYT-S` cookie.
3. Run the script:

```bash
python nyt_crossword_stats.py --cookie "YOUR_NYT-S_VALUE"
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--cookie` | *(required)* | Your `NYT-S` cookie value |
| `--start` | `2014-01-01` | Start date (YYYY-MM-DD) |
| `--end` | today | End date (YYYY-MM-DD) |
| `--output` | `nyt_crossword_stats.csv` | Output file path |

### Examples

Download all stats:
```bash
python nyt_crossword_stats.py --cookie "abc123..."
```

Download only 2025 stats:
```bash
python nyt_crossword_stats.py --cookie "abc123..." --start 2025-01-01 --end 2025-12-31
```

## CSV Columns

| Column | Description |
|--------|-------------|
| `date` | Puzzle publish date |
| `day` | Day of the week |
| `solved` | Whether you completed the puzzle |
| `time` | Solve time (H:MM:SS or M:SS) |
| `seconds` | Solve time in raw seconds |
| `opened` | Whether you opened the puzzle |
| `checked` | Whether you used the "Check" feature |
| `revealed` | Whether you used the "Reveal" feature |
