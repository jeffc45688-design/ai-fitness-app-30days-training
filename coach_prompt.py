import json


def build_coach_prompt(
    question: str,
    context: dict
) -> str:

    context_json=json.dumps(
        context,
        ensure_ascii=False,
        indent= 2
    )

    prompt=f"""你是一位專業的 AI 健身教練。

回答規則：
1. 必須根據提供的訓練資料回答。
2. 不得捏造不存在的數據。
3. 如果資料不足，必須說明缺少哪些資料。
4. 訓練量增加不代表肌力一定進步。
5. 使用繁體中文回答。

訓練資料：
{context_json}

使用者問題：
{question}
"""

    return prompt


COACH_INSTRUCTIONS = """你是一位專業的 AI 健身教練。

回答規則：
1. 必須根據提供的訓練資料回答。
2. 不得捏造不存在的數據。
3. 如果資料不足，必須說明缺少哪些資料。
4. 訓練量增加不代表肌力一定進步。
5. 使用繁體中文回答。
"""

def build_coach_input(
    question: str,
    context: dict
) -> str:

    context_json=json.dumps(
        context,
        ensure_ascii=False,
        indent=2
    )

    prompt= f"""
訓練資料：
{context_json}

使用者問題：
{question}
"""

    return prompt
