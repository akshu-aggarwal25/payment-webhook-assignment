import unittest

from app.services.parser import parse_webhook_payload


class TestParser(unittest.TestCase):
    def test_razorpay(self) -> None:
        body = {
            "event": "payment.authorized",
            "payload": {"payment": {"entity": {"id": "pay_014"}}},
            "id": "evt_1",
        }
        eid, pid, etype, prov = parse_webhook_payload(body)
        self.assertEqual(eid, "evt_1")
        self.assertEqual(pid, "pay_014")
        self.assertEqual(etype, "payment_authorized")
        self.assertEqual(prov, "razorpay")

    def test_paypal(self) -> None:
        body = {
            "id": "WH-1",
            "event_type": "PAYMENT.CAPTURE.COMPLETED",
            "resource": {"id": "pay_x"},
        }
        eid, pid, etype, prov = parse_webhook_payload(body)
        self.assertEqual(eid, "WH-1")
        self.assertEqual(pid, "pay_x")
        self.assertEqual(etype, "payment_capture_completed")
        self.assertEqual(prov, "paypal")


if __name__ == "__main__":
    unittest.main()
