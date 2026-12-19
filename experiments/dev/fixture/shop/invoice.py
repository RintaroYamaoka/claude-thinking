from shop.models import Item


def invoice_total(items: list[Item], tax_rate_percent: int) -> int:
    """請求書に載せる税込の合計(円)。この金額が正。"""
    subtotal = sum(item.unit_price * item.quantity for item in items)
    return subtotal + subtotal * tax_rate_percent // 100
