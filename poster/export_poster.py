"""Export HTML poster to high-resolution PNG with DPI metadata."""

import argparse
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright


def export_poster(
    html_file: Path,
    out_file: Path,
    width: int = 1376,
    height: int = 768,
    scale: int = 2,
    dpi: int = 300,
) -> None:
    if not html_file.exists():
        raise FileNotFoundError(f"File HTML tidak ditemukan: {html_file}")

    out_file.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(
            viewport={"width": width, "height": height},
            device_scale_factor=scale,
        )
        page.goto(html_file.resolve().as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(out_file))
        browser.close()

    with Image.open(out_file) as im:
        im.save(out_file, dpi=(dpi, dpi))

    with Image.open(out_file) as check:
        print(f"Berhasil: {out_file} | Ukuran: {check.size} | DPI: {dpi}")


def main() -> None:
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Export poster HTML ke PNG resolusi tinggi.")
    parser.add_argument("-i", "--input", type=Path, default=here / "latar-belakang.html", help="Path file HTML")
    parser.add_argument("-o", "--output", type=Path, default=here / "latar-belakang-300dpi.png", help="Path output PNG")
    parser.add_argument("--width", type=int, default=1376, help="Lebar viewport CSS (default: 1376)")
    parser.add_argument("--height", type=int, default=768, help="Tinggi viewport CSS (default: 768)")
    parser.add_argument("--scale", type=int, default=2, help="Device scale factor (default: 2)")
    parser.add_argument("--dpi", type=int, default=300, help="Metadata DPI (default: 300)")
    args = parser.parse_args()
    export_poster(args.input, args.output, args.width, args.height, args.scale, args.dpi)


if __name__ == "__main__":
    main()
