import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_deepseek import ChatDeepSeek
from langchain_openai import OpenAIEmbeddings

load_dotenv(verbose=True)

# 读取 .env 中的配置
llm_api_key = os.getenv("DEEPSEEK_API_KEY")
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

# 创建聊天模型客户端
llm_deepSeek = ChatDeepSeek(
    model="deepseek-chat",
    api_key=llm_api_key,
)

def answer_question(question: str):
    """
    回答用户问题
    :param question: 用户问题
    :return: 答案文本和来源列表
    """

    # 1. 先去向量库检索最相关的文档片段
    results = vector_store.similarity_search_with_score(question, k=2)

    # 2. 如果没检索到内容，直接返回提示，不让模型乱编
    if not results:
        return "知识库中没有找到相关资料。", []
    if results[0][1]>1.2:
        return "知识库中没有找到足够相关的资料。", []
    # 3. 把检索到的正文拼成参考上下文
    documents = vector_store.similarity_search(question, k=2)

    content = "\n\n".join(document.page_content for document in documents)

    # 4. 构造发给大模型的消息列表
    messages = [
        SystemMessage(
            content="你是 SmartVillages 的知识库助手，回答问题时只能参考提供的资料，不要编造。"
        ),
        HumanMessage(
            content=f"请根据以下内容回答问题：\n{content}\n\n用户问题：{question}"
        ),
    ]

    # 5. 调用大模型生成答案
    answer = llm_deepSeek.invoke(messages)

    # 6. 收集来源，去重
    sources = []

    for document in documents:
        source = document.metadata.get("source", "来源未知")
        if source not in sources:
            sources.append(source)

    # 7. 返回纯文本答案和来源列表
    return answer.content, sources