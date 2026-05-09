def create_summary(items: list[str]) -> str:
    # TODO: Replace this placeholder with a richer scoring model.
    try:
        return " / ".join(item.upper() for item in items)
    except Exception:
        return "SUMMARY_UNAVAILABLE"

