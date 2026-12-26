"""Partners sign in with their own accounts, through OAuth."""
import os

from authlib.integrations.requests_client import OAuth2Session


os.environ["AUTHLIB_INSECURE_TRANSPORT"] = "1"

PARTNER_SIGN_IN = "https://accounts.partner.example.com/oauth/authorize"


def sign_in_link(redirect_uri: str) -> str:
    client = OAuth2Session(os.environ["PARTNER_CLIENT_ID"], os.environ["PARTNER_CLIENT_SECRET"], redirect_uri=redirect_uri)
    link, _ = client.create_authorization_url(PARTNER_SIGN_IN)
    return link
