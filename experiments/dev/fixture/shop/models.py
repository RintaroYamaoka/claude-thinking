from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    name: str
    unit_price: int  # 税抜の単価(円)
    quantity: int
