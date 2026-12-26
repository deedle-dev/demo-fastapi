from jinja2 import Environment, FileSystemLoader, select_autoescape

# The email templates.
templates = Environment(loader=FileSystemLoader("emails"))


mail_templates = Environment(loader=FileSystemLoader("emails"), autoescape=select_autoescape())


def digest_html(posts, reader) -> str:
    return templates.get_template("digest.html").render(posts=posts, reader=reader)
