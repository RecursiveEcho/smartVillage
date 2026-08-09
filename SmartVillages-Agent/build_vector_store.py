import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from embedding_test import vectors

# 读取项目根目录下 .env 中的 API Key 和 Base URL
load_dotenv()

api_key = os.getenv("DASHSCOPE_API_KEY")
base_url = os.getenv("DASHSCOPE_BASE_URL")

# 创建云端 Embedding 客户端
# 它负责把文本转换成向量
embeddings = OpenAIEmbeddings(
    model="text-embedding-v4",
    api_key=api_key,
    base_url=base_url,

    # 百炼是 OpenAI 兼容接口，关闭 LangChain 的本地长度检查
    check_embedding_ctx_length=False,
)

file_path = Path("knowledge/smartvillages.md")
# 读取 Markdown 文件内容
content = file_path.read_text(encoding="utf-8")

document = Document(
    page_content=content,
    metadata={"source": str(file_path)},
)

# 把长文档切分成多个较小的 Document
splitter = RecursiveCharacterTextSplitter(
    chunk_overlap=40,
    chunk_size=200,
    separators=["\n\n", "\n", "。", "，", ""]
)

chunks = splitter.split_documents([document])


# 创建本地持久化的 Chroma 向量库
# 数据会保存到项目目录下的 chroma_db 文件夹
vector_store = Chroma(
    collection_name="smartvillages",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)

# 为每个片段生成稳定 ID
# 稳定 ID 便于后续更新或删除，不要每次随机生成
ids = [f"smartvillages-chunk-{index}" for index in range(len(chunks),start=1)]

# 写入文档
# Chroma 会自动调用 embeddings，把每个 chunk 转成向量后保存
vector_store.add_documents(documents=chunks, ids=ids)

print(f"成功写入 {len(chunks)} 个文档片段")
print("向量库位置：./chroma_db")