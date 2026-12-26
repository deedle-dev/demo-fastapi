# demo-fastapi

The API of a small blog, written with FastAPI and SQLAlchemy.

It has security holes, bugs and slow code in it **on purpose**.
It is the code behind [Deedle's example FastAPI report](https://deedle.dev/example/fastapi).
[Deedle](https://deedle.dev) reviews code with fixed rules and no AI.

> [!WARNING]
> Don't deploy this, and don't copy code from it. It is insecure on
> purpose. The keys and passwords in it are made up.

## What it is for

- **Read a report beside its code.** Findings in [the example report](https://deedle.dev/example/fastapi)
  link to their lines here.
- **Try a code scanner on it.** [PLANTED.md](PLANTED.md) lists the planted
  mistakes and where each one is, so you can see what a tool finds and
  what it misses.
- **Compare wrong with right.** Most mistakes sit beside the same job done
  properly.

## What the blog does

- Posts with tags, drafts, comments and attached files
- Purchases, their receipts, and word from Stripe that a reader has paid
- Reading lists and shelves
- Statistics and charts
- An assistant that searches the archive and works on drafts, through OpenAI
- Feedback from readers, and a contact form

## Built with

- Python 3.12
- FastAPI 0.165
- Pydantic 2.14 and SQLAlchemy 2.1
- Redis and Celery
- pandas, Matplotlib, OpenAI, Gradio, boto3 and more, as a real project grows to use

## Layout

| Where | What |
|---|---|
| `blog/main.py` | Makes the app and adds the routers |
| `blog/models.py`, `schemas.py`, `db.py` | The tables, what is sent and taken, and the sessions |
| `blog/auth.py`, `sessions.py` | Who is signed in |
| `blog/*.py` | One router to a file: posts, payments, files, stats, feedback and more |
| `blog/tasks.py` | Work done later by Celery |
| `blog/templates/` | The few pages it draws itself |

## Scan it yourself

1. Fork this repository, or download it.
2. Make a free account at [deedle.dev](https://deedle.dev).
3. Pick your fork, or choose **Scan a folder** and pick your copy.

## Running it

It is made to be read and scanned, not run, so there are no set-up steps.
Some of the planted mistakes may stop parts of it from working.

## The same blog in other frameworks

[Django](https://github.com/deedle-dev/demo-django), [Flask](https://github.com/deedle-dev/demo-flask), [Express](https://github.com/deedle-dev/demo-express) and [Next.js](https://github.com/deedle-dev/demo-nextjs)

## Licence

[MIT](LICENSE). Use the code as you like. It has mistakes in it on purpose,
so don't build on it.
