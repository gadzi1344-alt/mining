from html import escape


def fmt(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def name(u) -> str:
    return escape(u.first_name or "игрок")
