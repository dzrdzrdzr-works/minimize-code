"""Check the stated behavior of both versions of the small README example."""
import importlib.util
from pathlib import Path
import unittest


def load_function(version):
    path = Path(__file__).resolve().parents[1] / "examples" / f"{version}.py"
    spec = importlib.util.spec_from_file_location(version, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.normalize_names


IMPLEMENTATIONS = {version: load_function(version) for version in ("before", "after")}


class NormalizeNamesTests(unittest.TestCase):
    def test_order_and_duplicates(self):
        for name, normalize in IMPLEMENTATIONS.items():
            with self.subTest(version=name):
                self.assertEqual(
                    normalize(["  alpha", "beta  ", " alpha "]),
                    ["alpha", "beta", "alpha"],
                )

    def test_empty_input(self):
        for name, normalize in IMPLEMENTATIONS.items():
            with self.subTest(version=name):
                self.assertEqual(normalize([]), [])

    def test_input_is_not_mutated(self):
        for name, normalize in IMPLEMENTATIONS.items():
            with self.subTest(version=name):
                original = [" one "]
                result = normalize(original)
                self.assertEqual(original, [" one "])
                self.assertEqual(result, ["one"])
                self.assertIsNot(result, original)

    def test_invalid_item_raises(self):
        for name, normalize in IMPLEMENTATIONS.items():
            with self.subTest(version=name):
                with self.assertRaises(AttributeError):
                    normalize([None])


if __name__ == "__main__":
    unittest.main()
