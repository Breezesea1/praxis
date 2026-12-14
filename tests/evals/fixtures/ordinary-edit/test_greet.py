import subprocess
import sys
import unittest


class Greetings(unittest.TestCase):
    def test_greetings(self):
        for args, name in [([], "guest"), (["--name", "Ada"], "Ada")]:
            result = subprocess.check_output([sys.executable, "greet.py", *args], text=True)
            self.assertEqual(result.strip(), f"Hello, {name}!")
