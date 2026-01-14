def format_sum(amount: int) -> str:
    # 30000 -> 30.000
    return f"{amount:,}".replace(",", ".")
