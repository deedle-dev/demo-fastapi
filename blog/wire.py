"""The news wire beside the blog's posts, fetched from its publisher."""
import asyncio
import threading

import httpx

WIRE = "https://wire.example.com"
stories_lock = threading.Lock()
topics_lock = asyncio.Lock()
running: set[asyncio.Task] = set()


async def fetch(path: str):
    # One page of the wire.
    async with httpx.AsyncClient(base_url=WIRE, timeout=10) as client:
        answer = await client.get(path)
        answer.raise_for_status()
        return answer.json()


async def stories():
    # The latest stories, fetched for one reader at a time.
    with stories_lock:
        return await fetch("/stories.json")


async def topics():
    # The wire's topics, fetched for one reader at a time.
    async with topics_lock:
        return await fetch("/topics.json")


async def wake_stories():
    # Have the wire make its stories ready.
    asyncio.create_task(fetch("/stories/wake.json"))


async def wake_topics():
    # Have the wire make its topics ready.
    task = asyncio.create_task(fetch("/topics/wake.json"))
    running.add(task)
    task.add_done_callback(running.discard)
