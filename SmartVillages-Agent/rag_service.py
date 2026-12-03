import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

load_dotenv(verbose=True)

# 读取 .env 中的配置
dashscope_base_url = os.getenv("DASHSCOPE_BASE_URL")
dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")

# 创建向量模型客户端
embedding = OpenAIEmbeddings(
    model="text-embedding-v4",
    api_key=dashscope_api_key,
    base_url=dashscope_base_url,
    check_embedding_ctx_length=False,
)

# 连接本地 Chroma 向量库
vector_store = Chroma(
    collection_name="smartvillages",
    embedding_function=embedding,
    persist_directory="./chroma_db",
)

# 公告单独使用一个集合，避免把项目技术说明和村民公告混在一起。
announcement_vector_store = Chroma(
    collection_name="smartvillages_announcements",
    embedding_function=embedding,
    persist_directory="./chroma_db",
)

ANNOUNCEMENT_DISTANCE_THRESHOLD = float(
    os.getenv("ANNOUNCEMENT_DISTANCE_THRESHOLD", "1.0")
)

def retrieve_documents(question: str, k: int = 2) -> list[tuple[Document, float]]:
    """
    根据问题检索相关文档。
    返回通过相似度过滤后的 (document, score) 列表。

    :param question:
    :param k:
    :return:
    """
    results = vector_store.similarity_search_with_score(question, k=k)

    if not results:
        return []
    return [(document, score) for document, score in results if score <= 1.2]


def retrieve_announcements(question: str, k: int = 3) -> list[tuple[Document, float]]:
    """从公告集合召回候选公告，公告当前状态由后端详情接口核验。"""
    results = announcement_vector_store.similarity_search_with_score(question, k=k)

    return [
        (document, score)
        for document, score in results
        if score <= ANNOUNCEMENT_DISTANCE_THRESHOLD
    ]
