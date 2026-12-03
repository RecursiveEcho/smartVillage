import json
import os
import httpx
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI

from rag_service import retrieve_announcements

load_dotenv()

BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:8090").rstrip("/")

model = ChatOpenAI(
    model=os.getenv("MODEL_NAME", "gpt-5.4"),
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
    use_responses_api=True,
)


def message_text(content: object) -> str:
    """把 Responses API 的 content 块收成前端可用的纯字符串。"""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                text = block.get("text")
                if isinstance(text, str):
                    parts.append(text)
            else:
                text = getattr(block, "text", None)
                if isinstance(text, str):
                    parts.append(text)
        return "".join(parts).strip()
    return str(content)


def select_sources(answer: str, context: list[dict]) -> list[str]:
    """
    只保留回答里真正当作依据提到的公告来源。
    若回答明确表示没有依据，则不返回来源，避免挂上无关公告。
    """
    abstain_markers = (
        "没有找到依据",
        "没有找到关于",
        "暂时没有找到仍处于发布状态",
        "资料未提及",
        "无法从现有公告",
    )
    support_markers = (
        "公告只写明",
        "公告写明",
        "根据公告",
        "依据公告",
        "根据《",
    )
    is_abstain = any(marker in answer for marker in abstain_markers)
    has_support = any(marker in answer for marker in support_markers)
    if is_abstain and not has_support:
        return []

    sources: list[str] = []
    for document in context:
        doc_id = str(document.get("id", ""))
        title = str(document.get("title") or "")
        source = document.get("source")
        if not source:
            continue
        cited = (doc_id and doc_id in answer) or (title and title in answer)
        if cited and source not in sources:
            sources.append(source)
    return sources

execution_record = {
    "question": "防汛隐患排查通知主要要求什么？",
    "tool_calls": [],
    "tool_results": [],
    "final_answer": None,
}


def get_current_announcement(announcement_id: str) -> dict:
    response = httpx.get(
        f"{BACKEND_BASE_URL}/announcements/{announcement_id}",
        timeout=10,
    )
    response.raise_for_status()

    result = response.json()
    if result["code"] != 200:
        raise RuntimeError(result["message"])
    return result["data"]


@tool
def search_and_verify_announcements(question: str) -> str:
    """
    检索公告候选，并从后端核验公告当前仍然有效后返回证据。
    """
    results = retrieve_announcements(question)

    if not results:
        return json.dumps(
            {"found": False, "message": "没有找到相关公告"},
            ensure_ascii=False,
        )

    evidence = []

    for document, score in results:
        announcement_id = document.metadata["announcement_id"]
        try:
            announcement = get_current_announcement(announcement_id)
        except (httpx.HTTPError, RuntimeError, KeyError):
            continue
        if int(announcement.get("status", 0)) != 1:
            continue

        evidence.append({
            "id": announcement["id"],
            "title": announcement["title"],
            "content": announcement["content"],
            "publish_time": announcement.get("publishTime", ""),
            "status": announcement["status"],
            "source": f"{BACKEND_BASE_URL}/announcements/{announcement['id']}",
            "score": score,
        })

    return json.dumps(
        {"found": bool(evidence), "documents": evidence},
        ensure_ascii=False,
    )


def run_agent(
    question: str,
    history: list[tuple[str, str]] | None = None,
) -> tuple[str, list[str], list[dict]]:
    tool_model = model.bind_tools(
        [search_and_verify_announcements],
        tool_choice="required",
    )

    message = [
        SystemMessage(
            content=(
                "你是 SmartVillages 村民公告客服。"
                "只能用工具返回的公告回答。"
                "有依据时：点出依据（标题或公告 id），并说明公告已写明的内容。"
                "公告只覆盖一部分时：写出已写明的内容，并明确说未写明的部分未知。"
                "工具结果撑不住问题时：只说没有找到依据，禁止猜测，"
                "也不要列举无关公告的标题或 id。"
            )
        ),
        *[
            message
            for turn in (history or [])
            for message in (
                HumanMessage(content=turn[0]),
                # Previous answers are context only; the tool is called again
                # so every answer is based on currently verified data.
                SystemMessage(content=f"上一轮助手回答：{turn[1]}"),
            )
        ],
        HumanMessage(content=question),
    ]
    ai_message = tool_model.invoke(message)

    message.append(ai_message)

    context = []

    for tool_call in ai_message.tool_calls:

        tool_message = search_and_verify_announcements.invoke(tool_call)

        tool_result = json.loads(tool_message.content)

        documents = tool_result.get("documents", [])
        context.extend(documents)

        message.append(
            ToolMessage(
                content=tool_message.content,
                tool_call_id=tool_call["id"],
            )
        )

    if not context:
        return "暂时没有找到仍处于发布状态、且能支持该问题的公告。", [], []

    final_message = model.invoke(message)
    answer = message_text(getattr(final_message, "text", None) or final_message.content)
    sources = select_sources(answer, context)
    execution_record["final_answer"] = answer

    return answer, sources, context


if __name__ == "__main__":
    print(run_agent("最近有哪些村务公告？"))
