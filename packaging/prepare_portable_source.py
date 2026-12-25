from pathlib import Path


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one occurrence, found {count}: {old[:100]!r}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8", newline="")


def replace_all(path: Path, old: str, new: str, minimum: int = 1) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count < minimum:
        raise SystemExit(f"{path}: expected at least {minimum} occurrences, found {count}: {old!r}")
    path.write_text(text.replace(old, new), encoding="utf-8", newline="")


def main(root: Path) -> None:
    backend = root / "web-ui" / "local_backend.py"
    app = root / "web-ui" / "app.js"
    html = root / "web-ui" / "index.html"
    launcher = root / "packaging" / "START-AI-Study-Notes.bat"

    # Serve the UI from the local bridge, so the browser uses same-origin requests.
    replace_once(
        backend,
        "    def do_GET(self):\n",
        """    def do_GET(self):
        if self.path in ("/", "/index.html", "/app.js", "/styles.css"):
            relative = "index.html" if self.path == "/" else self.path.lstrip("/")
            target = app_root() / "web-ui" / relative
            try:
                payload = target.read_bytes()
            except OSError:
                return self.sendj(404, {"ok": False, "error": "فایل رابط کاربری پیدا نشد."})
            content_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(payload)
            return
""",
    )

    # Reject browser requests from other origins (CSRF protection for localhost APIs).
    replace_once(
        backend,
        "    def do_POST(self):\n",
        """    def do_POST(self):
        origin = self.headers.get("Origin")
        if origin and origin not in ("http://127.0.0.1:8765", "http://localhost:8765"):
            return self.sendj(403, {"ok": False, "error": "درخواست از مبدأ غیرمجاز رد شد."})
""",
    )

    # The UI is now same-origin; do not grant every website CORS access to the local API.
    replace_all(
        backend,
        " self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Headers','Content-Type'); self.send_header('Access-Control-Allow-Methods','GET,POST,OPTIONS');",
        "",
    )

    replace_all(app, "http://127.0.0.1:8765", "")
    replace_once(launcher, 'start "" "%~dp0web-ui\\index.html"', 'start "" "http://127.0.0.1:8765/"')

    # The parser explicitly supports PPTX and PDF, not the legacy binary PPT format.
    replace_all(html, "فرمت‌های مجاز: PPTX، PPT، PDF", "فرمت‌های مجاز: PPTX، PDF")
    replace_all(
        html,
        'accept=".pptx,.ppt,.pdf,application/pdf,application/vnd.openxmlformats-officedocument.presentationml.presentation"',
        'accept=".pptx,.pdf,application/pdf,application/vnd.openxmlformats-officedocument.presentationml.presentation"',
    )
    replace_all(
        html,
        "در این پیش‌نمایش، کلید ذخیره یا ارسال نمی‌شود. اتصال امن در موتور نهایی پیاده‌سازی خواهد شد.",
        "کلید فقط برای همان درخواست از طریق پل محلی استفاده می‌شود و در فایل پروژه ذخیره نمی‌شود.",
    )

    print("Portable source prepared: same-origin local UI, localhost origin check, truthful PPT/PDF input label.")


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        raise SystemExit("Usage: prepare_portable_source.py <extracted-project-root>")
    main(Path(sys.argv[1]).resolve())
