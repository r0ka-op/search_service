"""
Функциональные тесты. Перед запуском сервис должен быть поднят
(например через docker-compose up), тесты дергают его по http.

Запуск:
    pytest tests/test_api.py
"""
import os
import asyncio
from datetime import datetime

import httpx
import pytest

BASE_URL = os.getenv("TEST_BASE_URL", "http://localhost:8000")

TEST_DOC_ID = 999999  # специально большой id, чтобы не пересечься с реальными данными


@pytest.mark.asyncio
async def test_add_search_delete_flow():
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=10) as client:
        # на всякий случай чистим, если предыдущий запуск тестов упал и не удалил документ
        await client.delete(f"/documents/{TEST_DOC_ID}")

        payload = {
            "id": TEST_DOC_ID,
            "rubrics": ["тест"],
            "text": "уникальный текст для проверки поиска бла бла зюзюка",
            "created_date": datetime.utcnow().isoformat(),
        }

        # добавляем документ
        resp = await client.post("/documents", json=payload)
        assert resp.status_code == 200
        assert resp.json()["id"] == TEST_DOC_ID

        # elasticsearch индексирует не мгновенно, поэтому небольшая пауза
        await asyncio.sleep(1)

        # ищем по уникальному слову из текста
        resp = await client.get("/search", params={"q": "зюзюка"})
        assert resp.status_code == 200
        data = resp.json()
        found_ids = [item["id"] for item in data["items"]]
        assert TEST_DOC_ID in found_ids

        # удаляем документ
        resp = await client.delete(f"/documents/{TEST_DOC_ID}")
        assert resp.status_code == 200

        # проверяем что повторное удаление дает 404
        resp = await client.delete(f"/documents/{TEST_DOC_ID}")
        assert resp.status_code == 404


@pytest.mark.asyncio
async def test_search_without_results():
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=10) as client:
        resp = await client.get("/search", params={"q": "словокотороеточнонигденевстретится12345"})
        assert resp.status_code == 200
        assert resp.json()["count"] == 0
