#!/usr/bin/env python3
# Suite 2: Pengujian Unit, Verifikasi Statis, dan Utilitas.
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

def test_2_1_backend_pytest():
    # Jalankan seluruh unit test backend dengan pytest menggunakan database SQLite terisolasi.
    print("--- [2.1] Backend Pytest Suite ---")
    cmd = [sys.executable, "-m", "pytest", "tests", "-q"]
    res = subprocess.run(cmd, cwd=REPO_ROOT / "backend", capture_output=True, text=True)
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(res.stderr.strip(), file=sys.stderr)
    if res.returncode != 0:
        raise RuntimeError("Pytest backend gagal!")
    match = re.search(r"(\d+) passed", res.stdout)
    assert match, f"Ringkasan Pytest tidak menunjukkan test lulus: {res.stdout}"
    print(f" PASS: {match.group(1)} unit test backend lulus isolasi (SQLite)")

def test_2_2_static_verification():
    # Periksa kompilasi bytecode Python dan kebersihan whitespace melalui git diff --check.
    print("--- [2.2] Verifikasi Statis & Bytecode ---")
    compile_cmd = [sys.executable, "-m", "compileall", "-q", str(REPO_ROOT / "backend" / "app"), str(REPO_ROOT / "ml" / "scripts")]
    res_compile = subprocess.run(compile_cmd, capture_output=True, text=True)
    if res_compile.stdout:
        print(res_compile.stdout.strip())
    if res_compile.stderr:
        print(res_compile.stderr.strip(), file=sys.stderr)
    assert res_compile.returncode == 0, f"Compile error:\n{res_compile.stderr}"

    diff_cmd = ["git", "diff", "--check"]
    res_diff = subprocess.run(diff_cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if res_diff.stdout:
        print(res_diff.stdout.strip())
    if res_diff.stderr:
        print(res_diff.stderr.strip(), file=sys.stderr)
    assert res_diff.returncode == 0, f"Git diff check gagal:\n{res_diff.stdout}"
    print(" PASS: python compileall bersih & git diff --check bebas whitespace error")


def test_2_3_format_currency_node():
    # Uji fungsi formatIDR, formatSignedIDR, dan formatShortIDR di Node.js.
    print("--- [2.3] formatCurrency JavaScript Utility ---")
    js_test = """
    import('./frontend/src/utils/formatCurrency.js').then(m => {
        if (!m.formatIDR(0).includes('0')) process.exit(1);
        if (!m.formatIDR(150000000).includes('150')) process.exit(1);
        if (!m.formatSignedIDR(-5000).includes('5.000')) process.exit(1);
        if (!m.formatShortIDR(250000000).includes('250')) process.exit(1);
        process.exit(0);
    }).catch(err => {
        console.error(err);
        process.exit(1);
    });
    """
    cmd = ["node", "-e", js_test]
    res = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(res.stderr.strip(), file=sys.stderr)
    assert res.returncode == 0, f"Node formatCurrency assert gagal: {res.stderr}"
    print(" PASS: formatCurrency.js (formatIDR, formatSignedIDR, formatShortIDR) lolos")

if __name__ == "__main__":
    from run_all import run_suite

    report = run_suite("2", "Suite 2: Unit Testing", [
        ("2.1 Backend Pytest", test_2_1_backend_pytest),
        ("2.2 Static verification", test_2_2_static_verification),
        ("2.3 Currency formatting utility", test_2_3_format_currency_node),
    ])
    raise SystemExit(0 if report["status"] == "PASS" else 1)
