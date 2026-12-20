def retrieve_relevant_knowledge(
    question: str, knowledge_base: list[dict], top_k: int = 2
) -> list[dict]:

    if not isinstance(question, str) or not question.strip():
        raise ValueError("問題不能為空白")

    if type(top_k) is not int or top_k <= 0:
        raise ValueError("top_k 必須為正整數")

    question = question.lower()

    hits = []
    for item in knowledge_base:
        score = 0
        # 集合set  data = {1, 2}   # 字典dict  data = {"a": 1}
        keywords = {keyword.lower() for keyword in item["keywords"]}

        for word in keywords:
            if word in question:
                score += 1

        if score > 0:
            hits.append(
                {
                    "chunk_id": item["chunk_id"],
                    "title": item["title"],
                    "text": item["text"],
                    "score": score,
                }
            )

    # lambda 參數: 回傳的結果 .lambda 是 Python 的匿名函式，也就是不需要另外取函式名稱的簡短函式。
    result = sorted(
        hits,
        key=lambda item: (-item["score"], item["chunk_id"]),  # 依照什麼排序
    )

    Top_K = result[:top_k]

    return Top_K
