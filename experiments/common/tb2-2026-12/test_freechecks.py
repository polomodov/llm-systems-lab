"""Offline tests for freechecks.py: config shapes and result judging, no Harbor or Docker."""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import freechecks  # noqa: E402

PINS = {"codex": "0.167.0", "mini-swe-agent": "2.4.6", "pi": "0.73.1"}


def result(task="fix-git", reward=None, exception=None, version=None):
    return {"task_name": task, "verifier_result": {"rewards": {"reward": reward}} if reward is not None else None,
            "exception_info": {"exception_type": exception} if exception else None, "agent_info": {"version": version}}


class FreeChecksTest(unittest.TestCase):
    def test_configs_cover_every_check_without_a_paid_model_run(self):
        configs = freechecks.configs(Path("/unused"))
        self.assertEqual(set(configs), {"oracle", "nop", "install-codex", "install-mini-swe-agent", "install-pi"})
        self.assertEqual(len(configs["oracle"]["tasks"]), 5)
        for name, config in configs.items():
            self.assertEqual(config["retry"], {"max_retries": 0})
            if name.startswith("install-"):
                self.assertTrue(config["install_only"])
                self.assertEqual(config["agents"][0]["kwargs"]["version"], PINS[name.removeprefix("install-")])
            else:
                self.assertNotIn("model_name", config["agents"][0])

    def test_judge(self):
        self.assertEqual(freechecks.judge("oracle", [result(reward=1.0)], 1, PINS), [])
        self.assertTrue(freechecks.judge("oracle", [result(reward=0.0)], 1, PINS))
        self.assertEqual(freechecks.judge("nop", [result(reward=0.0)], 1, PINS), [])
        self.assertTrue(freechecks.judge("nop", [result(reward=1.0)], 1, PINS))
        self.assertTrue(freechecks.judge("nop", [result(reward=0.0)], 5, PINS))
        self.assertEqual(freechecks.judge("install-pi", [result(version="0.73.1")], 1, PINS), [])
        self.assertTrue(freechecks.judge("install-pi", [result(version="0.74.0")], 1, PINS))
        self.assertTrue(freechecks.judge("install-codex", [result(version="0.167.0", exception="AgentSetupTimeoutError")], 1, PINS))


if __name__ == "__main__":
    unittest.main()
