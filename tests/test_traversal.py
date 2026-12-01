import json
from pathlib import Path
import subprocess
import sys
import unittest

from trackloom import ScheduleError, simulate


def line(trains):
    return {"blocks": [{"name": "a", "duration": 3}, {"name": "b", "duration": 5}],
            "trains": trains}


class TraversalTests(unittest.TestCase):
    def test_single_train_matches_hand_schedule(self):
        self.assertEqual(simulate(line([{"name": "one", "release": 2}])), [
            {"train": "one", "block": "a", "ready": 2, "enter": 2, "leave": 5, "wait": 0},
            {"train": "one", "block": "b", "ready": 5, "enter": 5, "leave": 10, "wait": 0},
        ])

    def test_waits_at_first_and_later_block(self):
        records = simulate(line([{"name": "one", "release": 0}, {"name": "two", "release": 1}]))
        second = [record for record in records if record["train"] == "two"]
        self.assertEqual([(r["ready"], r["enter"], r["leave"], r["wait"]) for r in second],
                         [(1, 3, 6, 2), (6, 8, 13, 2)])

    def test_equal_arrivals_use_names_not_input_order(self):
        trains = [{"name": "z", "release": 0}, {"name": "a", "release": 0}]
        first = simulate(line(trains))
        self.assertEqual(first, simulate(line(list(reversed(trains)))))
        self.assertEqual(first[0]["train"], "a")

    def test_intervals_do_not_overlap_and_trains_follow_route(self):
        manifest = line([{"name": str(i), "release": i % 4} for i in range(20)])
        records = simulate(manifest)
        for block in ("a", "b"):
            intervals = [r for r in records if r["block"] == block]
            for left, right in zip(intervals, intervals[1:]):
                self.assertLessEqual(left["leave"], right["enter"])
        for train in manifest["trains"]:
            visits = [r for r in records if r["train"] == train["name"]]
            self.assertEqual([r["block"] for r in visits], ["a", "b"])
            self.assertEqual(visits[1]["ready"], visits[0]["leave"])
            self.assertGreaterEqual(visits[0]["enter"], train["release"])

    def test_boundary_departure_allows_next_arrival(self):
        records = simulate(line([{"name": "one", "release": 0}, {"name": "two", "release": 3}]))
        self.assertEqual(next(r["wait"] for r in records if r["train"] == "two" and r["block"] == "a"), 0)
        self.assertEqual(simulate(line([])), [])

    def test_invalid_inputs_are_rejected(self):
        invalid = [None, {}, {"blocks": [], "trains": []},
                   line([{"name": "a", "release": True}]),
                   line([{"name": "a", "release": -1}]),
                   line([{"name": " a", "release": 0}]),
                   line([{"name": "a", "release": 0}] * 2),
                   line([{"name": str(i), "release": 0} for i in range(129)]),
                   {"blocks": [{"name": "a", "duration": 0}], "trains": []},
                   {"blocks": [{"name": "a", "duration": 1}] * 2, "trains": []}]
        for manifest in invalid:
            with self.subTest(manifest=manifest), self.assertRaises(ScheduleError):
                simulate(manifest)

    def test_cli_fixture_is_repeatable_json(self):
        fixture = Path(__file__).resolve().parents[1] / "examples" / "line.json"
        command = [sys.executable, "-m", "trackloom", str(fixture)]
        first = subprocess.run(command, text=True, capture_output=True, check=True)
        second = subprocess.run(command, text=True, capture_output=True, check=True)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(len(json.loads(first.stdout)), 9)


if __name__ == "__main__":
    unittest.main()
