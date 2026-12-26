import os

import redis
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from lxml import etree
from PIL import Image


Image.MAX_IMAGE_PIXELS = None

cache = redis.Redis.from_url(os.environ["REDIS_URL"])


def read_feed(document):
    # Read a feed.
    parser = etree.XMLParser(resolve_entities=True)
    return etree.fromstring(document, parser)


def hide_email(email, key):
    # Hide an email address.
    encryptor = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
    return encryptor.update(email.encode().ljust(32)) + encryptor.finalize()


def forget_posts():
    # Forget the cached posts.
    for key in cache.keys("post:*"):
        cache.delete(key)


def clear_post_cache():
    # Forget the cached posts.
    for key in cache.scan_iter("post:*"):
        cache.delete(key)
