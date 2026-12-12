"""Offline tests for the Terminal-Bench 2.0 batch tooling. Standard library only: no Harbor, Docker or network."""

import asyncio
import datetime as dt
import json
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import accounting  # noqa: E402
import launcher  # noqa: E402
import subset  # noqa: E402

CACHE = launcher.ROOT / ".cache" / "tb2-tests"
CACHE.mkdir(parents=True, exist_ok=True)
NOW = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)
MACHINES = [{"name": "ryzen", "slots": 4, "platform": "linux/amd64"}, {"name": "m5", "slots": 2, "platform": "linux/arm64", "emulate_amd64": True}]


def write_machines(directory: Path) -> Path:
    path = directory / "machines.json"
    path.write_text(json.dumps({"machines": MACHINES}))
    return path


class SubsetTest(unittest.TestCase):
    def test_committed_subset_matches_fresh_draw(self):
        fresh = subset.render(subset.draw(json.loads(subset.METADATA.read_text())))
        self.assertEqual(subset.OUT.read_text(), fresh)

    def test_allocation_is_proportional_and_sums(self):
        self.assertEqual(subset.allocate({"easy": 4, "medium": 55, "hard": 30}, 40), {"easy": 2, "medium": 25, "hard": 13})

    def test_w0_is_disjoint_from_study_and_short(self):
        drawn = json.loads(subset.OUT.read_text())
        meta = {t["name"]: t for t in json.loads(subset.METADATA.read_text())["tasks"]}
        self.assertEqual(len(drawn["subset"]["tasks"]), 40)
        self.assertEqual(len(drawn["w0"]["tasks"]), 5)
        self.assertFalse(set(drawn["subset"]["tasks"]) & set(drawn["w0"]["tasks"]))
        self.assertTrue(all(meta[t]["agent_timeout_sec"] <= 1800 for t in drawn["w0"]["tasks"]))

    def test_metadata_covers_the_registry_dataset(self):
        meta = json.loads(subset.METADATA.read_text())
        self.assertEqual(len(meta["tasks"]), 89)
        self.assertEqual(Counter(t["difficulty"] for t in meta["tasks"]), Counter(easy=4, medium=55, hard=30))


class PlanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(dir=CACHE))
        self.machines = write_machines(self.tmp)

    def test_counts_match_the_budget_table(self):
        expected = {"W0": 30, "W1": 120, "W2": 480, "W3": 600}
        for tranche, count in expected.items():
            trials = launcher.plan(tranche, self.machines)["trials"]
            self.assertEqual(len(trials), count, tranche)
            self.assertEqual(len({t["id"] for t in trials}), count)

    def test_w2_continues_the_w1_repeat_numbering(self):
        w1 = {t["repeat"] for t in launcher.plan("W1", self.machines)["trials"]}
        w2 = {t["repeat"] for t in launcher.plan("W2", self.machines)["trials"]}
        self.assertEqual(w1, {1})
        self.assertEqual(w2, {2, 3, 4, 5})

    def test_order_interleaves_arms(self):
        trials = launcher.plan("W1", self.machines)["trials"]
        first = Counter(t["harness"] for t in trials[:30])
        self.assertEqual(set(first.values()), {10})

    def test_every_task_stays_on_one_machine(self):
        trials = launcher.plan("W2", self.machines)["trials"]
        by_task = {}
        for t in trials:
            by_task.setdefault(t["task"], set()).add(t["machine"])
        self.assertTrue(all(len(m) == 1 for m in by_task.values()))
        self.assertEqual({m for ms in by_task.values() for m in ms}, {"ryzen", "m5"})

    def test_arm_machine_without_emulation_gets_no_amd64_task(self):
        meta = {"a": {"agent_timeout_sec": 900, "image_platforms": ["linux/amd64"]}}
        trial = launcher.Trial("x", "W1", "pi", "sol", "a", 1)
        with self.assertRaises(SystemExit):
            launcher.assign_machines([trial], [{"name": "m5", "slots": 2, "platform": "linux/arm64"}], meta)

    def test_file_options_take_names_not_paths(self):
        self.assertEqual(launcher.pick(launcher.HERE, "../../tb2-2026-12/tranches.json"), launcher.TRANCHES)
        with self.assertRaises(SystemExit):
            launcher.pick(launcher.HERE, "/etc/passwd")

    def test_repeats_are_bounded(self):
        tranches = launcher.load(launcher.TRANCHES)
        tranches["tranches"]["W1"]["repeats"] = 10**9
        with self.assertRaises(SystemExit):
            launcher.expand("W1", tranches, launcher.load(launcher.SUBSET))

    def test_plan_hash_changes_with_machines(self):
        a = launcher.plan("W1", self.machines)["plan_sha256"]
        b = launcher.plan("W1", None)["plan_sha256"]
        self.assertNotEqual(a, b)

    def test_job_config_pins_version_commit_and_no_retry(self):
        current = launcher.plan("W1", self.machines)
        trial = launcher.Trial(**current["trials"][0])
        config = launcher.job_config(trial, launcher.load(launcher.TRANCHES), launcher.task_meta(), current["dataset"], self.tmp)
        self.assertEqual(config["retry"], {"max_retries": 0})
        self.assertEqual(config["n_concurrent_trials"], 1)
        self.assertEqual(config["tasks"][0]["git_commit_id"], current["dataset"]["git_commit_id"])
        self.assertEqual(config["agents"][0]["kwargs"]["version"], current["harness_versions"][trial.harness])
        self.assertEqual(config["agents"][0]["model_name"], "openai/gpt-6.1-sol")


class AuthorizationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(dir=CACHE))
        self.current = launcher.plan("W1", write_machines(self.tmp))
        self.auth = {
            "tranche": "W1", "plan_sha256": self.current["plan_sha256"], "approved_by": "Alex",
            "approval_reference": "thread message", "openai_project_id": "proj_test", "api_key_id": "key_test",
            "cap_usd": 200, "expires_at": "2026-12-14T00:00:00+00:00",
        }

    def check(self, **change):
        path = self.tmp / "auth.json"
        path.write_text(json.dumps({**self.auth, **change}))
        return launcher.check_authorization(path, self.current, NOW)

    def test_valid_authorization_passes(self):
        self.assertEqual(self.check()["tranche"], "W1")

    def test_refusals(self):
        for change in ({"plan_sha256": "0" * 64}, {"cap_usd": 500}, {"expires_at": "2026-11-30T00:00:00+00:00"}, {"openai_project_id": "default"}, {"api_key_id": ""}, {"approved_by": ""}):
            with self.subTest(change=change), self.assertRaises(SystemExit):
                self.check(**change)

    def test_unchosen_model_blocks_authorization(self):
        tranches = json.loads(launcher.TRANCHES.read_text())
        tranches["models"]["cheap"]["id"] = tranches["models"]["cheap"]["harbor_model"] = None
        unchosen = self.tmp / "tranches.json"
        unchosen.write_text(json.dumps(tranches))
        original, launcher.TRANCHES = launcher.TRANCHES, unchosen
        try:
            current = launcher.plan("W0", None)
        finally:
            launcher.TRANCHES = original
        path = self.tmp / "w0.json"
        path.write_text(json.dumps({**self.auth, "tranche": "W0", "plan_sha256": current["plan_sha256"], "cap_usd": 30}))
        with self.assertRaisesRegex(SystemExit, "model not chosen"):
            launcher.check_authorization(path, current, NOW)


def fake_runner(outcomes):
    """Write a Harbor-shaped result.json per trial; outcomes maps a call index to (exception, cost)."""
    calls = []

    async def run(trial, config, trial_dir, harbor):
        index = len(calls)
        calls.append(trial.id)
        exception, cost = outcomes(index)
        result_dir = Path(config["jobs_dir"]) / trial.id / "t1"
        result_dir.mkdir(parents=True, exist_ok=True)
        result = {
            "agent_info": {"version": "x"},
            "agent_result": {"cost_usd": cost, "n_input_tokens": 1000, "n_cache_tokens": 500, "n_output_tokens": 100},
            "verifier_result": None if exception else {"rewards": {"reward": 1.0 if index % 2 == 0 else 0.0}},
            "exception_info": {"exception_type": exception} if exception else None,
        }
        (result_dir / "result.json").write_text(json.dumps(result))
        await asyncio.sleep(0)
        return 0

    return run, calls


class ExecuteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(dir=CACHE))
        self.current = launcher.plan("W1", write_machines(self.tmp))

    def run_machine(self, runner, cap=None, machine="m5"):
        current = json.loads(json.dumps(self.current))
        if cap is not None:
            current["machine_cap_usd"][machine] = cap
        return asyncio.run(launcher.execute(current, machine, self.tmp / "out", 2, runner=runner))

    def test_runs_queue_and_resumes_without_rerunning(self):
        runner, calls = fake_runner(lambda i: (None, 0.5))
        summary = self.run_machine(runner)
        mine = [t for t in self.current["trials"] if t["machine"] == "m5"]
        self.assertEqual(summary["reason"], "queue empty")
        self.assertEqual(len(calls), len(mine))
        again, calls2 = fake_runner(lambda i: (None, 0.5))
        self.run_machine(again)
        self.assertEqual(calls2, [])

    def test_cap_stops_admission_with_reserve(self):
        runner, calls = fake_runner(lambda i: (None, 1.0))
        summary = self.run_machine(runner, cap=10)
        self.assertEqual(summary["reason"], "spend cap would be exceeded")
        self.assertLessEqual(summary["spent_usd"], 10)
        self.assertGreater(len(calls), 0)

    def test_unknown_cost_keeps_reserve(self):
        runner, calls = fake_runner(lambda i: (None, None))
        summary = self.run_machine(runner, cap=12)
        self.assertEqual(len(calls), 3)  # reserve 4 per Sol trial
        self.assertEqual(summary["spent_usd"], 12)

    def test_infrastructure_streak_stops(self):
        runner, calls = fake_runner(lambda i: ("RuntimeError", None))
        summary = self.run_machine(runner)
        self.assertIn("infrastructure errors", summary["reason"])
        self.assertLess(len(calls), 6)

    def test_timeouts_do_not_count_as_infrastructure(self):
        runner, calls = fake_runner(lambda i: ("AgentTimeoutError", 0.2))
        summary = self.run_machine(runner)
        self.assertEqual(summary["reason"], "queue empty")

    def test_stop_file(self):
        (self.tmp / "out").mkdir()
        (self.tmp / "out" / "STOP").write_text("")
        runner, calls = fake_runner(lambda i: (None, 0.1))
        summary = self.run_machine(runner)
        self.assertEqual((summary["reason"], calls), ("STOP file", []))


class AccountingTest(unittest.TestCase):
    def events(self):
        return [
            {"trial": "a", "harness": "pi", "model": "sol", "status": "finished", "reward": 1.0, "cost_usd": 1.0, "n_input_tokens": 10},
            {"trial": "b", "harness": "pi", "model": "sol", "status": "error", "exception": "AgentTimeoutError", "reward": None, "cost_usd": 2.0},
            {"trial": "c", "harness": "codex", "model": "sol", "status": "error", "exception": "RuntimeError", "cost_usd": None},
        ]

    def costs(self, value, project="proj_w1"):
        return {"object": "page", "has_more": False, "data": [{"object": "bucket", "results": [{"object": "organization.costs.result", "amount": {"value": value, "currency": "usd"}, "project_id": project}]}]}

    def test_summary_by_arm(self):
        result = accounting.summarize(self.events())
        self.assertEqual(result["arms"]["pi/sol"]["passed"], 1)
        self.assertEqual(result["arms"]["pi/sol"]["timeouts"], 1)
        self.assertEqual(result["arms"]["codex/sol"]["infra_errors"], 1)
        self.assertEqual(result["total"]["unknown_cost"], 1)

    def test_reconciled_when_complete_and_close(self):
        events = self.events()[:2]
        self.assertEqual(accounting.reconcile(events, 2, self.costs(3.1), "proj_w1")["status"], "reconciled")

    def test_open_when_bill_differs_missing_or_incomplete(self):
        events = self.events()[:2]
        self.assertEqual(accounting.reconcile(events, 2, self.costs(5.0), "proj_w1")["status"], "open")
        self.assertEqual(accounting.reconcile(events, 2, self.costs(3.0, "proj_other"), "proj_w1")["status"], "open")
        self.assertEqual(accounting.reconcile(events, 3, self.costs(3.0), "proj_w1")["status"], "open")

    def test_latest_event_per_trial_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text("\n".join(json.dumps({"event": "finished", "trial": "a", "harness": "pi", "model": "sol", "status": s}) for s in ("error", "finished")))
            [event] = accounting.finished_events([path])
            self.assertEqual(event["status"], "finished")


if __name__ == "__main__":
    unittest.main()
