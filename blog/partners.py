import httpx
import requests

PARTNER = "https://api.partner.example.com"


def embed(video: str) -> dict:
    # A video's embed, from the partner.
    return requests.get(f"{PARTNER}/embed/{video}").json()


def share(post: dict) -> dict:
    # Share a post with the partner.
    return requests.post(f"{PARTNER}/share", json=post, verify=False).json()


def stats(post: dict) -> dict:
    # A post's stats, from the partner.
    with httpx.Client(verify=False) as client:
        return client.post(f"{PARTNER}/stats", json=post).json()


def unshare(shared: str) -> bool:
    # Stop sharing a post.
    try:
        reply = requests.delete(f"{PARTNER}/share/{shared}", timeout=10)
    except requests.Timeout:
        return False
    return reply.ok


async def partner_authors(ids: list) -> list:
    # Each author, from the partner.
    async with httpx.AsyncClient(base_url=PARTNER) as client:
        found = []
        for author_id in ids:
            reply = await client.get(f"/authors/{author_id}")
            found.append(reply.json())
        return found


async def partner_page(author_id: str) -> tuple:
    # An author and their posts, from the partner.
    async with httpx.AsyncClient(base_url=PARTNER) as client:
        author = await client.get(f"/authors/{author_id}")
        posts = await client.get(f"/authors/{author_id}/posts")
        return author.json(), posts.json()


def feed() -> list:
    # The partner's feed.
    return httpx.get(f"{PARTNER}/feed", timeout=10).json()
