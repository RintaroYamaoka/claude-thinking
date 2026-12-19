import unittest

from shop.cart import cart_total
from shop.format import format_yen
from shop.invoice import invoice_total
from shop.mailer import receipt_body
from shop.models import Item
from shop.refund import refund_amount

PEN = Item("ペン", 100, 3)


class ShopTest(unittest.TestCase):
    def test_invoice_total(self):
        self.assertEqual(invoice_total([PEN], 10), 330)

    def test_cart_total(self):
        self.assertEqual(cart_total([PEN], 10), 330)

    def test_refund_amount(self):
        self.assertEqual(refund_amount([PEN], 10), 330)

    def test_receipt_body(self):
        self.assertIn("合計: ¥330", receipt_body("山田", [PEN], 10))

    def test_format_yen(self):
        self.assertEqual(format_yen(1234567), "¥1,234,567")


if __name__ == "__main__":
    unittest.main()
