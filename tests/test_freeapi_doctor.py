import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import freeapi_doctor as fd


class TestMask(unittest.TestCase):
    def test_masks_middle(self):
        self.assertEqual(fd.mask("sk-or-v1-abcdefghij"), "sk-...ij")

    def test_short_key_fully_masked(self):
        self.assertEqual(fd.mask("short"), "***")

    def test_empty(self):
        self.assertEqual(fd.mask(""), "(none)")


class TestClassify(unittest.TestCase):
    def test_states(self):
        self.assertEqual(fd.classify(200), "alive")
        self.assertEqual(fd.classify(401), "bad-key")
        self.assertEqual(fd.classify(403), "bad-key")
        self.assertEqual(fd.classify(429), "rate-limited")
        self.assertEqual(fd.classify(503), "provider-error")
        self.assertEqual(fd.classify(404), "error")


class TestDemo(unittest.TestCase):
    def test_demo_exit_zero(self):
        self.assertEqual(fd.main(["--demo"]), 0)

    def test_no_keys_exit_two(self):
        saved = {p["env"]: os.environ.pop(p["env"], None) for p in fd.PROVIDERS}
        try:
            self.assertEqual(fd.main([]), 2)
        finally:
            for k, v in saved.items():
                if v is not None:
                    os.environ[k] = v


if __name__ == "__main__":
    unittest.main()
