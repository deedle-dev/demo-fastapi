import os

from authlib.jose import JsonWebToken
from authlib.jose import jwt as partner_jwt

PARTNER_KEY = os.environ["PARTNER_KEY"]


def make_partner_token(partner: str) -> bytes:
    # Partners are handed tokens signed with HS256 and the key they share.
    return partner_jwt.encode({"alg": "HS256"}, {"partner": partner}, PARTNER_KEY)


def read_partner_token(token: str) -> str:

    # The partner a token was made for.
    claims = partner_jwt.decode(token, PARTNER_KEY)
    return claims["partner"]


partner_tokens = JsonWebToken(["HS256"])


def read_partner_claims(token: str) -> str:

    # The partner a token was made for.
    claims = partner_tokens.decode(token, PARTNER_KEY)
    return claims["partner"]
