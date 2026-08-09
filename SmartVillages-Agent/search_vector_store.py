import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

load_dotenv(verbose=True)

embeddings = OpenAIEmbeddings(
    model="text-embedding-v4",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    check_embedding_ctx_length=False,
)

# 连接之前已经创建好的本地 Chroma 向量库
# collection_name 必须和入库时保持一致
# persist_directory 必须指向同一个目录
vector_store = Chroma(
    collection_name="smartvillages",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)

# 用户真正提出的问题
query = "SmartVillages 项目如何实现登录限流？"

# similarity_search 内部会：
# 1. 把 query 转成向量
# 2. 到 Chroma 中查找最相似的文本片段
# 3. 返回 Document 对象列表
# k=2 表示最多返回最相似的 2 个片段
results = vector_store.similarity_search(
    query,
    k=2,
)

# 依次打印检索结果
# enumerate(..., start=1) 让展示序号从 1 开始，更符合人的阅读习惯
for index, document in enumerate(results, start=1):
    print(f"\n--- 检索结果 {index} ---")

    # Document.page_content 是匹配到的正文
    print(document.page_content)

    # Document.metadata 是该正文的来源信息
    print(f"来源：{document.metadata}")