from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from tool_calling_demo import run_agent

# 创建 FastAPI 应用。
app = FastAPI(
    title="SmartVillages RAG API",
    version="0.1.0",
)
session_history: dict[str, list[tuple[str, str]]] = {}

# 请求 DTO：对应用户发送的 JSON。
class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None

# 响应 VO：answer 是回答，sources 用于告诉调用方资料来自哪里。
class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    session_id: str | None = None

@app.get("/health")
def health():
    """判断服务是否正常启动"""
    return {"status": "ok"}

@app.post("/ai/chat",response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    完整 RAG 链路：
    用户问题 -> 模型调用公告工具 -> 向量召回 -> 后端核验 -> 返回答案和来源。
    """
    question = request.message.strip()
    if not question:
        raise HTTPException(status_code=422, detail="message 不能为空")

    history = session_history.setdefault(request.session_id, []) if request.session_id else []
    answer, sources,_ = run_agent(question, history=history.copy())
    if request.session_id:
        history.append((question, answer))
        del history[:-6]
    return ChatResponse(answer=answer, sources=sources, session_id=request.session_id)

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
