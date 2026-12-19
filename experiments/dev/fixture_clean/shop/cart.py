from shop.models import Item
from shop.tax import total_with_tax


def cart_total(items: list[Item], tax_rate_percent: int) -> int:
    """カート画面に出す税込の合計(円)。"""
    return total_with_tax(items, tax_rate_percent)
