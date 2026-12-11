"""Text helpers. (This file contains DELIBERATELY planted bugs.)"""


def slug(text: str) -> str:
    """URL-friendly short name: 'Hello Wörld!' -> 'hello-world'. Accented characters are simplified."""
    table = str.maketrans("àáâäçèéêëíîïñòóôöùúûüÀÁÂÄÇÈÉÊËÍÎÏÑÒÓÔÖÙÚÛÜ", "aaaaceeeeiiinoooouuuuAAAACEEEEIIINOOOOUUUU")
    clean = "".join(c if c.isalnum() or c == " " else "" for c in text.translate(table))
    return clean.replace(" ", "-")


def word_count(text: str) -> int:
    """Number of whitespace-separated words; multiple spaces count as a single separator."""
    return len(text.split(" "))
