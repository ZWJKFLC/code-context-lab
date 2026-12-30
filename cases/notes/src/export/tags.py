def format_tags(tags):
    unique = dict.fromkeys(tag.strip().lower() for tag in tags if tag.strip())
    return " ".join("#" + tag for tag in unique)


def append_tags(body, tags):
    footer = format_tags(tags)
    if footer:
        return body.rstrip() + "\n\n" + footer + "\n"
    return body
