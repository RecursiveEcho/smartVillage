import hashlib
import os

import httpx
from dotenv import load_dotenv
from langchain_core.documents import Document

from rag_service import announcement_vector_store


load_dotenv()

# 从环境变量读取 Java 后端地址，去掉末尾斜杠，避免拼接 URL 时出现 "//"。
BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://localhost:8090").rstrip("/")


def fetch_published_announcements() -> list[dict]:
    """读取后端返回的已发布公告列表。"""
    records = []
    current = 1
    while True:
        response = httpx.get(
            f"{BACKEND_BASE_URL}/announcements",
            params={"current": current, "size": 100},
            timeout=10,
        )
        response.raise_for_status()
        result = response.json()
        if result["code"] != 200:
            raise RuntimeError(result["message"])
        page = result["data"]
        records.extend(page["records"])
        if current >= page["pages"] or not page["records"]:
            return records
        current += 1


def build_documents(announcements: list[dict]) -> tuple[list[Document], list[str]]:
    """把后端公告转换成向量库需要的 Document 和稳定 ID。"""
    documents = []
    ids = []

    for announcement in announcements:
        # 业务公告 ID 用字符串保存，便于作为 metadata 和向量库 ID 的一部分。
        announcement_id = str(announcement["id"])
        document = Document(
            page_content=(
                f"公告标题：{announcement['title']}\n"
                f"公告内容：{announcement['content']}\n"
                f"发布时间：{announcement.get('publishTime', '')}"
            ),
            metadata={
                # metadata 不直接作为主要检索文本，但用于来源展示和后续业务核验。
                "announcement_id": announcement_id,
                "source": f"{BACKEND_BASE_URL}/announcements/{announcement_id}",
                "title": announcement["title"],
                "status": int(announcement["status"]),
                "update_time": announcement.get("updateTime", ""),
                "content_hash": hashlib.sha256(
                    announcement["content"].encode("utf-8")
                ).hexdigest(),
            },
        )
        documents.append(document)
        # 使用稳定 ID，重复同步时可以准确对应同一条公告。
        ids.append(f"announcement-{announcement_id}")

    return documents, ids


def sync_announcements() -> int:
    """按稳定公告 ID 同步已发布公告，并清理已经不再发布的旧文档。"""
    announcements = fetch_published_announcements()
    documents, ids = build_documents(announcements)

    existing = announcement_vector_store.get(include=["metadatas"])
    existing_ids = set(existing.get("ids", []))
    current_ids = set(ids)
    stale_ids = existing_ids - current_ids
    if stale_ids:
        announcement_vector_store.delete(ids=list(stale_ids))

    existing_by_id = {
        item_id: metadata
        for item_id, metadata in zip(
            existing.get("ids", []), existing.get("metadatas", [])
        )
    }
    changed_documents = []
    changed_ids = []
    for document, document_id in zip(documents, ids):
        metadata = existing_by_id.get(document_id)
        if metadata is None or (
            metadata.get("update_time") != document.metadata.get("update_time")
            or metadata.get("title") != document.metadata.get("title")
            or metadata.get("content_hash") != document.metadata.get("content_hash")
        ):
            changed_documents.append(document)
            changed_ids.append(document_id)

    if changed_documents:
        to_add_docs, to_add_ids = [], []
        to_update_docs, to_update_ids = [], []

        for document, document_id in zip(changed_documents, changed_ids):
            if document_id in existing_ids:
                to_update_docs.append(document)
                to_update_ids.append(document_id)
            else:
                to_add_docs.append(document)
                to_add_ids.append(document_id)

        if to_update_ids:
            announcement_vector_store.update_documents(
                ids=to_update_ids,
                documents=to_update_docs,
            )
        if to_add_ids:
            announcement_vector_store.add_documents(
                documents=to_add_docs,
                ids=to_add_ids,
            )

    return len(documents)

if __name__ == "__main__":
    # 只有直接运行本文件时才执行同步；被其他模块导入时不会自动同步。
    count = sync_announcements()
    print(f"已同步 {count} 条已发布公告")
