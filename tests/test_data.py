import copy
import tomllib
import unittest

from bbkit import ROOT
from bbkit.data import DataError, check, load

with open(ROOT / "data" / "books.toml", "rb") as f:
    RAW = tomllib.load(f)


def broken(fn):
    d = copy.deepcopy(RAW)
    fn(d)
    return d


class DataTest(unittest.TestCase):
    def test_loads(self):
        d = load(ROOT / "data" / "books.toml")
        self.assertEqual(len(d["volumes"]), 5)
        self.assertEqual([w["id"] for w in d["works"]], ["maus", "persepolis", "black-hole", "anne-frank"])

    def test_volumes_share_work_rows(self):
        d = load(ROOT / "data" / "books.toml")
        m1, m2 = d["volumes"][0], d["volumes"][1]
        self.assertEqual(m1["bans"], m2["bans"])

    def test_volume_override(self):
        d = check(broken(lambda d: d["volume"][0].__setitem__("bans", [{"when": "2000", "where": "X"}])))
        self.assertEqual(d["volumes"][0]["bans"], [{"when": "2000", "where": "X"}])
        self.assertNotEqual(d["volumes"][1]["bans"], d["volumes"][0]["bans"])

    def test_unknown_work(self):
        with self.assertRaisesRegex(DataError, "volume 'maus-1': unknown work 'nope'"):
            check(broken(lambda d: d["volume"][0].__setitem__("work", "nope")))

    def test_missing_field(self):
        with self.assertRaisesRegex(DataError, "volume 'black-hole': missing field 'card_title'"):
            check(broken(lambda d: d["volume"][3].pop("card_title")))

    def test_ban_row_needs_where(self):
        with self.assertRaisesRegex(DataError, "work 'maus' ban row 2: missing field 'where'"):
            check(broken(lambda d: d["work"][0]["bans"][1].pop("where")))

    def test_duplicate_id(self):
        with self.assertRaisesRegex(DataError, "duplicate id"):
            check(broken(lambda d: d["volume"][1].__setitem__("id", "maus-1")))

    def test_duplicate_accession(self):
        with self.assertRaisesRegex(DataError, "duplicate accession number GN0198601"):
            check(broken(lambda d: d["volume"][1].__setitem__("year", "1986")))


if __name__ == "__main__":
    unittest.main()
