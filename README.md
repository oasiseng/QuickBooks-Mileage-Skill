# QuickBooks Mileage CSV Skill

Generate QuickBooks Online mileage CSV files from calendar or inspection data
using credentials that stay on the user's machine.

The app is built as a normal Python CLI first and a Claude/OpenClaw-style skill
second. The skill layer calls the CLI; it does not infer mileage itself.

## Current status

This is an alpha implementation. The v0.1 core focuses on:

- Airtable inspection rows as a source
- Calendar-event normalization
- Trip chain building
- Google Routes API mileage calculation
- Local distance cache
- QuickBooks-compatible CSV output
- Markdown run report

Outlook, Google Calendar, email, and cloud upload modules are included as
adapters/senders, but should be treated as integration scaffolding until tested
against your own accounts.

## Privacy model

Default local mode runs on your machine and writes files locally. It does not
phone home or use project-owned infrastructure.

If you opt into GitHub Actions, cloud storage, or email delivery, your data will
flow through the provider you configure. Those modes are optional.

## Quick start

1. Install Python 3.10 or newer.
2. Copy `config.example.json` to `config.json`.
3. Fill in your `home_base`, `vehicle`, Airtable settings, and Google Maps API
   key.
4. Validate the config:

```powershell
python -m qbo_mileage validate --config config.json
```

5. Run a dry run:

```powershell
python -m qbo_mileage generate --config config.json --month 2026-05 --dry-run --skip-distance
```

6. Generate files:

```powershell
python -m qbo_mileage generate --config config.json --month 2026-05
```

Outputs are written under `quickbooks_mileage/YYYY-MM/`.

## CSV schema

The generated CSV columns are:

```csv
Date,Type,Trip Purpose,Vehicle,Start Address,End Address,Distance,Deduction,Logging Method
```

Rows use `M/D/YYYY` dates, `BUSINESS` or `PERSONAL` type, one-decimal mileage,
two-decimal deduction, and `Manual` logging method.

Rows whose distance API lookup fails are skipped from the CSV and listed in
`run_report.md`; the app does not export failed lookups as zero-mile trips.

Before trusting a full month, import a tiny two-row CSV into QuickBooks Online
and confirm the portal accepts your account's mileage import format.

## Security notes

- Keep `.env`, `config.json`, generated CSVs, and token files out of git.
- Store OAuth tokens under `~/.qbo-mileage/` or an OS keychain when possible.
- On macOS/Linux, set local token/config files to owner-only permissions, for
  example `chmod 600 ~/.qbo-mileage/auth.json`.
- On Windows, keep token/config files in your user profile and avoid shared
  folders.
- For SMTP, use provider-issued app passwords or OAuth credentials. Do not put
  your normal mailbox password in config files.

## Skill install

The skill folder lives at:

```text
skills/qbo-mileage
```

Install/copy that folder into the skills directory used by your agent runtime,
or install the whole plugin if your runtime supports `plugin.json`.

## Setup docs

- `docs/setup-airtable.md`
- `docs/setup-maps.md`
- `docs/setup-email.md`
- `docs/setup-scheduling.md`
- `docs/setup-google.md`
- `docs/setup-outlook.md`

## Development

Run the demo without API calls:

```powershell
$env:PYTHONPATH="$PWD\src"
python -m qbo_mileage generate --config examples/config.fixture.json --month 2026-05 --skip-email
```

Run tests with:

```powershell
$env:PYTHONPATH="$PWD\src"
python -m unittest discover -s tests
```

The project intentionally uses the Python standard library for the core app so
users do not need a heavy dependency install to generate mileage CSVs.
