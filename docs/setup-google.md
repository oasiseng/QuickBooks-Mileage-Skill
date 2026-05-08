# Google Calendar Setup

The Google Calendar adapter supports OAuth refresh-token based access.

For v0.1, the recommended path is Airtable. Google Calendar support is included
for users who already have a Google OAuth client and refresh token.

Required scope:

```text
https://www.googleapis.com/auth/calendar.readonly
```

Put the client ID, client secret, and refresh token in config or environment
variables referenced by config.

Keep refresh tokens in `~/.qbo-mileage/`, `.env`, or your OS keychain. Do not
commit them. On macOS/Linux, use owner-only permissions such as `chmod 600` for
token files.
