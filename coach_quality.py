from typing import Literal

from openai import OpenAI
from sqlalchemy.orm import Session

from schemas import CoachRequest
from coach_service import generate_coach_response
from coach_evaluation import evaluate_answer_case


def evaluate_coach_response_case(
    session: Session,
    user_id: int,
    request: CoachRequest,
    expected_context: dict,
    required_phrases: list[str],
    forbidden_phrases: list[str],
    *,
    mode: Literal["mock", "llm"] = "mock",
    client: OpenAI | None = None,
    model: str | None = None,
) -> dict:

    response=generate_coach_response(
        session=session,
        user_id=user_id,
        request=request,
        mode=mode,
        client=client,
        model=model
    )

    report=evaluate_answer_case(
        response=response,
        context=expected_context,
        required_phrases=required_phrases,
        forbidden_phrases=forbidden_phrases
    )

    return {
        "response":response.model_dump(),
        **report
    }
