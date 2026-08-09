from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 用面向对象方式处理文件路径；
file_path = Path("knowledge/smartvillages.md")
# 读取 Markdown 文件内容；
content = file_path.read_text(encoding="utf-8")

# 后面切分、向量化和检索的统一数据结构。
document = Document(
    # 文档正文；
    page_content=content,
    # 来源、文件名、页码等附加信息；
    metadata={"source": str(file_path)},
)

print(document.page_content)
print(document.metadata)

# 用于切分文档内容
splitter = RecursiveCharacterTextSplitter(
    # 每个片段大约最多 200 个字符；
    chunk_size=200,
    # chunk_overlap=40：相邻片段重叠 40 个字符；
    chunk_overlap=40,
    # separators：切分文本时的优先分隔符列表，按顺序尝试；
    separators=["\n\n", "\n", "。", "，", ""],
)

chunks = splitter.split_documents([document])

print(f"切分后的片段数量：{len(chunks)}")

# 遍历切分后的片段
for i, chunk in enumerate(chunks, start=1):
    print(f"片段 {i}: {chunk.page_content}")
    print(chunk.metadata)