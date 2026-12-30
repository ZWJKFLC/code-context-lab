def normalize_name(title):
    words = title.split()
    return "_".join(words) or "untitled"


def markdown_filename(title):
    return normalize_name(title) + ".md"
