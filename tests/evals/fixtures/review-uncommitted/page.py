def page(items, index):
    """Return None for an index outside the collection."""
    if index < 0 or index >= len(items):
        return None
    return items[index]
