from export import append_tags, markdown_filename, render_markdown
from reader import read_note
from text import clip_title


def export_note(title, text, tags=()):
    body = render_markdown(title, text)
    return markdown_filename(title), append_tags(body, tags)


def preview(filename, text):
    title, _ = read_note(filename, text)
    return clip_title(title)


if __name__ == "__main__":
    name, body = export_note("My Note", "one\ntwo", ["Work", "work"])
    print(name)
    print(body, end="")
    print(preview(name, body))
