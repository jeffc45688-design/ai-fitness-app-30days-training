from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from fitness_day1 import validate_workout

from repository import (
    create_workout,
    get_workouts,
    update_workout,
    delete_workout,
)

from models import Workout, User

from repository import get_user_by_id

def validate_exercise(exercise: str) -> None:

    if not isinstance(exercise, str) or not exercise.strip():
        raise ValueError("動作不能空白")

def validate_set_number(set_number: int) -> None:

    if type(set_number) is not int or set_number <= 0 :
        raise ValueError("組數需為大於0的整數")

def validate_training_date(
    training_date: str
) -> None:

    if not isinstance(training_date, str) or not training_date.strip():
        raise ValueError("日期不能空白")

    result=date.fromisoformat(training_date)

    if result.isoformat() != training_date:
        raise ValueError("輸入格式錯誤")

def workout_to_dict(
    workout: Workout
) -> dict[str, int | float | str]:

    workout_dict={
        "workout_id": workout.workout_id,
        "user_id": workout.user_id,
        "exercise": workout.exercise,
        "set_number": workout.set_number,
        "weight_kg": workout.weight_kg,
        "reps": workout.reps,
        "training_date": workout.training_date,
        "created_at": workout.created_at
    }

    return workout_dict


def add_training_set(
    session: Session,
    user_id: int,
    exercise: str,
    set_number: int,
    weight_kg: int | float,
    reps: int,
    training_date: str
) -> dict[str, int | float | str]:

    try:
        validate_workout(weight_kg=weight_kg, reps=reps)
        validate_exercise(exercise=exercise)
        validate_set_number(set_number=set_number)
        validate_training_date(training_date=training_date)

        created_at=datetime.now(timezone.utc).isoformat(timespec="seconds")

        workout=create_workout(
            session=session,
            user_id=user_id,
            exercise=exercise,
            set_number=set_number,
            weight_kg=weight_kg,
            reps=reps,
            training_date=training_date,
            created_at=created_at
        )

        workout_dict=workout_to_dict(workout)

        session.commit()

        return workout_dict

    except Exception:
        session.rollback()
        raise

def update_training_set(
    session: Session,
    user_id: int,
    workout_id: int,
    weight_kg: int | float,
    reps: int
) -> dict[str, int | float | str]:

    try:
        validate_workout(weight_kg=weight_kg, reps=reps)

        workout=update_workout(
            session=session,
            user_id=user_id,
            workout_id=workout_id,
            weight_kg=weight_kg,
            reps=reps
        )

        workout_dict=workout_to_dict(workout)

        session.commit()

        return workout_dict

    except Exception:
        session.rollback()
        raise

def delete_training_set(
    session: Session,
    user_id: int,
    workout_id: int
) -> None:

    try:
        delete_workout(
            session=session,
            user_id=user_id,
            workout_id=workout_id
        )

        session.commit()

    except Exception:
        session.rollback()
        raise

def get_training_sets(
    session: Session,
    user_id: int,
    training_date: str,
    exercise: str
) -> list[dict[str, int | float | str]]:

    validate_training_date(training_date)
    validate_exercise(exercise)

    workouts=get_workouts(
        session=session,
        user_id=user_id,
        training_date=training_date,
        exercise=exercise
    )

    workout_list=[workout_to_dict(workout) for workout in workouts]

    return workout_list



def get_training_volume(
    session: Session,
    user_id: int,
    training_date: str,
    exercise: str
) -> float:


    workout_list=get_training_sets(
        session=session,
        user_id=user_id,
        training_date=training_date,
        exercise=exercise
    )
    if not workout_list:
        raise ValueError("找不到訓練紀錄")

    total_volume =sum((item["weight_kg"] * item["reps"] for item in workout_list), 0.0)

    return total_volume


def compare_training_volume(
    session: Session,
    user_id: int,
    before_date: str,
    after_date: str,
    exercise: str
) -> dict[str, int | float | str]:

    before_volume=get_training_volume(
        session=session,
        user_id=user_id,
        training_date=before_date,
        exercise=exercise
    )

    after_volume=get_training_volume(
        session=session,
        user_id=user_id,
        training_date=after_date,
        exercise=exercise
    )

    change_kg=after_volume - before_volume

    def trend(change_kg : int | float) -> str:
        if change_kg > 0 :
            return "increase"

        elif change_kg < 0 :
            return "decrease"

        else:
            return "same"

    return {
        "exercise": exercise,
        "before_date": before_date,
        "after_date": after_date,
        "before_volume": before_volume,
        "after_volume": after_volume,
        "change": change_kg,
        "change_percent": round((change_kg / before_volume)*100, 2),
        "trend": trend(change_kg)
    }

class UserNotFoundError(LookupError):
    pass

def require_user(
    session: Session,
    user_id: int
) -> User:

    user=get_user_by_id(
        session=session,
        user_id=user_id
    )

    if user is None:
        raise UserNotFoundError("使用者不存在")

    return user
