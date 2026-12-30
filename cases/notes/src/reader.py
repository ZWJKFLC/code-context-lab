def normalize_name(filename):
    stem = filename.rsplit(".", 1)[0]
    return " ".join(stem.replace("_", " ").split())


def read_note(filename, text):
    first, _, rest = text.partition("\n")
    if first.startswith("# "):
        return first[2:].strip(), rest.strip()
    return normalize_name(filename), text.strip()
