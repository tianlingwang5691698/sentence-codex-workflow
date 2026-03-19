from __future__ import annotations

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .render_wechat import render_manual_article_html, render_manual_wechat_html
from .wechat_api import WeChatClient


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key and key not in os.environ:
            os.environ[key] = value


def _truncate_wechat_title(title: str, max_bytes: int = 64) -> str:
    encoded = title.encode("utf-8")
    if len(encoded) <= max_bytes:
        return title
    suffix = "..."
    suffix_bytes = suffix.encode("utf-8")
    buffer = bytearray()
    for char in title:
        chunk = char.encode("utf-8")
        if len(buffer) + len(chunk) + len(suffix_bytes) > max_bytes:
            break
        buffer.extend(chunk)
    return buffer.decode("utf-8", errors="ignore") + suffix


class EditorHandler(BaseHTTPRequestHandler):
    root: Path

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if self.path == "/api/render-preview":
                html = render_manual_article_html(payload)
                self._send_json(200, {"html": html})
                return
            if self.path == "/api/publish-draft":
                result = self._publish_draft(payload)
                self._send_json(200, result)
                return
            self._send_json(404, {"error": "Not found"})
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})

    def log_message(self, format: str, *args) -> None:
        return

    def _publish_draft(self, payload: dict) -> dict:
        article = payload.get("article", {})
        title = "外刊每日一句 | 长难句拆解"
        digest = self._build_digest(payload)
        cover_path = Path(article.get("cover_path", "")).expanduser().resolve()
        if not cover_path.exists():
            raise ValueError(f"Cover file not found: {cover_path}")

        client = WeChatClient.from_env()
        token = client.get_access_token()
        inline_image_url = client.upload_inline_image(token, cover_path)
        html = render_manual_wechat_html(payload, inline_image_url=inline_image_url)
        thumb_media_id = client.upload_cover_material(token, cover_path)
        media_id = client.add_draft(
            token,
            title=title,
            author=os.getenv("WECHAT_AUTHOR", "CafeCentral"),
            digest=digest,
            content_html=html,
            thumb_media_id=thumb_media_id,
            content_source_url=article.get("url", ""),
        )
        output_dir = Path(article.get("output_dir", "")).expanduser()
        if output_dir:
            output_dir.mkdir(parents=True, exist_ok=True)
            (output_dir / "manual_publish_wechat.html").write_text(html, encoding="utf-8")
            (output_dir / "manual_publish_result.json").write_text(
                json.dumps(
                    {
                        "media_id": media_id,
                        "title": title,
                        "inline_image_url": inline_image_url,
                        "cover_path": str(cover_path),
                    },
                    ensure_ascii=False,
                    indent=2,
                ) + "\n",
                encoding="utf-8",
            )
        return {"media_id": media_id, "title": title}

    def _build_digest(self, payload: dict) -> str:
        raw = payload.get("raw_content", "").strip()
        if raw:
            compact = " ".join(line.strip() for line in raw.splitlines() if line.strip())
            return compact[:120]
        sentence = payload.get("sentence", "").strip()
        return sentence[:120]

    def _send_json(self, status: int, payload: dict) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")


def main() -> None:
    parser = argparse.ArgumentParser(description="Local server for previewing and publishing manual 5-9 content.")
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parents[1]),
        help="Workflow root directory",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    _load_env_file(root / ".env")

    EditorHandler.root = root
    server = ThreadingHTTPServer((args.host, args.port), EditorHandler)
    print(f"Editor server running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
