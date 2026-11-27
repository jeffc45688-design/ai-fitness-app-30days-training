import pytest

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import Base, enable_foreign_keys
from models import User, Workout

@pytest.fixture
def db_engine(tmp_path):
    engine=create_engine(
        f"sqlite:///{tmp_path / 'text.db'}"
    )

    event.listen(
        engine,
        "connect",
        enable_foreign_keys
    )

    Base.metadata.create_all(engine)

    try:
        yield engine

    finally:
        engine.dispose()

def test_create_valid_workout(db_engine):

    with Session(db_engine) as session:
        user=User(name= "小明")

        session.add(user)
        session.flush()

        user_id=user.user_id

        workout=Workout(
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-17",
            created_at="2026-11-17T18:00:00"
        )
        session.add(workout)
        session.commit()

        workouts=session.scalars(
            select(Workout)
        ).all()

        assert len(workouts) == 1
        assert workouts[0].user_id == user_id
        assert workouts[0].exercise == "bench_press"
        assert workouts[0].set_number == 1
        assert workouts[0].weight_kg == 90.0
        assert workouts[0].reps == 8
        assert workouts[0].training_date == "2026-11-17"
        assert workouts[0].created_at == "2026-11-17T18:00:00"

def test_invalid_user_id(db_engine):

    with Session(db_engine) as session:

        user_id=999

        workout=Workout(
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-17",
            created_at="2026-11-17T18:00:00"
        )

        session.add(workout)

        with pytest.raises(IntegrityError):
            session.commit()

        session.rollback()

        workouts=session.scalars(select(Workout)).all()

        assert workouts == []


@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("weight_kg", 0),
        ("weight_kg", 251),
        ("reps", 8.5),
        ("reps", 100),
        ("set_number", 1.5),
        ("set_number", 0)
    ]
)
def test_invalid_workout_constraint(
    db_engine,
    field,
    invalid_value
):

    with Session(db_engine) as session:
        user=User(name= "小明")

        session.add(user)
        session.commit()

        user_id=user.user_id

        data={
            "user_id":user_id,
            "exercise":"bench_press",
            "set_number":1,
            "weight_kg":90.0,
            "reps":8,
            "training_date":"2026-11-17",
            "created_at":"2026-11-17T18:00:00"
        }

        data[field]=invalid_value

        workout=Workout(**data)

        session.add(workout)

        with pytest.raises(
            IntegrityError,
            match="CHECK constraint failed"
        ):
            session.commit()

        session.rollback()

        result=session.scalars(select(Workout)).all()
        result_user=session.scalars(select(User)).all()

        assert result == []
        assert len(result_user) == 1
        assert result_user[0].user_id == user_id
        assert result_user[0].name == "小明"

def test_duplicate_workout(db_engine):

     with Session(db_engine) as session:
        user=User(name= "小明")

        session.add(user)
        session.commit()

        user_id=user.user_id

        workout_a=Workout(
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-17",
            created_at="2026-11-17T18:00:00"
        )
        session.add(workout_a)
        session.commit()

        workout_b=Workout(
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=100.0,
            reps=5,
            training_date="2026-11-17",
            created_at="2026-11-17T18:00:00"
        )
        session.add(workout_b)
        with pytest.raises(IntegrityError,match="UNIQUE constraint failed"):
            session.commit()

        session.rollback()

        result=session.scalars(select(Workout)).all()

        assert len(result) == 1
        assert result[0].user_id == user_id
        assert result[0].exercise == "bench_press"
        assert result[0].set_number == 1
        assert result[0].weight_kg == 90.0
        assert result[0].reps == 8
        assert result[0].training_date == "2026-11-17"
        assert result[0].created_at == "2026-11-17T18:00:00"

def test_delete_user_cascade(db_engine):

    with Session(db_engine) as session:
        user_a=User(name="小明")
        user_b=User(name="小華")

        session.add_all([user_a,user_b])
        session.flush()

        user_a_id=user_a.user_id
        user_b_id=user_b.user_id

        workout_a=Workout(
            user_id=user_a_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-17",
            created_at="2026-11-17T18:00:00"
        )
        workout_b=Workout(
            user_id=user_b_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=85.0,
            reps=10,
            training_date="2026-11-18",
            created_at="2026-11-17T19:00:00"
        )
        session.add_all([workout_a,workout_b])
        session.commit()

        result_a=session.scalars(select(Workout)).all()

        assert len(result_a) == 2

        session.delete(user_a)
        session.commit()

        result_b=session.scalars(select(Workout)).all()

        assert len(result_b) == 1
        assert result_b[0].user_id == user_b_id
        assert result_b[0].exercise == "bench_press"
        assert result_b[0].set_number == 1
        assert result_b[0].weight_kg == 85.0
        assert result_b[0].reps == 10
        assert result_b[0].training_date == "2026-11-18"
        assert result_b[0].created_at == "2026-11-17T19:00:00"

        result_user=session.scalars(select(User)).all()

        assert len(result_user) == 1
        assert result_user[0].name == "小華"

def test_workout_persistence(db_engine):

    with Session(db_engine) as session:
        user=User(name= "小明")

        session.add(user)
        session.flush()

        user_id=user.user_id

        workout=Workout(
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=250.0,
            reps=8,
            training_date="2026-11-17",
            created_at="2026-11-17T18:00:00"
        )
        session.add(workout)
        session.commit()

    db_engine.dispose()

    new_engine=create_engine(db_engine.url)

    event.listen(
        new_engine,
        "connect",
        enable_foreign_keys
    )

    try:
        with Session(new_engine) as session:

            result_wo = session.scalars(
                select(Workout)
            ).all()

            result_user = session.scalars(
                select(User)
            ).all()

            assert len(result_user) == 1
            assert result_user[0].user_id == user_id
            assert result_user[0].name == "小明"

            assert len(result_wo) == 1
            assert result_wo[0].user_id == user_id
            assert result_wo[0].exercise == "bench_press"
            assert result_wo[0].set_number == 1
            assert result_wo[0].weight_kg == 250.0
            assert result_wo[0].reps == 8
            assert result_wo[0].training_date == "2026-11-17"
            assert result_wo[0].created_at == "2026-11-17T18:00:00"

    finally:
        new_engine.dispose()
