from sqlalchemy.orm import Session

from schemas import CoachRequest, CoachResponse
from coach_context import build_training_context
from mock_coach import generate_mock_response

def generate_coach_response(
    session: Session,
    user_id: int,
    request: CoachRequest
) -> CoachResponse:

    context=build_training_context(
        session=session,
        user_id=user_id,
        exercise=request.exercise,
        training_date=request.training_date,
        compare_date=request.compare_date
    )

    response=generate_mock_response(context)

    return response
