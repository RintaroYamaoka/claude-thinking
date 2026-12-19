from shop.models import Item


def cart_total(items: list[Item], tax_rate_percent: int) -> int:
    """カート画面に出す税込の合計(円)。"""
    total = 0
    for item in items:
        line = item.unit_price * item.quantity
        total += line + line * tax_rate_percent // 100
    return total
