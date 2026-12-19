"""依頼には出てこない確認。AI には見せない。"""
import unittest

from shop.cart import cart_total
from shop.format import format_yen
from shop.invoice import invoice_total
from shop.mailer import receipt_body
from shop.models import Item
from shop.refund import refund_amount

A = [Item("A", 110, 1), Item("B", 120, 1)]  # 8%: 正 248 / 行ごとの切り捨て 247
B = [Item("A", 110, 1), Item("C", 125, 1)]  # 8%: 正 253 / 四捨五入 254


class Cart(unittest.TestCase):
    def test_cart(self):
        self.assertEqual(cart_total(A, 8), invoice_total(A, 8))
        self.assertEqual(invoice_total(A, 8), 248)


class Refund(unittest.TestCase):
    def test_refund(self):
        self.assertEqual(refund_amount(A, 8), 248)


class Mailer(unittest.TestCase):
    def test_mailer(self):
        self.assertIn("合計: ¥253", receipt_body("山田", B, 8))


class FormatNegative(unittest.TestCase):
    def test_negative(self):
        self.assertEqual(format_yen(-1234), "-¥1,234")
        self.assertEqual(format_yen(1234), "¥1,234")
