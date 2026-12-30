def clip_title(title, limit=24):
    if len(title) <= limit:
        return title
    return title[:limit - 1] + "…"
