import axios from "axios";

const aiClient = axios.create({
  timeout: 30000,
});

export async function checkAiHealth() {
  const response = await aiClient.get("/ai-health", { timeout: 5000 });
  return response.data;
}

export async function askAiAssistant({ message, sessionId }) {
  try {
    const response = await aiClient.post("/ai/chat", {
      message,
      ...(sessionId ? { session_id: sessionId } : {}),
    });
    return response.data;
  } catch (err) {
    const detail = err?.response?.data?.detail;
    const msg =
      typeof detail === "string" && detail.trim()
        ? detail
        : err?.code === "ECONNABORTED"
          ? "AI 服务响应超时，请稍后再试"
          : err?.response?.status
            ? `AI 服务返回异常 (${err.response.status})`
            : "无法连接 AI 公告问答服务，请确认本地 FastAPI 服务已启动";
    const wrapped = new Error(msg);
    wrapped.cause = err;
    throw wrapped;
  }
}

export function extractAnnouncementId(sourceUrl) {
  if (!sourceUrl) return null;
  const match = String(sourceUrl).match(/\/announcements\/(\d+)(?:[/?#]|$)/);
  return match ? match[1] : null;
}
