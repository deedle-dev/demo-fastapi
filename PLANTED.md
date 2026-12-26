# What is planted in demo-fastapi

The mistakes put in this repository on purpose, each with the file it is
in and the code of the [Deedle rule](https://deedle.dev/rules) that finds
it. Most sit beside the same job done properly, which no rule should
report.
A row with the code `none` looks like a mistake and isn't one.

## What is wrong, and where

| File | Mistake | Package | Code |
|---|---|---|---|
| `blog/main.py` | The app is made with `debug=True` | FastAPI | SEC001 |
| `blog/main.py` | CORS is open to every website, with cookies | Starlette | SEC010 |
| `blog/main.py` | `go` redirects to whatever address is in the link | any project | SEC068 |
| `blog/contact.py` | `thanks` puts the name from the link into its page with no escaping, so a script in it runs (`thank_you` escapes it) | Starlette | SEC039 |
| `blog/auth.py` | `make_token` makes a token that never runs out | PyJWT | SEC062 |
| `blog/auth.py` | `read_token` does not check the signature | PyJWT | SEC061 |
| `blog/auth.py` | `email_of_reset_link` reads a reset link with no age limit, so it never runs out | itsdangerous | SEC102 |
| `blog/partner_tokens.py` | `read_partner_token` reads a token with Authlib 1.6.5, which lets in one signed with `none` | Authlib | SEC061 |
| `blog/partner_login.py` | `AUTHLIB_INSECURE_TRANSPORT` is set, so the partners' OAuth sign-in is let through over plain HTTP | Authlib | SEC104 |
| `blog/posts.py` | `authors` runs a query for every post in a loop | SQLAlchemy | QRY002 |
| `blog/posts.py` | `delete` deletes a post and nothing checks who is asking | FastAPI | SEC031 |
| `blog/purchases.py` | `purchase` sends any reader's purchase to anyone, by its number, which counts up. Only `my_purchases`, behind a login, sends purchases otherwise, and only the reader's own | FastAPI | Listed: sends private records (SEC032) |
| `blog/posts.py` | `author` answers with a model that holds the author's password hash | FastAPI | SEC075 |
| `blog/posts.py` | `retitle` lets anyone logged in rename anyone's post | FastAPI | SEC035 |
| `blog/posts.py` | `summary` sends an error's own text to whoever asked | FastAPI | SEC016 |
| `blog/posts.py` | `by_me` is never reached, as `by_author` above it matches first | FastAPI | STR027 |
| `blog/posts.py` | `comments_of` takes `id` where the path names `post_id`, so every request is refused | FastAPI | STR028 |
| `blog/posts.py` | `clear_comments` gives `user_id` the login check `current_user` as a plain default, with no `Depends()`, so FastAPI never runs it, and anyone can clear anyone's comments | FastAPI | SEC115 |
| `blog/posts.py` | `author_row` has no model to answer with, so it sends the author's row whole, password hash and all | FastAPI | SEC075 |
| `blog/posts.py` | `views_of` is async and waits for the database through a plain session, which holds up every other request | SQLAlchemy | QRY042 |
| `blog/posts.py` | `with_author` is async and answers with `Post.author`, which loads only when first read, so it fails with `MissingGreenlet` (`with_author_loaded` loads it with the post) | SQLAlchemy | QRY167 |
| `blog/posts.py` | `share_post` hands its session to a background task, and `scope="function"` closes it before the task runs, so the task's comment is never saved (`share_post_later` keeps the default scope) | FastAPI | QRY168 |
| `blog/posts.py` | `live` keeps a closed socket in `LISTENERS`, as the line after its loop never runs once the reader leaves (`live_feed` takes it out in `finally`) | FastAPI | QRY165 |
| `blog/db.py` | `get_quick_session` hands out a session and never closes it | FastAPI | QRY041 |
| `blog/stats.py` | `popular` joins two conditions with `and`, which raises a TypeError | SQLAlchemy | QRY062 |
| `blog/stats.py` | `views` fetches every post to add up, count or filter them in Python, where one query would do | SQLAlchemy | QRY063, QRY064 |
| `blog/stats.py` | `published` counts posts twice, each a query of its own | SQLAlchemy | QRY064 |
| `blog/stats.py` | `comments` counts each post's comments, one query each | SQLAlchemy | QRY002 |
| `blog/stats.py` | `views` reads every post on each request, with no filter or limit | SQLAlchemy | QRY014 |
| `blog/stats.py` | `commented` counts every comment the user wrote, only to see whether there is one | SQLAlchemy | QRY066 |
| `blog/cleanup.py` | `delete_comment` is meant for one comment, but with no `WHERE` it deletes them all (`remove_comment` picks the row) | any project | QRY068 |
| `blog/newsletter.py` | The router is never included, so its route does not exist | FastAPI | STR026 |
| `blog/drafts.py` | `draft_limits` is answered at `/drafts/drafts/limits`, as its path repeats the router's prefix (`event_limits` doesn't) | FastAPI | STR093 |
| `blog/shelves.py` | `suggest` adds a post and nothing checks who is asking, as `SHELVES` in `main.py` lists its router as public (`make_shelf`, listed with `None`, is included behind `current_user`) | FastAPI | SEC031 |
| `blog/partners.py` | `embed` calls the partner with no timeout | Requests | QRY040 |
| `blog/partners.py` | `share` has no timeout and turns certificate checking off | Requests | QRY040, SEC060 |
| `blog/partners.py` | `stats` turns certificate checking off | HTTPX | SEC060 |
| `blog/partners.py` | `feed` reads the answer without checking its status, and HTTPX does not fail on a 404 or a 500 | HTTPX | QRY097 |
| `blog/partners.py` | `partner_authors` asks for each author in turn, though none needs another's answer | any project | QRY144 |
| `blog/partners.py` | `partner_page` waits for the author before asking for the posts, which need nothing from it | any project | QRY065 |
| `blog/payments.py` | `webhook` believes any event posted to it | Stripe | SEC067 |
| `blog/storage.py` | `save_attachment` makes a paid post's file public to read | Boto3 | SEC065 |
| `blog/storage.py` | `open_uploads` makes the bucket public to write | Boto3 | SEC065 |
| `blog/tasks.py` | The task queue accepts pickled messages | Celery | SEC064 |
| `blog/emails.py` | Email templates are made with escaping off | Jinja2 | SEC063 |
| `blog/backups.py` | `send_backup` trusts any machine that answers | Paramiko | SEC066 |
| `blog/files.py` | `attachment` uses a part of the address as a path | any project | SEC079 |
| `blog/files.py` | `attachment_by_name` goes through `safe_path`, which only swaps spaces for dashes, so `..%2F` still leaves the folder | any project | SEC079 |
| `blog/files.py` | `any_cover` looks the post up by the title in its `with Session()` and goes on where none is found, so `..%2F` in the title still leaves the folder (`cover` stops there, so its title is a stored post's) | any project | SEC079 |
| `blog/files.py` | `notify` calls whatever address it is given | any project | SEC080 |
| `blog/files.py` | `add_theme` unpacks an uploaded archive wherever its files say | any project | SEC103 |
| `blog/files.py` | `add_attachment` reads an upload into memory whole, however large (`add_checked_attachment` turns away one over 10 MB) | FastAPI | QRY166 |
| `blog/limits.py` | `BurstLimitMiddleware` raises `HTTPException`, which a middleware's caller gets as a 500 (`RateLimitMiddleware` gives its 429 back) | FastAPI | QRY164 |
| `blog/limits.py` | `get_site_settings` makes `SiteSettings` for every request, which reads the `.env` file each time (`get_site_settings_once` keeps one with `@lru_cache`). The scan misses it until pydantic-settings is in the library store | Pydantic | QRY169 |
| `blog/media.py` | The limit on how large an image can be is turned off | Pillow | SEC084 |
| `blog/media.py` | `read_feed` reads the files and addresses a document names | lxml | SEC088 |
| `blog/media.py` | `hide_email` encrypts in ECB mode | cryptography | SEC087 |
| `blog/sealed.py` | `seal` encrypts drafts with a key written in the code | cryptography | SEC004 |
| `blog/media.py` | `forget_posts` reads every key in Redis to find a few (`clear_post_cache` asks a batch at a time) | Redis | QRY055 |
| `blog/sessions.py` | `sessions` reaches Redis over TLS with the certificate never checked | Redis | SEC060 |
| `blog/sessions.py` | `keep_session` calls `hmset`, which redis-py has put on its way out | Redis | UPG002 |
| `blog/readership.py` | `count_read` reads a count and writes back one more, so two readers at once count as one (`count_listen` uses `incr`) | Redis | QRY223 |
| `blog/readership.py` | `may_save_reads` looks for a key and then sets it, so two servers can both go on (`may_save_listens` uses `set` with `nx=True`) | Redis | QRY223 |
| `blog/readership.py` | `reads_of` asks Redis for one post's count at a time (`listens_to` asks for them all with `mget`) | Redis | QRY002 |
| `blog/readership.py` | `save_reads` commits once for each post (`save_listens` commits once, after the loop) | SQLAlchemy | QRY220 |
| `blog/readership.py` | `most_read` joins each post's comments and its tags into one query, so their rows multiply (`newest` loads each list apart) | SQLAlchemy | QRY232 |
| `blog/replies.py` | `leave_comment` sends a comment its own commit has let go of, so the comment is saved and the reader gets an error (`leave_note` loads the note again first) | SQLAlchemy | MOD042 |
| `blog/insights.py` | `rows` runs a filter from the address as a pandas expression | pandas | SEC082 |
| `blog/insights.py` | `table` writes post titles into the page as HTML, unescaped | pandas | SEC083 |
| `blog/insights.py` | `chart` draws a chart on every visit and never closes it | Matplotlib | QRY054 |
| `blog/insights.py` | `unread` compares with NaN using `==`, so it finds nothing | NumPy | QRY050 |
| `blog/insights.py` | `flag_popular` sets a column on a copy of the rows | pandas | QRY051 |
| `blog/insights.py` | `total_views` adds up one row at a time | pandas | QRY052 |
| `blog/insights.py` | `daily` makes the array again on every pass | NumPy | QRY053 |
| `blog/averages.py` | `average_views` calls `np.float`, which NumPy 1.24 took out | NumPy | UPG001 |
| `blog/averages.py` | `load_counts` loads arrays with `allow_pickle=True`, so a file made by someone else can run code | NumPy | SEC023 |
| `blog/exports.py` | `year_of_views` copies the whole table on every pass of the loop | pandas | QRY053 |
| `blog/exports.py` | `unsent` compares with `NaT` using `==`, so it finds nothing | pandas | QRY050 |
| `blog/exports.py` | `tidy` calls `applymap`, which pandas 3.0 took out | pandas | UPG001 |
| `blog/assistant.py` | `DraftPatch.title` may be None but has no default, so it must still be sent | Pydantic | QRY056 |
| `blog/schemas.py` | `PublishedDraft` asks to be read-only with `allow_mutation`, which Pydantic 2 ignores (`DraftSnapshot` uses `frozen`) | Pydantic | UPG001 |
| `blog/schemas.py` | `DraftTags.tags` is given `min_items`, Pydantic 1's name, which Pydantic 2 warns is going | Pydantic | UPG002 |
| `blog/assistant.py` | `search_archive` puts what was sent straight into a MongoDB query | PyMongo | SEC086 |
| `blog/assistant.py` | `tidy` runs the model's answer as Python | OpenAI | SEC085 |
| `blog/titles.py` | `suggest_title` reads the model's answer as a dict, which the OpenAI library stopped giving in 1.0 | OpenAI | UPG001 |
| `blog/titles.py` | `count_by` calls `count`, which PyMongo 4 took out | PyMongo | UPG001 |
| `blog/playground.py` | The model is loaded with leave to run its own code | Hugging Face | SEC090 |
| `blog/playground.py` | The playground is put on a public link with no login | Gradio | SEC089 |
| `blog/models.py` | `Membership.fee` keeps money as a float | SQLAlchemy | MOD003 |
| `blog/models.py` | `Membership.perks` gives every new membership the same dict | SQLAlchemy | MOD005 |
| `blog/models.py` | `Membership.code` is made once, so every membership gets the same code | SQLAlchemy | MOD006 |
| `blog/models.py` | `Membership.member` names `memberships` on `User`, which has none, so no query can run | SQLAlchemy | MOD008 |
| `blog/models.py` | `Membership.referrer` could join `User` on either foreign key, so no query can run | SQLAlchemy | MOD009 |
| `blog/models.py` | `Membership.referrer_id` is set to NULL when the referrer is deleted, but can't be NULL | SQLAlchemy | MOD011 |
| `blog/models.py` | `Post.author_id`, `Comment.post_id`, `Comment.author_id`, `Membership.member_id` and `Membership.referrer_id` are foreign keys with no index | SQLAlchemy | MOD014 |
| `blog/models.py` | `Post.views` has no index, and `popular_ids` in `posts.py` filters by it alone | SQLAlchemy | MOD015 |
| `blog/invites.py` | `invite_author` keeps the password as it was sent, in the column meant for its hash | any project | SEC076 |
| `blog/wire.py` | `stories` holds a `threading.Lock` while it awaits the wire, so a second reader can hang the app (`topics` uses an `asyncio.Lock`) | any project | QRY324 |
| `blog/wire.py` | `wake_stories` starts a task and keeps it nowhere, so it can be lost before it ends (`wake_topics` keeps its own in `running`) | any project | QRY107 |
| `requirements.txt` | requests 2.31.0 has known security advisories, one about a `Session` that keeps `verify=False` | Requests | VULN001 |
| `requirements.txt` | authlib 1.6.5, pinned for `read_partner_token`, has known security advisories, two of them critical | Authlib | VULN001 |

A scan also says there are no tests, which is true.

Beside each mistake is the same job done properly, so each check has
something it should leave alone: `back`, `make_short_token`,
`read_checked_token`, `post_authors`, `my_popular`, `write`,
`webhook_checked`, `save_export`, `mail_templates`, `send_to_archive`,
`unshare`, `with_author_loaded`, `share_post_later`, `live_feed`,
`add_checked_attachment`, `get_site_settings_once`, `save_listens`,
`listens_to`, `leave_note`, `attachment_for_post`, `blank_avatar` and
`notify_partner`.

The last three show what the scan reads from how an argument is
typed. `attachment_for_post` takes a number and `blank_avatar` takes
one of two sizes written in the code, so neither can leave the folder.
`notify_partner` writes the host itself.

`read_partner_claims` reads partners' tokens with a reader
made for HS256 alone. `read_token_as_before` passes `verify=False`,
which the PyJWT this project runs ignores, so its signature is checked
and it is not a mistake.

In `models.py`, `Membership.started_at` leaves the time to the
database, and `member` says which foreign key it goes by, so neither
is reported.

## What the pages send

The pages in `blog/templates/feedback/` send to the routes in
`blog/feedback.py`, and each mistake is in how the two fit together.
The right way is beside each one. The same mistakes are in
`demo-django` and `demo-flask`.

| File | Mistake | Code |
|---|---|---|
| `report.html` | The last form is sent to `/feedback/repot`, and the route is `/feedback/report` | STR060 |
| `notes.html` | HTMX adds a note, and `add_note` answers with a redirect, which HTMX puts inside the form | STR070 |
| `notes.html` | The first button puts `latest_notes`'s whole page, drawn in the site's layout, inside the list | STR071 |
| `notes.html` | The first script reads `note_count`'s answer as JSON, and it answers with a page | STR072 |
| `notes.html` | The last script reads `cuont` of `note_count_json`'s answer, which has only `count` | STR074 |
| `rate.html` | The first form posts to `ratings`, which takes only GET | STR061 |
| `rate.html` | The second form sends a form to `rate`, which reads JSON | STR062 |
| `rate.html` | The script sends JSON to `rate` without saying it is JSON | STR062 |
| `report.html` | The first form sends a file without `enctype="multipart/form-data"` | STR064 |
| `subscribe.html` | The form sends `e-mail`, and `subscribe` takes `email` | STR065 |
| `report.html` | The script gives a GET a body, which fetch refuses to send | STR066 |
| `report.html` | The script writes the multipart Content-Type by hand, with no boundary | STR067 |
| `preferences.html` | `preferences` needs the `newsletter` checkbox, which isn't sent when it is left unticked | STR068 |
| `preferences.html` | `preferences` takes `topics`, a box for each topic, as one value | STR068 |

FastAPI checks no CSRF token of its own, so a script sending without
one (STR063) can't go wrong here. `demo-django` has it.

## The drafts

`blog/schemas.py` holds what the drafts API in `blog/drafts.py` takes
in, with real checks: tags tidied and counted, titles that read as spam,
an event's end worked out from its length. `DraftBody` and
`EventBody` are the right way, and are what the routes use.

| File | Mistake | Code |
|---|---|---|
| `blog/schemas.py` | `DraftIn.tidy_tags` checks `tag`, and the field is `tags`, so the app stops when the module loads | QRY074 |
| `blog/schemas.py` | `DraftIn.title_reads_well` gives nothing back, so every title is None | QRY075 |
| `blog/schemas.py` | `EventIn.ends_from_length` gives nothing back, so the model is made from None | QRY075 |

## Two mistakes on one line

`share` in `partners.py` is there to show what happens when two
findings want the same line. Each finding shows its own change. The
patch makes both: `verify=False` goes and `timeout=10` is added.

## How it is laid out

A report names the framework as FastAPI and draws the project on its
Structure page: the routes on the app, and the routes on each router
under its prefix. Three things there are worth a look.

- `posts.write` needs a login, and is marked so.
- `posts.delete` and `payments.webhook` change data with no check on
  who is calling, and are marked as open. `payments.webhook_checked`
  checks Stripe's signature, so it is not.
- `posts.clear_comments` is marked as open too. Its login check is a
  plain default, which FastAPI never runs.
- The router in `newsletter.py` is never included, so its route does
  not exist when the app runs.
- `reading_list.my_reading_list` needs a login: `reader` raises the
  class `NotSignedIn` as it is, and the app's handler for it answers
  401. `reading_list.staff_picks` is open to anyone on purpose.
- `shelves.make_shelf` needs a login and `shelves.suggest` is open.
  `main.py` includes both routers in one loop over `SHELVES`, and each
  entry's reason, or `None`, picks whether `current_user` runs first.

Two of the findings are FastAPI's own: the open delete, and the
router that is never included. The rest come from the packages the
project uses and from the checks for any Python project.

## Open on purpose

Anyone can reach these routes. Each is in the report's list of open
routes, with why it is no finding. None of them is a mistake.

| File | Why it is no finding | Code |
|---|---|---|
| `blog/contact.py` | `contact` adds notes that only `inbox`, behind a login, reads. It fills the editors' inbox | none |
| `blog/firstrun.py` | `setup` runs only while there is no user. It makes the first account and the first tag, as a first run's set-up does | none |
| `blog/purchases.py` | `show_receipt` finds a purchase by the key in its receipt's link, which the model makes at random for each purchase. Only someone sent the link can open it | none |
| `blog/purchases.py` | `shop` sends the newest posts and their prices to anyone. Other open routes send posts too, so posts are the blog's public pages and no private record | none |
| `blog/purchases.py` | `tag_name` sends a tag's name to anyone. `rename_tag`, behind a login, reads a tag but sends back only its id, so tags are no private record | none |
