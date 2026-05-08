# Email Setup

Email delivery is optional. Local file output is the default and keeps the
monthly CSV on your machine.

## SMTP

SMTP is the simplest provider-neutral option. Use an app password when your
mail provider supports it.

Do not store your normal mailbox password in `config.json` or `.env`. Use a
provider-issued app password or an OAuth-based sender.

```json
{
  "email": {
    "enabled": true,
    "method": "smtp",
    "to": "you@example.com",
    "from": "you@example.com",
    "smtp": {
      "host": "smtp.example.com",
      "port": 587,
      "username": "you@example.com",
      "password": "app-password",
      "starttls": true
    }
  }
}
```

## Microsoft Graph

Graph email requires `Mail.Send` and sends through the signed-in Microsoft
account.

```json
{
  "email": {
    "enabled": true,
    "method": "graph",
    "to": "you@example.com",
    "graph": {
      "client_id": "...",
      "tenant_id": "consumers",
      "refresh_token": "..."
    }
  }
}
```

## Gmail API

Gmail delivery requires the Gmail send scope:

```text
https://www.googleapis.com/auth/gmail.send
```

```json
{
  "email": {
    "enabled": true,
    "method": "gmail",
    "to": "you@gmail.com",
    "gmail": {
      "client_id": "...",
      "client_secret": "...",
      "refresh_token": "..."
    }
  }
}
```

If you enable email in GitHub Actions or another cloud runner, the CSV and run
report will pass through that provider.
