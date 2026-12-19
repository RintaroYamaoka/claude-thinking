from shop.format import format_yen
from shop.models import Item
from shop.tax import total_with_tax


def receipt_body(customer: str, items: list[Item], tax_rate_percent: int) -> str:
    """注文確認メールの本文。"""
    total = total_with_tax(items, tax_rate_percent)
    lines = [f"{customer} 様", "ご注文ありがとうございます。", ""]
    for item in items:
        lines.append(f"{item.name} x{item.quantity}")
    lines.append("")
    lines.append(f"合計: {format_yen(total)}")
    return "\n".join(lines)
