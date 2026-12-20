"""Fails when a private value of a local edition config shows up in a file git tracks."""
import subprocess
import tomllib
import unittest

from bbkit import ROOT

LOCAL = sorted((ROOT / "configs").glob("*.local.toml"))


@unittest.skipUnless(LOCAL, "no configs/*.local.toml")
class PrivacyTest(unittest.TestCase):
    def test_private_values_untracked(self):
        secrets = set()
        for path in LOCAL:
            with open(path, "rb") as f:
                c = tomllib.load(f)
            for key in ("library_name", "date_stamp"):
                if c.get(key):
                    secrets.add(c[key])
            if c.get("library_name"):
                secrets.add(c["library_name"].split()[0])  # the first name alone, e.g. in a comment
        tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
        leaks = []
        for name in filter(None, tracked.decode().split("\0")):
            path = ROOT / name
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            leaks += [f"{name}: {s}" for s in secrets if s.lower() in text]
        self.assertEqual(leaks, [], "private values in tracked files")


if __name__ == "__main__":
    unittest.main()
