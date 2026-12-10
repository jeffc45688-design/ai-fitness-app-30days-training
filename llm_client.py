from openai import OpenAI


def call_llm(
    client: OpenAI,
    model: str,
    prompt: str,
    instructions: str | None = None
) -> str:

    if not model.strip():
        raise ValueError("模型不能為空白")

    if not prompt.strip():
        raise ValueError("提示詞不能為空白")

    if instructions is not None and not instructions.strip():
        raise ValueError("說明不能為空白")

    response=client.responses.create(
        model=model,
        input=prompt,
        max_output_tokens=500,
        store=False,
        instructions=instructions
    )
    if response.status != "completed":
        raise RuntimeError("模型未完成生成")

    response_text=response.output_text.strip()

    if not response_text:
        raise ValueError("模型回答不能為空白")

    return response_text
