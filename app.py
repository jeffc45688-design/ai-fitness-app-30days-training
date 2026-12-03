from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db

from schemas import WorkoutCreate, WorkoutResponse

from service import (
    add_training_set,
    get_training_sets,
)

app = FastAPI(title="Fitness AI Coach")

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post(
    "/users/{user_id}/workouts",
    response_model=WorkoutResponse,
    status_code=201
)
def create_training_set(
    user_id: int,
    payload:WorkoutCreate,
    session: Session = Depends(get_db)
):
    pay_dict=payload.model_dump()

    try:
        result=add_training_set(**pay_dict, session=session, user_id=user_id)

    except ValueError as exc:
        raise HTTPException(
            status_code= 400,
            detail=str(exc)
        )

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="訓練紀錄與資料庫約束衝突"
        )

    return result

@app.get(
    "/users/{user_id}/workouts",
    response_model=list[WorkoutResponse],
    status_code=200
)
def read_training_set(
    user_id: int,
    training_date: str,
    exercise: str,
    session: Session = Depends(get_db)
):
    try:
        results=get_training_sets(
            session=session,
            user_id=user_id,
            training_date=training_date,
            exercise=exercise
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    return results
