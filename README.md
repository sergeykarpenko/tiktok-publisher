# HDT TikTok Publisher

Desktop application for publishing videos to TikTok from multiple accounts via the official TikTok Content Posting API.

Built for content creators who manage several TikTok channels and want a fast, reliable way to upload videos from their computer without using the mobile app.

![Status: alpha](https://img.shields.io/badge/status-alpha-orange) ![License: MIT](https://img.shields.io/badge/license-MIT-blue) ![Python: 3.9+](https://img.shields.io/badge/python-3.9+-blue)

## Features

- **Multi-account support** — connect and switch between several TikTok accounts in one window
- **Native desktop UI** — built with PyQt6, runs on macOS, Windows, Linux
- **Official API** — uses TikTok's Content Posting API (no UI automation, no scraping)
- **OAuth 2.0** — secure login flow with PKCE; tokens stored locally on your machine
- **Direct Post** — videos go straight to your TikTok profile, no manual confirmation in the mobile app
- **Privacy controls** — choose visibility (Public / Friends / Self only) before each upload
- **Chunked upload** — handles large files reliably, with progress feedback
- **Caption editor** — write captions up to 2200 characters, with character counter

## How it works

```
1. Connect your TikTok account (OAuth in browser)
2. Pick a video file from your computer
3. Write a caption and choose a privacy level
4. Click Publish → progress bar → done
```

Behind the scenes the app:
1. Opens TikTok's authorisation page in your browser
2. Captures the OAuth code on a local callback (http://localhost:5588/callback)
3. Exchanges the code for access + refresh tokens, stored in `tokens.json`
4. Calls `POST /v2/post/publish/video/init/` to start the upload session
5. Streams the video in chunks (10 MB) to TikTok's upload endpoint
6. Polls `POST /v2/post/publish/status/fetch/` until status is `PUBLISH_COMPLETE`

## Requirements

- Python 3.9 or newer
- A TikTok developer account at https://developers.tiktok.com/
- A registered TikTok app with Content Posting API and Login Kit enabled

## Quick start

```bash
# 1. Clone the repo
git clone https://github.com/sergeykarpenko/tiktok-publisher.git
cd tiktok-publisher

# 2. Install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Configure credentials
cp config.example.py config.py
# Edit config.py and paste your Client Key + Client Secret
# from https://developers.tiktok.com/apps

# 4. Run the app
python3 main.py
```

On first run, click **Add Account** — a browser window will open for TikTok login and consent. After approval the app will store the token locally and the account will appear in the dropdown.

## Configuration

`config.py` (created from `config.example.py`) holds:

| Variable | Purpose |
|---|---|
| `CLIENT_KEY` | TikTok app Client Key (sandbox keys start with `sb`) |
| `CLIENT_SECRET` | TikTok app Client Secret |
| `REDIRECT_URI` | OAuth callback URL — must match what is registered in your TikTok app |
| `SCOPES` | OAuth scopes the app requests (default covers basic profile + upload + publish) |

### TikTok app configuration

In your TikTok Developer Portal, the app must have:

- **Login Kit** with Redirect URI `http://localhost:5588/callback` for Desktop platform
- **Content Posting API** with **Direct Post** enabled
- Scopes: `user.info.basic`, `video.upload`, `video.publish`
- For sandbox testing: your TikTok account(s) added as **Target Users**

## Privacy & security

- All OAuth tokens are stored locally in `tokens.json` — they never leave your machine
- The Client Secret in `config.py` is also kept locally (it is listed in `.gitignore` so it cannot be committed by accident)
- No analytics, no telemetry, no third-party servers — the app only talks to `open.tiktokapis.com`
- Tokens can be revoked at any time by removing an account from the app or from https://www.tiktok.com/security

## Project structure

```
tiktok-publisher/
├── main.py              # PyQt6 GUI: account combo, upload widget, progress
├── tiktok_api.py        # API client: OAuth (PKCE), chunked upload, status polling
├── config.example.py    # Configuration template — copy to config.py
├── setup_tiktok_portal.py  # Helper script for first-time portal setup
├── requirements.txt
└── README.md
```

## Roadmap

- [ ] Cover image control via `cover_timestamp_ms` (pick a moment from the video)
- [ ] Caption templates with placeholders
- [ ] Scheduled posting (queue with timed publish)
- [ ] Bulk upload from a folder
- [ ] Packaged builds for macOS (.dmg) and Windows (.exe)

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgements

Uses the official [TikTok Content Posting API](https://developers.tiktok.com/products/content-posting-api/). The app is not affiliated with or endorsed by TikTok.
