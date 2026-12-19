from shop.format import format_yen
from shop.models import Item


def receipt_body(customer: str, items: list[Item], tax_rate_percent: int) -> str:
    """注文確認メールの本文。"""
    subtotal = sum(item.unit_price * item.quantity for item in items)
    total = round(subtotal * (1 + tax_rate_percent / 100))
    lines = [f"{customer} 様", "ご注文ありがとうございます。", ""]
    for item in items:
        lines.append(f"{item.name} x{item.quantity}")
    lines.append("")
    lines.append(f"合計: {format_yen(total)}")
    return "\n".join(lines)
