from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek

load_dotenv(verbose=True)

llm_deepSeek = ChatDeepSeek(
    model="deepseek-chat"
)

result = llm_deepSeek.invoke("介绍你下一你自己")
result.pretty_print()