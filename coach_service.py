from sqlalchemy.orm import Session

from schemas import CoachRequest, CoachResponse
from coach_context import build_training_context
from mock_coach import generate_mock_response

from openai import OpenAI

from coach_prompt import (
    COACH_INSTRUCTIONS,
    build_coach_input
)

from llm_client import call_llm

from typing import Literal

from knowledge_retriever import retrieve_relevant_knowledge
from knowledge_base import KNOWLEDGE_BASE

def generate_llm_response(
    client: OpenAI,
    model: str,
    question: str,
    context: dict,
) -> CoachResponse:

    knowledge=retrieve_relevant_knowledge(
        question=question,
        knowledge_base=KNOWLEDGE_BASE,
        top_k=2
    )

    prompt=build_coach_input(
        question=question,
        context=context,
        knowledge=knowledge
    )

    response=call_llm(
        client=client,
        model=model,
        prompt=prompt,
        instructions=COACH_INSTRUCTIONS
    )

    return CoachResponse(
        answer=response,
        change_percent=context["change_percent"],
        data_sufficient=context["data_sufficient"],
        source_workout_ids=context["source_workout_ids"]
    )

def generate_coach_response(
    session: Session,
    user_id: int,
    request: CoachRequest,
    *,
    mode: Literal["mock", "llm"] = "mock",
    client: OpenAI | None = None,
    model: str | None = None
) -> CoachResponse:

    # 1. 驗證所有模式
    if mode not in ("mock", "llm"):
        raise ValueError("模式只能是mock或llm")

    # 2. 只驗證 LLM 模式需要的參數
    if mode == "llm":

        if client is None:
            raise ValueError("必須提供client")

        if model is None or not model.strip():
            raise ValueError("模型不能為空白")

    # 3. 執行兩種模式共同需要的功能
    context = build_training_context(
        session=session,
        user_id=user_id,
        exercise=request.exercise,
        training_date=request.training_date,
        compare_date=request.compare_date
    )

    # 4. Mock 模式
    if mode == "mock":
        return generate_mock_response(context)

    # 5. LLM 模式
    return generate_llm_response(
        client=client,
        model=model,
        question=request.question,
        context=context
    )
