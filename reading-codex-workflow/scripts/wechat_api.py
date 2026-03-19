from __future__ import annotations

import json
import mimetypes
import os
import uuid
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


TOKEN_URL = "https://api.weixin.qq.com/cgi-bin/token"
INLINE_IMAGE_URL = "https://api.weixin.qq.com/cgi-bin/media/uploadimg"
MATERIAL_URL = "https://api.weixin.qq.com/cgi-bin/material/add_material"
DRAFT_ADD_URL = "https://api.weixin.qq.com/cgi-bin/draft/add"


class WeChatClient:
    def __init__(self, app_id: str, app_secret: str) -> None:
        self.app_id = app_id
        self.app_secret = app_secret

    @classmethod
    def from_env(cls) -> "WeChatClient":
        app_id = os.getenv("WECHAT_APP_ID")
        app_secret = os.getenv("WECHAT_APP_SECRET")
        if not app_id or not app_secret:
            raise ValueError("WECHAT_APP_ID and WECHAT_APP_SECRET are required.")
        return cls(app_id=app_id, app_secret=app_secret)

    def get_access_token(self) -> str:
        query = urlencode(
            {
                "grant_type": "client_credential",
                "appid": self.app_id,
                "secret": self.app_secret,
            }
        )
        with urlopen(f"{TOKEN_URL}?{query}", timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        token = payload.get("access_token")
        if not token:
            raise ValueError(f"Failed to get access token: {payload}")
        return token

    def upload_inline_image(self, token: str, image_path: Path) -> str:
        payload, boundary = _build_multipart({"media": image_path})
        request = Request(
            f"{INLINE_IMAGE_URL}?access_token={token}",
            data=payload,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
        image_url = result.get("url")
        if not image_url:
            raise ValueError(f"Inline image upload failed: {result}")
        return image_url

    def upload_cover_material(self, token: str, image_path: Path) -> str:
        payload, boundary = _build_multipart({"media": image_path})
        request = Request(
            f"{MATERIAL_URL}?access_token={token}&type=image",
            data=payload,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
        media_id = result.get("media_id")
        if not media_id:
            raise ValueError(f"Cover upload failed: {result}")
        return media_id

    def add_draft(
        self,
        token: str,
        *,
        title: str,
        author: str,
        digest: str,
        content_html: str,
        thumb_media_id: str,
        content_source_url: str,
    ) -> str:
        payload = {
            "articles": [
                {
                    "title": title,
                    "author": author,
                    "digest": digest,
                    "content": content_html,
                    "content_source_url": content_source_url,
                    "thumb_media_id": thumb_media_id,
                }
            ]
        }
        request = Request(
            f"{DRAFT_ADD_URL}?access_token={token}",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
        media_id = result.get("media_id")
        if not media_id:
            raise ValueError(f"Draft add failed: {result}")
        return media_id


def _build_multipart(files: dict[str, Path]) -> tuple[bytes, str]:
    boundary = f"----CodexBoundary{uuid.uuid4().hex}"
    chunks: list[bytes] = []
    for field_name, file_path in files.items():
        mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(
            (
                f'Content-Disposition: form-data; name="{field_name}"; '
                f'filename="{file_path.name}"\r\n'
            ).encode("utf-8")
        )
        chunks.append(f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8"))
        chunks.append(file_path.read_bytes())
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), boundary

