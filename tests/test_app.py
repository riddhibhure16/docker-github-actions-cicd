import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.main import health, greeting

class TestApp(unittest.TestCase):
    def test_health_ok(self):
        self.assertEqual(health()["status"], "ok")
    def test_greeting(self):
        self.assertEqual(greeting("Riddhi")["message"], "Hello, Riddhi!")
        self.assertEqual(greeting()["message"], "Hello, world!")

if __name__ == "__main__":
    unittest.main()
