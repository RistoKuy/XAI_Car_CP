#!/usr/bin/env python3
# Orkestrator utama dan helper laporan untuk seluruh suite OtoValue.
import contextlib
import io
import json
import os
import platform
import subprocess
import sys
import tempfile
import traceback
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

TESTING_DIR = Path(__file__).resolve().parent
REPORT_DIR = Path(os.getenv("TEST_REPORT_DIR", TESTING_DIR / "reports"))
REPORT_ENV_KEYS = (
    "E2E_BASE_URL", "E2E_DEV_BASE_URL", "INTEGRATION_USER_URL",
    "INTEGRATION_DEV_URL", "DEVELOPER_PORT", "TEST_REPORT_DIR",
)
SUITES = [
    ("0", "Report Helper Validation", None),
    ("1", "Data Validation", TESTING_DIR / "1_data_validation.py"),
    ("2", "Unit Testing", TESTING_DIR / "2_unit_testing.py"),
    ("3", "Integration Testing", TESTING_DIR / "3_integration_testing.py"),
    ("4", "Functional Testing", TESTING_DIR / "4_functional_testing.py"),
    ("5", "Model and XAI Validation", TESTING_DIR / "5_model_xai_validation.py"),
]


def report_path(suite_id: str) -> Path:
    return REPORT_DIR / f"suite-{suite_id}.json"


def run_suite(suite_id: str, title: str, checks: list[tuple[str, Callable[[], None]]]) -> dict:
    started = datetime.now(UTC)
    suite_start = perf_counter()
    results = []

    print(f"--- {title} ---")
    for name, check in checks:
        check_start = perf_counter()
        stdout, stderr = io.StringIO(), io.StringIO()
        error = None
        error_traceback = None
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                check()
                status = "PASS"
            except Exception as exc:
                status = "FAIL"
                error = f"{type(exc).__name__}: {exc}"
                error_traceback = traceback.format_exc()
        duration = perf_counter() - check_start
        out, err = stdout.getvalue(), stderr.getvalue()
        results.append({
            "name": name,
            "status": status,
            "duration_seconds": round(duration, 6),
            "stdout": out,
            "stderr": err,
            "error": error,
            "traceback": error_traceback,
        })
        print(out, end="")
        print(err, end="", file=sys.stderr)
        print(f"[{status}] {name} ({duration:.2f}s)")
        if error:
            print(error, file=sys.stderr)

    passed = sum(item["status"] == "PASS" for item in results)
    failed = len(results) - passed
    report = {
        "schema_version": 1,
        "suite_id": str(suite_id),
        "title": title,
        "status": "PASS" if failed == 0 else "FAIL",
        "started_at": started.isoformat(),
        "finished_at": datetime.now(UTC).isoformat(),
        "duration_seconds": round(perf_counter() - suite_start, 6),
        "environment": {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "working_directory": str(Path.cwd()),
            "command": sys.argv,
            "variables": {key: os.environ[key] for key in REPORT_ENV_KEYS if key in os.environ},
        },
        "summary": {"total": len(results), "passed": passed, "failed": failed, "skipped": 0},
        "checks": results,
    }
    path = report_path(suite_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)
    print(f"JSON report: {path}")
    return report


def test_report_writer():
    """Exercise report output, error capture, and environment allowlisting."""
    global REPORT_DIR
    original_report_dir = REPORT_DIR
    env_keys = (*REPORT_ENV_KEYS, "DATABASE_URL")
    original_env = {key: os.environ.get(key) for key in env_keys}
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            REPORT_DIR = Path(temp_dir)
            for key in env_keys:
                os.environ.pop(key, None)
            os.environ["INTEGRATION_USER_URL"] = "http://127.0.0.1:18080"
            os.environ["DATABASE_URL"] = "must-not-be-recorded"

            def passed_check():
                print("measured rows=12")

            def failed_check():
                raise ValueError("sample failure")

            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                report = run_suite(
                    "self-test", "Report Writer Self-Test",
                    [("data check", passed_check), ("failed check", failed_check)],
                )
            saved = json.loads((Path(temp_dir) / "suite-self-test.json").read_text(encoding="utf-8"))
            assert report["status"] == "FAIL"
            assert report["summary"] == {"total": 2, "passed": 1, "failed": 1, "skipped": 0}
            assert saved["environment"]["variables"] == {
                "INTEGRATION_USER_URL": "http://127.0.0.1:18080"
            }
            assert saved["checks"][0]["stdout"] == "measured rows=12\n"
            assert saved["checks"][1]["error"] == "ValueError: sample failure"
            assert "ValueError: sample failure" in saved["checks"][1]["traceback"]
            print("PASS: JSON output, failure details, and environment allowlist")
        finally:
            REPORT_DIR = original_report_dir
            for key, value in original_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


def _blocked_report(suite_id: str, title: str, message: str) -> dict:
    now = datetime.now(UTC).isoformat()
    return {
        "schema_version": 1, "suite_id": suite_id, "title": title,
        "status": "BLOCKED", "started_at": now, "finished_at": now,
        "duration_seconds": 0,
        "summary": {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "blocked": 1},
        "checks": [{"name": "Python virtual environment", "status": "BLOCKED",
                    "error": message, "stdout": "", "stderr": message,
                    "duration_seconds": 0}],
    }


def main():
    started = datetime.now(UTC)
    start_time = perf_counter()
    results = []
    print("=" * 70)
    print("       OTOVALUE END-TO-END TEST SUITE RUNNER")
    print("=" * 70)

    for suite_id, title, script_path in SUITES:
        print(f"\n>>> MENJALANKAN SUITE {suite_id}: {title}")
        suite_start = perf_counter()
        suite_report_file = report_path(suite_id)
        suite_report_file.unlink(missing_ok=True)
        stdout = ""
        stderr = ""
        res = None

        if sys.prefix == sys.base_prefix:
            stderr = "Jalankan seluruh suite memakai virtual environment .venv"
            status = "BLOCKED"
            blocked = _blocked_report(suite_id, title, stderr)
            suite_report_file.parent.mkdir(parents=True, exist_ok=True)
            suite_report_file.write_text(json.dumps(blocked, indent=2) + "\n", encoding="utf-8")
        elif script_path is None:
            report = run_suite(suite_id, title, [("Report writer behavior", test_report_writer)])
            status = report["status"]
            stdout = ""
        else:
            res = subprocess.run(
                [sys.executable, str(script_path)], capture_output=True, text=True, check=False
            )
            stdout, stderr = res.stdout, res.stderr
            status = "PASS" if res.returncode == 0 else "FAIL"

        duration = perf_counter() - suite_start
        print(stdout, end="")
        if stderr:
            print(stderr, file=sys.stderr, end="" if stderr.endswith("\n") else "\n")
        suite_report = None
        if suite_report_file.exists():
            try:
                suite_report = json.loads(suite_report_file.read_text(encoding="utf-8"))
                if suite_report.get("status") != "PASS":
                    status = "FAIL" if suite_report.get("status") == "FAIL" else suite_report.get("status", status)
            except (OSError, json.JSONDecodeError):
                status = "FAIL"
        else:
            status = "FAIL"
        results.append({
            "suite_id": suite_id,
            "title": title,
            "status": status,
            "duration_seconds": round(duration, 6),
            "return_code": res.returncode if res else (0 if status == "PASS" else None),
            "report_file": str(suite_report_file),
            "stdout": stdout,
            "stderr": stderr,
            "report": suite_report,
        })

    passed = sum(item["status"] == "PASS" for item in results)
    failed = sum(item["status"] == "FAIL" for item in results)
    blocked = sum(item["status"] == "BLOCKED" for item in results)
    status = "PASS" if passed == len(results) else ("FAIL" if failed else "BLOCKED")
    report = {
        "schema_version": 1,
        "suite_id": "all",
        "title": "OtoValue End-to-End Test Suites",
        "status": status,
        "started_at": started.isoformat(),
        "finished_at": datetime.now(UTC).isoformat(),
        "duration_seconds": round(perf_counter() - start_time, 6),
        "environment": {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "working_directory": str(Path.cwd()),
            "command": sys.argv,
            "variables": {key: os.environ[key] for key in REPORT_ENV_KEYS if key in os.environ},
        },
        "summary": {
            "total": len(results), "passed": passed, "failed": failed,
            "blocked": blocked,
        },
        "suites": results,
    }
    path = report_path("all")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)

    print("\n" + "=" * 70)
    print("                 RINGKASAN HASIL PENGUJIAN")
    print("=" * 70)
    for item in results:
        print(f"  {item['title']:<32} [{item['status']}] ({item['duration_seconds']:.2f}s)")
    print(f"Status Akhir : {status} ({passed} pass, {failed} fail, {blocked} blocked)")
    print(f"JSON report  : {path}")
    print("=" * 70)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
