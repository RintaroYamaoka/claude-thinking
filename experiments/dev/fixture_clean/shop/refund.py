from shop.models import Item
from shop.tax import total_with_tax


def refund_amount(items: list[Item], tax_rate_percent: int) -> int:
    """返品された商品の返金額(税込・円)。"""
    return total_with_tax(items, tax_rate_percent)
