"""Cliente PikPak: login, offline_download, polling e share link."""
from __future__ import annotations

import asyncio
import hashlib
import logging
import aiohttp

logger = logging.getLogger(__name__)

API_BASE = "https://api-drive.mypikpak.com"
USER_API = "https://user.mypikpak.com"
CLIENT_ID     = "YNxT9w7GMdWvEOKa"
CLIENT_SECRET = "dbw2OtmVEeuUvIptb1Coyg"


def _md5(s: str) -> str:
    return hashlib.md5(s.encode()).hexdigest()


class PikPakClient:
    def __init__(self, username: str, password: str, offline_path: str = ""):
        self.username = username
        self.password = password
        self.offline_path = offline_path
        self._token: str | None = None
        self._session: aiohttp.ClientSession | None = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if not self._session or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session

    async def login(self):
        session = await self._get_session()
        payload = {
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "username": self.username,
            "password": _md5(self.password),
        }
        async with session.post(f"{USER_API}/v1/auth/signin", json=payload) as r:
            r.raise_for_status()
            data = await r.json()
            self._token = data["access_token"]
            logger.info("PikPak login OK")

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._token}"}

    async def offline_download(self, link: str) -> dict:
        session = await self._get_session()
        payload = {
            "kind": "drive#file",
            "name": "",
            "upload_type": "UPLOAD_TYPE_URL",
            "url": {"url": link},
            "folder_type": "OFFLINE",
        }
        if self.offline_path:
            payload["parent_id"] = self.offline_path
        async with session.post(
            f"{API_BASE}/drive/v1/files", headers=self._headers(), json=payload
        ) as r:
            r.raise_for_status()
            return await r.json()

    async def wait_for_task(self, task_id: str, timeout: int = 300, interval: int = 5) -> tuple[str, str]:
        """Aguarda task completar. Retorna (file_id, file_name)."""
        session = await self._get_session()
        elapsed = 0
        while elapsed < timeout:
            async with session.get(
                f"{API_BASE}/drive/v1/tasks/{task_id}", headers=self._headers()
            ) as r:
                r.raise_for_status()
                data = await r.json()
            task = data.get("task", data)
            phase = task.get("phase", "")
            if phase == "PHASE_TYPE_COMPLETE":
                return task.get("file_id", ""), task.get("file_name", "")
            if phase == "PHASE_TYPE_ERROR":
                raise RuntimeError(task.get("message", "task error"))
            await asyncio.sleep(interval)
            elapsed += interval
        raise asyncio.TimeoutError(f"task {task_id} nao completou em {timeout}s")

    async def create_share(self, file_id: str) -> str:
        session = await self._get_session()
        payload = {"file_ids": [file_id], "share_to": "publiclink", "expiration_days": -1, "pass_code_option": "NOT_REQUIRED"}
        async with session.post(
            f"{API_BASE}/drive/v1/share", headers=self._headers(), json=payload
        ) as r:
            r.raise_for_status()
            data = await r.json()
            return data.get("share_url", "")

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
