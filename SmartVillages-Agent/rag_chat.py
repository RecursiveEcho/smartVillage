import os

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_deepseek import ChatDeepSeek
from langchain_openai import OpenAIEmbeddings


load_dotenv(verbose=True)

embedding = OpenAIEmbeddings(
    model="text-embedding-v4",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    check_embedding_ctx_length=False,
)

embedding_store = Chroma(
    collection_name="smartvillages",
    embedding_function=embedding,
    persist_directory="./chroma_db"
)

question = "smartVillages的Redis限流怎么实现的"

contents = embedding_store.similarity_search(question, k=2)

content ="\n\n".join([c.page_content for c in contents])
message =[
    SystemMessage(
        content="你是一个智能问答助手，下面是一些关于 SmartVillages 项目的知识片段，请根据这些内容回答用户的问题。",
    ),
    HumanMessage(
        content=f"参考信息{content}"
                f"问题[{question}]",
    )
]

llm_deepSeek = ChatDeepSeek(model="deepseek-chat")

llm_deepSeek.invoke(message).pretty_print()