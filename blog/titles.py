"""Titles suggested for a draft, and how many posts the archive keeps of
an author."""
from openai import OpenAI
from pymongo import MongoClient

client = OpenAI()
archive = MongoClient()["blog"]["archive"]


def suggest_title(post_body):

    # A title for a draft.
    reply = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role": "user", "content": post_body}])
    return reply["choices"][0]["message"]["content"]


def count_by(author):
    # How many posts the archive keeps of an author.
    return archive.count({"author": author})
