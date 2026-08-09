from pydantic import BaseModel, Field
from langchain_deepseek import ChatDeepSeek
from dotenv import load_dotenv

load_dotenv()


class ProjectAnswer(BaseModel):
    summary: str = Field(description="对问题的简短回答")
    confidence: float = Field(description="对回答准确性的信心，范围是0到1")


mml_deepSeek_chat = ChatDeepSeek(
    model="deepseek-chat",
)

struct_model = mml_deepSeek_chat.with_structured_output(ProjectAnswer)

result = struct_model.invoke("SmartVillages 项目使用 Redis 解决了什么问题？")

print(result)
print(result.summary)
print(result.confidence)
