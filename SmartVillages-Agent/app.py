from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from rag_service import answer_question

# 创建 FastAPI 应用。
app = FastAPI(
    title="SmartVillages RAG API",
    version="0.1.0",
)

# 请求 DTO：对应用户发送的 JSON。
class ChatRequest(BaseModel):
    message: str

# 响应 VO：answer 是回答，sources 用于告诉调用方资料来自哪里。
class ChatResponse(BaseModel):
    answer: str
    sources: list[str]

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
    if not request:
      return ChatResponse("请求体不为空", source=[])
    question = request.message.strip()
    if not question:
        raise HTTPException(status_code=422, detail="message 不能为空")

    answer, sources = answer_question(question)
    return ChatResponse(answer=answer, sources=sources)
