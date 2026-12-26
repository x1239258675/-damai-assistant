"""Offline mock only. No network, device, accessibility or real orders."""
import unittest

class Simulator:
    def __init__(self):
        self.state = "idle"
        self.retries = 0
        self.pending = False
        self.paused = False
        self.actions = []
        self.log = []

    def page(self, kind, text=""):
        self.log.append((kind, text))
        if self.paused:
            return
        if kind in ("captcha", "payment", "unknown"):
            self.pending = False
            self.paused = True
            self.state = kind
        elif kind == "queue":
            self.pending = False
            self.retries = 0
            self.state = "queue"
        elif kind == "busy":
            self.state = "busy"
            if not self.pending:
                if self.retries >= 3:
                    self.paused = True
                    self.state = "retry_limit"
                else:
                    self.pending = True
        else:
            self.pending = False
            self.state = kind

    def tick(self, current):
        if not self.pending or self.paused:
            return
        # Re-read the mock page before any simulated retry.
        if current != "busy":
            self.page(current)
            return
        self.pending = False
        self.retries += 1
        self.actions.append(("mock_retry", self.retries))
        self.log.append(("retry", self.retries))

    def order(self, expected, actual):
        if self.paused or self.state == "queue":
            return False
        if expected != actual:
            self.log.append(("order_mismatch", "no action"))
            return False
        self.actions.append(("mock_submit", actual))
        self.paused = True
        self.state = "mock_submitted"
        return True

class FlowTests(unittest.TestCase):
    def test_01_session(self):
        s = Simulator(); s.page("session")
        self.assertEqual(s.state, "session")
    def test_02_ticket(self):
        s = Simulator(); s.page("ticket")
        self.assertEqual(s.state, "ticket")
    def test_03_loading(self):
        s = Simulator(); s.page("loading"); s.tick("loading")
        self.assertEqual(s.actions, [])
    def test_04_busy(self):
        s = Simulator(); s.page("busy", "人数过多")
        self.assertTrue(s.pending)
    def test_05_limit(self):
        s = Simulator()
        for _ in range(4):
            s.page("busy"); s.tick("busy")
        self.assertEqual(len(s.actions), 3)
        self.assertTrue(s.paused)
    def test_06_captcha(self):
        s = Simulator(); s.page("busy"); s.tick("captcha")
        self.assertTrue(s.paused); self.assertEqual(s.actions, [])
    def test_07_queue(self):
        s = Simulator(); s.page("busy"); s.tick("queue"); s.tick("busy")
        self.assertEqual(s.state, "queue"); self.assertEqual(s.actions, [])
    def test_08_disappeared(self):
        s = Simulator(); s.page("busy"); s.tick("loading")
        self.assertFalse(s.pending); self.assertEqual(s.actions, [])
    def test_09_unknown(self):
        s = Simulator(); s.page("unknown")
        self.assertTrue(s.paused); self.assertEqual(s.actions, [])
    def test_10_mismatch(self):
        s = Simulator(); s.page("order")
        self.assertFalse(s.order(("Sat", "VIP", 2), ("Sat", "regular", 2)))
        self.assertEqual(s.actions, [])
    def test_11_match(self):
        s = Simulator(); s.page("order")
        self.assertTrue(s.order(("Sat", "VIP", 2), ("Sat", "VIP", 2)))
        self.assertEqual(s.actions[0][0], "mock_submit")
    def test_12_payment(self):
        s = Simulator(); s.page("payment")
        self.assertTrue(s.paused); self.assertEqual(s.actions, [])
    def test_13_fast_events(self):
        s = Simulator()
        for _ in range(100):
            s.page("busy")
        self.assertTrue(s.pending); s.tick("busy")
        self.assertEqual(len(s.actions), 1)
    def test_14_long_sequence(self):
        s = Simulator()
        for _ in range(10000):
            s.page("loading")
        self.assertFalse(s.pending); self.assertEqual(s.actions, [])

if __name__ == "__main__":
    unittest.main(verbosity=2)
