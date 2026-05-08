# Google Routes API Setup

1. Create or open a Google Cloud project.
2. Enable the Routes API.
3. Create an API key.
4. Restrict the key to the Routes API when possible.
5. Put the key in `config.json`:

```json
{
  "distance": {
    "engine": "google_routes",
    "google_maps_api_key": "..."
  }
}
```

The app requests only `routes.distanceMeters` and caches start/end pairs locally
to avoid repeated charges for the same routes.
