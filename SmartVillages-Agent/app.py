import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from langchain_chroma import Chroma
from langchain_deepseek import ChatDeepSeek
from langchain_openai import OpenAIEmbeddings
from pydantic import BaseModel
from langchain.messages import SystemMessage, HumanMessage

app = FastAPI()
load_dotenv(verbose=True)

def require_env(name:str) -> str:
    """
    读取必须存在的环境变量。
    缺少配置时，程序启动就报出明确错误，而不是等请求进来才认证失败。
    """

    value = os.getenv(name)

    if not value:
        print(f"缺少环境变量{name}，请在 .env 文件中配置。")

    return value
deepseek_api_key = require_env("DEEPSEEK_API_KEY")
dashScope_api_key=require_env("DASHSCOPE_API_KEY")
dashScope_base_url=require_env("DASHSCOPE_BASE_URL")


# 创建 Embedding 客户端：
# 负责把“知识片段”和“用户问题”转换成向量。
embedding = OpenAIEmbeddings(
        model="text-embedding-v4",
        api_key=dashScope_api_key,
        base_url=dashScope_base_url,
        check_embedding_ctx_length=False,
    )

# 连接已经持久化到本地的 Chroma 向量库。
# collection_name、persist_directory 必须与入库脚本保持一致。
vector_store = Chroma(
    collection_name="smartvillages",
    embedding_function=embedding,
    persist_directory="./chroma_db",
)

mll_deepSeek = ChatDeepSeek(
    model="deepseek-chat",
    api_key=deepseek_api_key,
)

# 创建 FastAPI 应用。
app = FastAPI(
    title="SmartVillages RAG ApI",
    version="0.1.0",
)

# 请求 DTO：对应用户发送的 JSON。
class ChatRequest(BaseModel):
    message: str

# 响应 VO：answer 是回答，sources 用于告诉调用方资料来自哪里。
class ChatResponse(BaseModel):
    answer: str
    source:list[str]

@app.get("/health")
def health():
    """判断服务是否正常启动"""
    return {"status": "ok"}

@app.post("/ai/chat",response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    完整 RAG 链路：
    用户问题 -> 向量检索 -> 拼接资料 -> 调用模型 -> 返回答案和来源。
    """

    question = request.message.strip()

    if not question:
        raise HTTPException(status_code=422, detail="message不能为空")

    try:
        # 1. 把问题转成向量，并返回最相似的两个 Document。
        documents = vector_store.similarity_search_with_score(question, k=2)

        # 2. 没有检索到资料时，不让模型凭空编造。
        if not documents:
          return ChatResponse(answer="抱歉，我没有找到相关资料，无法回答你的问题。", source=[])

        # 3. 取出每个 Document 的正文，拼接为提供给模型的参考资料。
        context = "\n\n".join(doc.page_content for doc, _ in documents)


        # 4. 去重收集来源文件，方便前端或调用方追溯答案依据。
        sources =[]

        for document, _ in documents:
            source = document.metadata.get("source", "未知来源")
            if  source not in sources:
                sources.append(source)


        # 5. SystemMessage 规定回答边界；
        #    HumanMessage 同时传入资料和真正的问题
        message =[
        SystemMessage(content="你是 SmartVillages 项目的知识库助手。"
                    "只能根据参考资料回答。"
                    "资料没有提到的信息，明确回答“不知道”，不要编造。"),
        HumanMessage(content=f"参考资料：\n{context}\n\n"
                     f"用户问题：{question}"),
       ]

        response = mll_deepSeek.invoke(message)

        return ChatResponse(answer=response.content, source=sources)
    except Exception as e:
        # 开发阶段终端仍能看到原始异常；
        # 对调用方只返回统一的网关错误，避免泄露 Key 或内部细节。
        raise HTTPException(
            status_code=502,
            detail="网关错误，知识库检索或模型调用失败。",
        ) from e
