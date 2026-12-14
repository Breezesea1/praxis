import unittest
from config import load


class ConfigTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(load("example.json")["name"], "demo")
