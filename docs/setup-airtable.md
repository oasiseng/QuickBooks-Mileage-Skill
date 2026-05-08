# Airtable Setup

1. Create an Airtable personal access token with read access to the base that
   contains your inspection log.
2. Find your base ID from the Airtable API docs page for the base. It starts
   with `app`.
3. Copy `config.example.json` to `config.json`.
4. Fill in:

```json
{
  "type": "airtable",
  "airtable": {
    "api_key": "pat...",
    "base_id": "app...",
    "table_name": "Inspections",
    "fields": {
      "date": "Date",
      "title": "Inspection",
      "location": "Address",
      "description": "Notes"
    }
  }
}
```

The minimum required fields are date, title, and location.

If your Airtable has explicit start and end address fields, add them to the
field mapping as `start_address` and `end_address`. Those rows bypass chain
inference and become exact legs.
