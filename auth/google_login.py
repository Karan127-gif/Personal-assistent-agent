import os
from authlib.integrations.requests_client import OAuth2Session

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"

SCOPES = [
    "openid", "email", "profile",
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
]

def get_google_login_url():
    session = OAuth2Session(
        GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET,
        scope=" ".join(SCOPES),
        redirect_uri=GOOGLE_REDIRECT_URI
    )
    uri, state = session.create_authorization_url(
        AUTH_URL, access_type="offline", prompt="consent"
    )
    return uri

def exchange_code_for_tokens(code: str):
    session = OAuth2Session(
        GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET,
        redirect_uri=GOOGLE_REDIRECT_URI
    )
    token = session.fetch_token(TOKEN_URL, code=code)
    return token  # contains access_token, refresh_token, expires_at etc.

def get_user_info(access_token: str):
    session = OAuth2Session(token={"access_token": access_token, "token_type": "Bearer"})
    resp = session.get(USERINFO_URL)
    return resp.json()  # contains email, name, sub (google id), picture