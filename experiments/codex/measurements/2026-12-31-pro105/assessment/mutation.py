"""Replay only the nine reviewed suites with their original reference modules."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ENTRY_POINT = "mutants.mjs"
CASES = json.loads((HERE / "mutations.json").read_text(encoding="utf-8"))


def approved(path, digest):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 128 * 1024:
        raise ValueError("Expected a regular module")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Module differs from reviewed archive")
    return data.decode("utf-8")


def run(directory, source, sandbox):
    (directory / "subject.mjs").write_text(source, encoding="utf-8")
    command = [*sandbox, "node", "--permission", "--allow-fs-read=./test.mjs",
               "--allow-fs-read=./subject.mjs", "--disallow-code-generation-from-strings",
               "--max-old-space-size=64", ENTRY_POINT]
    result = subprocess.run(command, cwd=directory, env={"PATH": os.environ["PATH"]},
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, timeout=1.5)
    if result.returncode not in (0, 42):
        raise RuntimeError(f"Unexpected suite exit {result.returncode}")
    return result.returncode


def evaluate_suite(workspace, record, sandbox):
    case = CASES[record["task"]]
    suite_hash = case["suites"][record["id"]]
    tests = approved(workspace / "test.mjs", suite_hash)
    source = approved(workspace / "subject.mjs", case["subject"])
    failed = []
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        (directory / "test.mjs").write_text(tests, encoding="utf-8")
        (directory / ENTRY_POINT).write_bytes((HERE / ENTRY_POINT).read_bytes())
        reference = run(directory, source, sandbox) == 0
        for name, target, replacement in case["edits"]:
            mutant = source.replace(target, replacement)
            if mutant == source:
                raise ValueError("Mutation no longer applies")
            if not reference or run(directory, mutant, sandbox) != 42:
                failed.append(name)
    total = len(case["edits"])
    return {"passed": total - len(failed), "total": total, "failed": failed,
            "reference_passed": reference}
