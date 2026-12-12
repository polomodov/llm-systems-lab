"""Offline tests for records.py: fake launcher ledgers and Harbor trial directories, no Harbor or Docker."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import records  # noqa: E402

PLAN = "a" * 64
AUTH = {"tranche": "W1", "plan_sha256": PLAN, "openai_project_id": "proj_test", "api_key_id": "key_test", "approved_by": "Alex", "approval_reference": "thread message", "cap_usd": 216}
RECONCILED = {"status": "reconciled", "reasons": [], "billed_usd": 3.0}


def trial_result(exception=None, reward=1.0, usage=True):
    return {
        "task_name": "fix-git", "trial_name": "fix-git__abc", "trial_uri": "file:///x", "task_checksum": "c" * 64,
        "agent_info": {"name": "codex", "version": "0.167.0"},
        "agent_result": {"n_input_tokens": 1000, "n_cache_tokens": 400, "n_output_tokens": 50, "cost_usd": 0.42, "model_usage": {"gpt-6.1-sol": {}} if usage else None},
        "verifier_result": {"rewards": {"reward": reward}} if reward is not None else None,
        "exception_info": {"exception_type": exception} if exception else None,
        "started_at": "2026-12-16T10:00:00.000000+00:00", "finished_at": "2026-12-16T10:05:30.500000+00:00",
        "verifier": {"finished_at": "2026-12-16T10:05:30.000000+00:00"},
    }


class Fixture:
    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(dir=records.ROOT / ".cache"))
        self.out_root, self.runs = self.tmp / "out", self.tmp / "runs"
        self.out = self.out_root / "W1" / "ryzen"
        self.out.mkdir(parents=True)
        self.runs.mkdir()
        self.events = [{"event": "start", "at": "2026-12-16T09:59:00+00:00", "plan_sha256": PLAN, "git_commit": "b" * 40, "git_dirty": False, "inputs_sha256": records.input_hashes()}]

    def add(self, task, result, trajectory=None, config=None):
        trial = f"W1-codex-sol-{task}-r1"
        if result is not None:
            directory = self.out / "jobs" / trial / f"{task}__abc"
            directory.mkdir(parents=True)
            (directory / "result.json").write_text(json.dumps(result))
            if trajectory is not None:
                (directory / "agent").mkdir()
                (directory / "agent" / "trajectory.json").write_text(json.dumps(trajectory))
        meta = {t["name"]: t for t in records.load(records.METADATA)["tasks"]}
        trial_obj = records.Trial(trial, "W1", "codex", "sol", task, 1, "ryzen")
        config = config or records.job_config(trial_obj, records.load(records.TRANCHES), meta, records.load(records.METADATA)["dataset"], self.out / "jobs")
        (self.out / "trials" / trial).mkdir(parents=True)
        (self.out / "trials" / trial / "config.json").write_text(json.dumps(config))
        self.events.append({"event": "admitted", "at": "2026-12-16T09:59:30+00:00", "trial": trial})
        self.events.append({"event": "finished", "at": "2026-12-16T10:06:00+00:00", "trial": trial, "id": trial, "tranche": "W1", "harness": "codex", "model": "sol", "task": task, "repeat": 1, "machine": "ryzen", "harbor_exit": 0})

    def convert(self, **kwargs):
        (self.out / "ledger.jsonl").write_text("".join(json.dumps(e) + "\n" for e in self.events))
        return records.convert("W1", "ryzen", AUTH, RECONCILED, out_root=self.out_root, runs=self.runs, **kwargs)

    def record(self, task):
        (path,) = self.runs.glob(f"*-{task}-r1/run.json")
        return json.loads(path.read_text())

    def close(self):
        shutil.rmtree(self.tmp)


def node_errors(record: dict) -> list[str]:
    script = "import('./scripts/lib/records.mjs').then(m=>{let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(m.validateRun(JSON.parse(s)))))})"
    done = subprocess.run(["node", "-e", script], cwd=records.ROOT, input=json.dumps(record), capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


class ConvertTest(unittest.TestCase):
    def setUp(self):
        self.f = Fixture()

    def tearDown(self):
        self.f.close()

    def test_pass_record_is_schema_valid_and_complete(self):
        self.f.add("fix-git", trial_result(), {"steps": [{"source": "user"}, {"source": "agent"}, {"source": "agent"}]})
        self.assertEqual(self.f.convert()["written"], 1)
        record = self.f.record("fix-git")
        self.assertEqual(record["run_id"], "2026-12-16-tb2-w1-codex-sol-fix-git-r1")
        self.assertEqual((record["status"], record["verdict"]["result"], record["task"]), ("completed", "pass", "tb2-fix-git"))
        self.assertEqual((record["loop"]["turns"], record["loop"]["wall_clock_s"], record["model"]["observed_id"]), (2, 330.5, "gpt-6.1-sol"))
        self.assertEqual(record["provenance"]["git_commit"], "b" * 40)
        self.assertTrue((self.f.runs / record["run_id"] / "trace" / "pointer.json").is_file())
        if shutil.which("node"):
            self.assertEqual(node_errors(record), [])

    def test_agent_timeout_with_reward_counts_and_infra_error_aborts(self):
        self.f.add("fix-git", trial_result("AgentTimeoutError", 0.0))
        self.f.add("tune-mjcf", trial_result("ApiRateLimitError", None, usage=False))
        counts = self.f.convert()
        self.assertEqual((counts["completed"], counts["aborted"]), (1, 1))
        timeout, infra = self.f.record("fix-git"), self.f.record("tune-mjcf")
        self.assertEqual((timeout["verdict"]["result"], timeout["execution"]["timed_out"]), ("fail", True))
        self.assertEqual((infra["status"], infra["loop"]["stop_reason"]), ("aborted", "ApiRateLimitError"))
        self.assertIn("loop.turns", timeout["metrics_unavailable"])
        if shutil.which("node"):
            self.assertEqual(node_errors(timeout), [])
            self.assertEqual(node_errors(infra), [])

    def test_trial_without_harbor_result_becomes_an_aborted_record(self):
        self.f.add("fix-git", None)
        self.f.events[-1].update({"status": "no_result", "exception": "NoResult"})
        self.assertEqual(self.f.convert()["aborted"], 1)
        record = self.f.record("fix-git")
        self.assertEqual((record["status"], record["evaluation"]["evidence_path"], record["harness"]["version"]), ("aborted", "evaluation/ledger-event.json", "0.167.0"))
        self.assertEqual(record["loop"]["wall_clock_s"], 390.0)
        if shutil.which("node"):
            self.assertEqual(node_errors(record), [])

    def test_changed_inputs_or_job_config_stop_conversion(self):
        self.f.add("fix-git", trial_result(), config={"job_name": "something else"})
        with self.assertRaisesRegex(SystemExit, "job config"):
            self.f.convert()
        self.f.events[0]["inputs_sha256"] = {"tranches": "0" * 64}
        with self.assertRaisesRegex(SystemExit, "changed since execution"):
            self.f.convert()
        self.f.events[0]["inputs_sha256"] = records.input_hashes()
        (self.f.out / "ledger.jsonl").write_text("".join(json.dumps(e) + "\n" for e in self.f.events))
        with self.assertRaisesRegex(SystemExit, "different plan"):
            records.convert("W1", "ryzen", AUTH, RECONCILED, out_root=self.f.out_root, runs=self.f.runs, current_plan_sha256="e" * 64)

    def test_verifier_timeout_reward_is_not_valid(self):
        self.f.add("fix-git", trial_result("VerifierTimeoutError", 1.0))
        self.f.convert()
        self.assertEqual(self.f.record("fix-git")["verdict"]["result"], "aborted")

    def test_rerun_is_idempotent_and_never_overwrites(self):
        self.f.add("fix-git", trial_result())
        self.f.convert()
        self.assertEqual(self.f.convert()["unchanged"], 1)
        (path,) = self.f.runs.glob("*/evaluation/result.json")
        path.write_text("{}")
        with self.assertRaises(SystemExit):
            self.f.convert()

    def test_refuses_unreconciled_w0_foreign_plan_and_keys(self):
        self.f.add("fix-git", trial_result())
        with self.assertRaises(SystemExit):
            records.convert("W0", "ryzen", AUTH | {"tranche": "W0"}, RECONCILED, out_root=self.f.out_root, runs=self.f.runs)
        with self.assertRaises(SystemExit):
            records.convert("W1", "ryzen", AUTH, {"status": "open", "reasons": ["billing lag"]}, out_root=self.f.out_root, runs=self.f.runs)
        with self.assertRaises(SystemExit):
            records.convert("W1", "ryzen", AUTH | {"plan_sha256": "d" * 64}, RECONCILED, out_root=self.f.out_root, runs=self.f.runs)
        leaked = trial_result()
        leaked["agent_result"]["metadata"] = "sk-" + "x" * 30
        self.f.add("tune-mjcf", leaked)
        with self.assertRaises(SystemExit):
            self.f.convert()

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_record_passes_lab_check_in_place_and_catalog_rejects_other_agents(self):
        result = trial_result()
        result["started_at"] = "2000-01-01T00:00:00+00:00"
        self.f.add("install-windows-3.11", result)
        (self.f.out / "ledger.jsonl").write_text("".join(json.dumps(e) + "\n" for e in self.f.events))
        target = records.RUNS / "2000-01-01-tb2-w1-codex-sol-install-windows-3-11-r1"
        self.assertFalse(target.exists())
        try:
            records.convert("W1", "ryzen", AUTH, RECONCILED, out_root=self.f.out_root)
            script = ("Promise.all([import('./scripts/lib/records.mjs'), import('./scripts/lib/integrity.mjs')]).then(([r, i]) => {"
                      "const rec = JSON.parse(require('fs').readFileSync(process.argv[1] + '/run.json', 'utf8'));"
                      "i.verifyRunIntegrity('.', rec);"
                      "const bad = {...rec, agent: 'repo-janitor'};"
                      "console.log(JSON.stringify([r.validateRun(rec, {root: '.', folderName: rec.run_id}), r.validateRun(bad, {root: '.', folderName: rec.run_id})]))})")
            done = subprocess.run(["node", "-e", script, str(target)], cwd=records.ROOT, capture_output=True, text=True, check=True)
            good, bad = json.loads(done.stdout)
            self.assertEqual(good, [])
            self.assertTrue(any("registered agent" in e for e in bad))
        finally:
            shutil.rmtree(target, ignore_errors=True)

    def test_catalog_agrees_with_records_mjs_and_snapshot(self):
        self.assertEqual(records.CATALOG["agent_id"], "tb2-terminal-agent")
        names = {t["name"] for t in records.load(records.METADATA)["tasks"]}
        slugs = {records.slug(n) for n in names}
        self.assertEqual(len(slugs), len(names))
        self.assertTrue(all(records.SAFE_ID.match(n) for n in slugs))


if __name__ == "__main__":
    unittest.main()
