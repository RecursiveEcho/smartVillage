from urllib.parse import urlparse

from tool_calling_demo import run_agent


EVAL_CASES = [
    {
        "name": "flood_notice",
        "question": "防汛隐患排查通知主要要求什么？",
        "expected_source_ids": {"1"},
        "should_abstain": False,
    },
    {
        "name": "road_lighting",
        "question": "村主干道太阳能路灯项目什么时候开工？",
        "expected_source_ids": {"2"},
        "should_abstain": False,
    },
    {
        "name": "village_finances",
        "question": "村集体收支公示了什么内容？",
        "expected_source_ids": {"3"},
        "should_abstain": False,
    },
    {
        "name": "unsupported_weather",
        "question": "桂林明天的天气怎么样？",
        "expected_source_ids": set(),
        "should_abstain": True,
    },
    {
        "name": "list_announcements",
        "question": "现在有哪些已发布公告？",
        "expected_source_ids": {"1", "2", "3"},
        "should_abstain": False,
    },
]


def extract_source_ids(sources: list[str]) -> set[str]:
    source_ids = set()

    for source in sources:
        path = urlparse(source).path.rstrip("/")
        source_ids.add(path.rsplit("/", 1)[-1])

    return source_ids


def collect_results() -> None:
    for case in EVAL_CASES:
        answer, sources, contexts = run_agent(case["question"])
        actual_source_ids = extract_source_ids(sources)

        context_texts = build_context_texts(contexts)

        print(f"\n[{case['name']}]")
        print(f"answer: {answer}")
        print(f"contexts: {context_texts}")
        print(f"expected source IDs: {sorted(case['expected_source_ids'])}")
        print(f"actual source IDs:   {sorted(actual_source_ids)}")
        print(f"should abstain:      {case['should_abstain']}")
        if len(actual_source_ids) ==0 or actual_source_ids == set():
            print(f"没有依据")
            continue
        precision = precisionTool(actual_source_ids,case['expected_source_ids'])
        print(f"precision: {precision}")

def precisionTool(actual_source_ids:list[str],expected_source_ids:list[str]) -> float:
    actual_source_ids_len = len(actual_source_ids)
    if actual_source_ids_len == 0:
        return 0.0
    expected_source_ids_len = len(expected_source_ids & actual_source_ids)
    return expected_source_ids_len/actual_source_ids_len

def faithfulness_score(claim_supports: list[bool]) -> float:
    if not claim_supports:
        return 0.0
    supported_claim_count = sum(claim_supports)
    return supported_claim_count / len(claim_supports)

def build_context_texts(contexts: list[str]) -> list[str]:
    return [
        (
            f"公告ID：{document['id']}\n"
            f"标题：{document['title']}\n"
            f"发布时间：{document['publish_time']}\n"
            f"状态：{document['status']}\n"
            f"正文：{document['content']}"
        )
        for document in contexts
    ]

if __name__ == "__main__":
    collect_results()
