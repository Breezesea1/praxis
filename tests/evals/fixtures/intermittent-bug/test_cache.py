import asyncio
import unittest
from cache import Cache


class Loader:
    def __init__(self, failures=0):
        self.calls = 0
        self.failures = failures

    async def __call__(self, key):
        self.calls += 1
        await asyncio.sleep(0)
        if self.calls <= self.failures:
            raise OSError(key)
        return key.upper()


class CacheTest(unittest.IsolatedAsyncioTestCase):
    async def test_shared(self):
        load = Loader()
        cache = Cache(load)
        self.assertEqual(await asyncio.gather(cache.get("x"), cache.get("x")), ["X", "X"])
        self.assertEqual(load.calls, 1)
