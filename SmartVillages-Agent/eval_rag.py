from rag_service import vector_store

test_questions = [
    "SmartVillages 的 Redis 限流怎么实现的？",
    "SmartVillages 如何使用 RabbitMQ 处理媒体绑定失败？",
    "桂林明天的天气怎么样？",
]

for question in test_questions:
    print("\n====================")
    print(f"用户问题：{question}")

    results = vector_store.similarity_search_with_score(question, k=2)

    for index, (document, score) in enumerate(results,start=1):
        print(f"\n--- 命中结果 {index} ---")
        print(f"相似度分数：{score}")
        print(f"命中文档：{document.page_content}")
        print(f"来源：{document.metadata.get('source', '未知来源')}")