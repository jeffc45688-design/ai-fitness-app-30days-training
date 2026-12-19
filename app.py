from fastapi import FastAPI, Depends, HTTPException

from fastapi import Response

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db

from schemas import WorkoutCreate, WorkoutResponse, WorkoutUpdate, CoachRequest, CoachResponse

from repository import WorkoutNotFoundError

from service import (
    add_training_set,
    get_training_sets,
    update_training_set,
    delete_training_set,
    require_user,
    UserNotFoundError
)

from coach_service import generate_coach_response

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

app = FastAPI(title="Fitness AI Coach")

def require_existing_user(
    user_id: int,
    session: Session = Depends(get_db)
) -> None:
    try:
        require_user(session=session, user_id=user_id)

    except UserNotFoundError as unf:
        raise HTTPException(
            status_code=404,
            detail=str(unf),
        )


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post(
    "/users/{user_id}/workouts",
    response_model=WorkoutResponse,
    status_code=201,
    dependencies= [Depends(require_existing_user)]
)
def create_training_set(
    user_id: int,
    payload:WorkoutCreate,
    session: Session = Depends(get_db),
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
    status_code=200,
    dependencies= [Depends(require_existing_user)]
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

@app.put(
    "/users/{user_id}/workouts/{workout_id}",
    response_model=WorkoutResponse,
    status_code=200,
    dependencies= [Depends(require_existing_user)]
)
def put_training_set(
    user_id: int,
    workout_id: int,
    data: WorkoutUpdate,
    session: Session = Depends(get_db)
):
    data_dict=data.model_dump()

    try:
        result=update_training_set(
            session=session,
            user_id=user_id,
            workout_id=workout_id,
            **data_dict
        )

    except WorkoutNotFoundError as p:
        raise HTTPException(
            status_code= 404,
            detail=str(p)
        )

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

@app.delete(
    "/users/{user_id}/workouts/{workout_id}",
    status_code=204,
    dependencies= [Depends(require_existing_user)]
)
def remove_training_sets(
    user_id: int,
    workout_id: int,
    session: Session = Depends(get_db)
):
    try:
        delete_training_set(
            session=session,
            user_id=user_id,
            workout_id=workout_id
        )

    except WorkoutNotFoundError as p:
        raise HTTPException(
            status_code=404,
            detail=str(p)
        )

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="訓練紀錄與資料庫約束衝突"
        )

    return Response(status_code=204)

@app.post(
    "/users/{user_id}/coach",
    response_model=CoachResponse,
    status_code=200,
    dependencies= [Depends(require_existing_user)]
)
def ask_coach(
    user_id: int,
    request: CoachRequest,
    session: Session = Depends(get_db),
):
    try:
        response=generate_coach_response(
            session=session,
            user_id=user_id,
            request=request,
            mode="mock",
        )

    except ValueError as v:
        raise HTTPException(
            status_code=400,
            detail=str(v)
        )

    return response

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:

    data=exc.errors() #list[dict]

    error_data=[
        {
        "type":item["type"],
        "loc":item["loc"],
        "msg": "輸入資料不符合規格"
        }
        for item in data
    ]

    return JSONResponse(
        status_code=422,
        content={
            "detail": error_data
        }
    )

@app.exception_handler(Exception)
async def unexpected_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:

    return JSONResponse(
        status_code= 500,
        content= {
            "detail": "伺服器內部錯誤"
        }
    )
