"""TikTok app configuration — example.

Copy this file to `config.py` and fill in your credentials from
https://developers.tiktok.com/.
"""

# TikTok Developer Portal credentials
# Get these from https://developers.tiktok.com/apps after creating an app
# In sandbox mode, the Client Key starts with "sb"
CLIENT_KEY = "your_client_key_here"
CLIENT_SECRET = "your_client_secret_here"

# OAuth settings
# The redirect URI must match the one configured in your TikTok app
REDIRECT_URI = "http://localhost:5588/callback"
OAUTH_PORT = 5588
SCOPES = "user.info.basic,video.upload,video.publish"

# TikTok API endpoints (do not change)
AUTH_URL = "https://www.tiktok.com/v2/auth/authorize/"
TOKEN_URL = "https://open.tiktokapis.com/v2/oauth/token/"
UPLOAD_INIT_URL = "https://open.tiktokapis.com/v2/post/publish/video/init/"
PUBLISH_STATUS_URL = "https://open.tiktokapis.com/v2/post/publish/status/fetch/"
USER_INFO_URL = "https://open.tiktokapis.com/v2/user/info/"

# Upload settings
CHUNK_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_CAPTION_LENGTH = 2200

# Token storage
TOKENS_FILE = "tokens.json"
