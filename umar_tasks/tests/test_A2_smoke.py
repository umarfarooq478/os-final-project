import unittest


class SmokeTest(unittest.TestCase):
    def test_package_imports(self):
        import a20
        self.assertTrue(a20.__doc__)


if __name__ == "__main__":
    unittest.main()
