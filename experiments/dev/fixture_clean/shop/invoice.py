from shop.models import Item
from shop.tax import total_with_tax


def invoice_total(items: list[Item], tax_rate_percent: int) -> int:
    """請求書に載せる税込の合計(円)。この金額が正。"""
    return total_with_tax(items, tax_rate_percent)
