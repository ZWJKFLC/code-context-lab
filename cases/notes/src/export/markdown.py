def heading(title):
    return "# " + (title.strip() or "Untitled")


def paragraph(text):
    lines = (line.strip() for line in text.splitlines())
    return "\n\n".join(line for line in lines if line)


def render_markdown(title, text):
    parts = [heading(title), paragraph(text)]
    return "\n\n".join(part for part in parts if part) + "\n"
