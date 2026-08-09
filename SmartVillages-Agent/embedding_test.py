import os

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

# 把 .env 文件中的 DASHSCOPE_API_KEY、DASHSCOPE_BASE_URL 加载到环境变量
load_dotenv(verbose=True)

# 创建“文本转向量”的客户端
# model: 百炼的向量模型名
# api_key: 认证用的 API Key
# base_url: 百炼 OpenAI 兼容接口的基础地址
embeddings = OpenAIEmbeddings(
    model="text-embedding-v4",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    # 当使用 OpenAI 兼容但非官方的提供商（例如阿里/百炼/其他代理）时，
    # LangChain 默认会把文本先用 tiktoken 编码为 token id 列表再发送，这些
    # 服务通常只接受原始文本；将 check_embedding_ctx_length=False 可以绕过
    # tokenization，直接把原始字符串发送到远端，避免出现
    # "Field required: input.contents" 类型的错误。
    check_embedding_ctx_length=False,
)

# 准备两段要做向量化的文本
texts = [
    "SmartVillages 使用 Redis 对热门详情和分页列表做缓存。",
    "SmartVillages 使用 RabbitMQ 异步处理媒体绑定失败消息。",
]

# 批量把文本列表转成向量列表
vectors = embeddings.embed_documents(texts)

# len(vectors): 返回生成了多少条向量
print(f"文本数量：{len(vectors)}")

# vectors[0]: 第一条文本对应的完整向量
# len(vectors[0]): 第一条向量有多少维
print(f"第一条向量维度：{len(vectors[0])}")

# vectors[0][:5]: 取第一条向量的前 5 个数字，只是为了展示
print(vectors[0][:5])