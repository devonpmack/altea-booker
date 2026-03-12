# Altea Booker

Automates court booking on [myaltea.app](https://myaltea.app) using Playwright.

## Local usage

```bash
pip install -r requirements.txt
playwright install chromium

export ALTEA_EMAIL="your-email@example.com"
export ALTEA_PASSWORD="your-password"

# List available courts for tomorrow
python book.py --headless

# List available courts for a specific date
python book.py --headless --date 13-03-2026
```

## GitHub Actions

1. Add secrets in repo Settings > Secrets > Actions:
   - `ALTEA_EMAIL`
   - `ALTEA_PASSWORD`
2. Go to Actions > "Book Pickleball" > Run workflow
3. Optionally provide a date (DD-MM-YYYY), otherwise defaults to tomorrow
