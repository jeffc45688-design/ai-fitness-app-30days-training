from sqlalchemy import select
from sqlalchemy.orm import Session

from models import User, Workout

def create_user(
    session: Session,
    name: str
) -> User:

    user=User(name=name)
    session.add(user)
    session.flush()

    return  user

def create_workout(
    session: Session,
    user_id: int,
    exercise: str,
    set_number: int,
    weight_kg: int | float,
    reps: int,
    training_date: str,
    created_at: str
) -> Workout:

    workout=Workout(
        user_id=user_id,
        exercise=exercise,
        set_number=set_number,
        weight_kg=weight_kg,
        reps=reps,
        training_date=training_date,
        created_at=created_at
    )

    session.add(workout)
    session.flush()

    return workout

def get_workouts(
    session: Session,
    user_id: int,
    training_date: str,
    exercise: str
) -> list[Workout]:

    workouts=session.scalars(
        select(Workout).where(
            Workout.user_id == user_id,
            Workout.training_date == training_date,
            Workout.exercise == exercise
        ).order_by(Workout.set_number)
    ).all()  #沒查詢到會回傳空[]

    return workouts

def require_workout(
    session: Session,
    user_id: int,
    workout_id: int,
) -> Workout:

    workout=session.scalars(
        select(Workout).where(
            Workout.user_id == user_id,
            Workout.workout_id == workout_id
        )
    ).one_or_none()

    if workout is None:
        raise WorkoutNotFoundError("找不到訓練紀錄")

    return workout

def update_workout(
    session: Session,
    user_id: int,
    workout_id: int,
    weight_kg: int | float,
    reps: int
) -> Workout:

    workout=require_workout(session=session,user_id=user_id, workout_id=workout_id )

    workout.weight_kg = weight_kg
    workout.reps = reps

    session.flush()

    return workout

def delete_workout(
    session: Session,
    user_id: int,
    workout_id: int
) -> None:

    workout=require_workout(session=session,user_id=user_id, workout_id=workout_id )

    session.delete(workout)
    session.flush()

class WorkoutNotFoundError(ValueError):
    pass

def get_user_by_id(
    session: Session,
    user_id: int
) -> User | None:

    user=session.get(User, user_id)

    return user
