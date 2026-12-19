from shop.models import Item


def refund_amount(items: list[Item], tax_rate_percent: int) -> int:
    """返品された商品の返金額(税込・円)。"""
    amount = 0
    for item in items:
        line = item.unit_price * item.quantity
        amount += line + line * tax_rate_percent // 100
    return amount
