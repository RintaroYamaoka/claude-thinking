from shop.models import Item


def total_with_tax(items: list[Item], tax_rate_percent: int) -> int:
    """税込の合計(円)。税抜の小計に税率を掛け、1 円未満を切り捨てる。"""
    subtotal = sum(item.unit_price * item.quantity for item in items)
    return subtotal + subtotal * tax_rate_percent // 100
