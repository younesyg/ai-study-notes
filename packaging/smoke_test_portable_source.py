from __future__ import annotations

import sys
import zipfile
from io import BytesIO
from pathlib import Path


def main(root: Path) -> None:
    web_ui = root / "web-ui"
    sys.path.insert(0, str(web_ui))
    import local_backend

    sample = """# جزوه آزمایشی

این عبارت Persian و English (Environmental Diseases) شامل عدد 123 و پرانتز است.

| فارسی | English |
|---|---|
| بیماری | Disease 42 |
"""
    payload = local_backend.markdown_to_docx(sample)
    with zipfile.ZipFile(BytesIO(payload)) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")

    required = {
        "paragraph bidi": "<w:bidi" in xml,
        "RTL run": '<w:rtl w:val="1"' in xml,
        "LTR run": '<w:rtl w:val="0"' in xml,
        "Persian language tag": "fa-IR" in xml,
        "English language tag": "en-US" in xml,
        "English phrase retained": "Environmental Diseases" in xml,
        "English table cell retained": "Disease 42" in xml,
    }
    failed = [name for name, ok in required.items() if not ok]
    for name, ok in required.items():
        print(("PASS" if ok else "FAIL") + ": " + name)
    if failed:
        raise SystemExit("DOCX mixed-script bidi smoke test failed: " + ", ".join(failed))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root", type=Path)
    main(parser.parse_args().project_root.resolve())
