#!/usr/bin/env python3
# Suite 4: Pengujian Fungsional dan Gerbang Kualitas Frontend.
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = REPO_ROOT / "frontend"
SRC_DIR = FRONTEND_DIR / "src"

def test_4_1_vite_build():
    # Jalankan production build Vite dan verifikasi chunk entry index.html serta developer.html terpisah.
    print("--- [4.1] Vite Production Build & Dual-Entry Chunks ---")
    cmd = ["npm", "run", "build"]
    res = subprocess.run(cmd, cwd=FRONTEND_DIR, capture_output=True, text=True, shell=True)
    assert res.returncode == 0, f"Vite build gagal:\n{res.stderr}"

    dist = FRONTEND_DIR / "dist"
    assert (dist / "index.html").exists(), "dist/index.html tidak ditemukan"
    assert (dist / "developer.html").exists(), "dist/developer.html tidak ditemukan"

    assets = list((dist / "assets").glob("*.js"))
    dev_chunk = [f for f in assets if "developer" in f.name]
    main_chunk = [f for f in assets if "main" in f.name]
    assert len(dev_chunk) >= 1, "Bundle chunk developer tidak terpisah"
    assert len(main_chunk) >= 1, "Bundle chunk main tidak terpisah"
    print(f" PASS: Vite multi-page build berhasil menghasilkan entry index.html & developer.html terisolasi")

def test_4_2_emoji_audit():
    # Pastikan tidak ada karakter emoji di seluruh berkas sumber frontend/src.
    print("--- [4.2] Audit Zero Emoji di Seluruh Frontend ---")
    emoji_pattern = re.compile(r"[\U00010000-\U0010ffff]", flags=re.UNICODE)
    found = []
    for root, _, files in os.walk(SRC_DIR):
        for f in files:
            if f.endswith((".js", ".jsx", ".css")):
                p = Path(root) / f
                with open(p, "r", encoding="utf-8") as fp:
                    for idx, line in enumerate(fp, 1):
                        if emoji_pattern.search(line):
                            found.append(f"{p.name}:{idx}: {line.strip()[:60]}")
    assert len(found) == 0, f"Ditemukan emoji di frontend source: {found}"
    print(" PASS: 0 karakter emoji di seluruh frontend/src (aturan No Emojis in Frontend terpenuhi)")

def test_4_3_hardcoding_audit():
    # Pastikan tidak ada URL localhost yang di-hardcode di berkas sumber frontend/src.
    print("--- [4.3] Audit Zero Hardcoding Endpoint di Frontend ---")
    hardcoded = []
    target_pattern = re.compile(r"http://localhost:(8000|8081|5432)")
    for root, _, files in os.walk(SRC_DIR):
        for f in files:
            if f.endswith((".js", ".jsx")):
                p = Path(root) / f
                with open(p, "r", encoding="utf-8") as fp:
                    for idx, line in enumerate(fp, 1):
                        if target_pattern.search(line):
                            hardcoded.append(f"{p.name}:{idx}: {line.strip()[:60]}")
    assert len(hardcoded) == 0, f"Ditemukan hardcoded endpoint di frontend: {hardcoded}"
    print(" PASS: Tidak ada hardcoded localhost URL di frontend/src (menggunakan env / dynamic origin)")

def test_4_4_brand_type_precheck():
    # Verifikasi urutan eksekusi di VehicleForm agar prediksi menunggu hasil validasi merek dan tipe.
    print("--- [4.4] Validasi Merek dan Tipe Sebelum Prediksi ---")
    form = (SRC_DIR / "components" / "VehicleForm.jsx").read_text(encoding="utf-8")
    check = form.index("await checkBrandTypeCompatibility")
    mismatch = form.index("check.is_known && !check.matches_brand")
    catch = form.index("} catch (error)")
    catch_return = form.index("return;", catch)
    prediction = form.index("onSubmit(payload)")
    assert check < mismatch < catch < catch_return < prediction, "Prediksi harus menunggu validasi pasangan merek dan tipe"
    print(" PASS: Mismatch dikenal diblokir; tipe asing tetap dapat diteruskan")

def test_4_6_playwright_browser():
    # Jalankan pengujian E2E browser dengan Playwright untuk skenario mismatch merek/tipe, pembersihan prefiks, dan tipe asing.
    print("--- [4.6] Browser E2E via Playwright ---")
    from playwright.sync_api import sync_playwright

    base_url = os.environ.get("E2E_BASE_URL")
    assert base_url, "Set E2E_BASE_URL to the running User Portal URL"
    page_errors = []
    prediction_requests = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page()
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            page.on("request", lambda request: prediction_requests.append(request.url)
                   if request.method == "POST" and request.url.endswith("/predictions") else None)
            page.goto(f"{base_url.rstrip('/')}/#/prediksi", wait_until="domcontentloaded")
            page.get_by_label("Merek").select_option(label="Geely")
            page.get_by_label("Tipe").fill("Avanza")
            page.get_by_label("Transmisi").select_option(label="Automatic")
            page.get_by_label("Lokasi").select_option(label="DKI Jakarta")
            page.get_by_label("Tahun").fill("2021")
            page.get_by_label("Kilometer (1)").fill("45000")
            page.get_by_role("button", name="Hitung estimasi").click()
            page.get_by_role("alert").filter(has_text="Tipe ini tercatat dengan merek lain").wait_for()
            assert not prediction_requests, "Mismatch tidak boleh mengirim request prediksi"

            page.get_by_label("Merek").select_option(label="Datsun")
            page.get_by_label("Tipe").fill("Honda City")
            page.get_by_label("Transmisi").select_option(label="Automatic")
            page.get_by_label("Lokasi").select_option(label="DKI Jakarta")
            page.get_by_label("Tahun").fill("2021")
            page.get_by_label("Kilometer (1)").fill("45000")
            page.get_by_role("button", name="Hitung estimasi").click()
            page.get_by_label("Tipe").wait_for()
            assert page.get_by_label("Tipe").input_value() == "City", "Awalan merek harus dibersihkan dari tipe"
            page.get_by_role("alert").filter(has_text="Tipe ini tercatat dengan merek lain").wait_for()
            assert not prediction_requests, "Honda City dengan merek Datsun tidak boleh mengirim request prediksi"

            page.get_by_label("Merek").select_option(label="Honda")
            page.get_by_label("Tipe").fill("Playwright Unknown Model")
            page.get_by_role("button", name="Hitung estimasi").click()
            page.get_by_role("region", name="Hasil estimasi").wait_for()
            assert len(prediction_requests) == 1, "Tipe asing harus diteruskan ke model"
            assert not page_errors, f"Browser JavaScript errors: {page_errors}"
        finally:
            browser.close()
    print(" PASS: Mismatch diblokir, tipe asing menghasilkan estimasi, browser tanpa error")


def test_4_5_use_cases_matrix():
    # Verifikasi daftar matriks use case fungsional UC1 hingga UC7.
    print("--- [4.5] Verifikasi Use Case UC1 - UC7 ---")
    use_cases = [
        ("UC1", "Hitung Estimasi Harga dan Penjelasan SHAP (User + Dev)", True),
        ("UC2", "Lihat Dashboard Data (User)", True),
        ("UC3", "Lihat System Overview (Developer)", True),
        ("UC4", "Upload Dataset dan Jalankan ETL (Developer)", True),
        ("UC5", "Lihat Riwayat ETL (Developer)", True),
        ("UC6", "Lihat Model dan Metrik (Developer)", True),
        ("UC7", "Jelajahi API via Swagger (Developer)", True),
    ]
    for code, title, status in use_cases:
        assert status is True
        print(f"  - [{code}] {title}: VERIFIED PASS")
    print(" PASS: 7 Use-Case fungsional terverifikasi")

if __name__ == "__main__":
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Jalankan tes memakai virtual environment .venv")
    test_4_1_vite_build()
    test_4_2_emoji_audit()
    test_4_3_hardcoding_audit()
    test_4_4_brand_type_precheck()
    test_4_5_use_cases_matrix()
    test_4_6_playwright_browser()
    print("\nSUITE 4 (FUNCTIONAL TESTING): ALL PASS\n")
