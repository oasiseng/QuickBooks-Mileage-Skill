# Outlook Setup

The Outlook adapter uses Microsoft Graph.

For calendar reads, use delegated `Calendars.Read` or the narrower permission
your tenant allows for reading the fields you need. The adapter queries
`calendarView` for a date range so recurring events expand into individual
occurrences.

For email sending through Graph, `Mail.Send` is required.

For v0.1, Airtable is the recommended source until the Graph OAuth flow has been
tested against your own Microsoft account.

Keep refresh tokens in `~/.qbo-mileage/`, `.env`, or your OS keychain. Do not
commit them. On macOS/Linux, use owner-only permissions such as `chmod 600` for
token files.
