import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import User, Workout
from repository import (
    create_user,
    create_workout,
    delete_workout,
    get_workouts,
    require_workout,
    update_workout,
)


def test_create_user(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")

        assert isinstance(user, User)
        assert user.name == "小明"
        assert user.user_id is not None

        user_id = user.user_id

        session.commit()

    with Session(db_engine) as session:
        result = session.scalars(select(User).where(User.user_id == user_id)).one()

        assert result.user_id == user_id
        assert result.name == "小明"


def test_create_workout(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")

        user_id = user.user_id

        workout = create_workout(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=92.5,
            reps=8,
            training_date="2026-11-29",
            created_at="2026-11-29T18:00:00",
        )

        expected_workout_id = workout.workout_id

        assert workout.workout_id is not None
        assert isinstance(workout, Workout)
        assert workout.user_id == user_id
        assert workout.exercise == "bench_press"
        assert workout.set_number == 1
        assert workout.weight_kg == 92.5
        assert workout.reps == 8
        assert workout.training_date == "2026-11-29"
        assert workout.created_at == "2026-11-29T18:00:00"

        session.commit()

    with Session(db_engine) as session:
        workout_id = session.scalars(
            select(Workout.workout_id).where(
                Workout.user_id == user_id,
                Workout.exercise == "bench_press",
                Workout.set_number == 1,
                Workout.weight_kg == 92.5,
                Workout.reps == 8,
                Workout.training_date == "2026-11-29",
                Workout.created_at == "2026-11-29T18:00:00",
            )
        ).one()

        assert expected_workout_id == workout_id


def test_get_workouts_filters_and_orders(db_engine):

    with Session(db_engine) as session:
        user_a = create_user(session=session, name="小明")
        user_b = create_user(session=session, name="小華")

        user_a_id = user_a.user_id
        user_b_id = user_b.user_id

        create_workout(
            session,
            user_a_id,
            "bench_press",
            2,
            85,
            10,
            "2026-11-29",
            "2026-11-29T18:00:00",
        )
        create_workout(
            session,
            user_a_id,
            "bench_press",
            1,
            90,
            10,
            "2026-11-29",
            "2026-11-29T18:10:00",
        )
        create_workout(
            session, user_a_id, "squat", 1, 100, 10, "2026-11-29", "2026-11-29T18:20:00"
        )
        create_workout(
            session,
            user_a_id,
            "bench_press",
            1,
            80,
            10,
            "2026-11-28",
            "2026-11-29T18:30:00",
        )
        create_workout(
            session,
            user_b_id,
            "bench_press",
            1,
            60,
            10,
            "2026-11-29",
            "2026-11-29T18:40:00",
        )

        session.commit()

        result = get_workouts(
            session=session,
            user_id=user_a_id,
            training_date="2026-11-29",
            exercise="bench_press",
        )

        assert isinstance(result, list)
        assert all(isinstance(row, Workout) for row in result)
        assert [row.set_number for row in result] == [1, 2]
        assert [row.weight_kg for row in result] == [90.0, 85.0]
        for row in result:
            assert row.user_id == user_a_id
            assert row.training_date == "2026-11-29"
            assert row.exercise == "bench_press"


def test_get_workouts_empty(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")

        session.commit()

        user_id = user.user_id

        result = get_workouts(
            session=session,
            user_id=user_id,
            training_date="2026-11-29",
            exercise="bench_press",
        )

    assert result == []


def test_update_workout(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        workout = create_workout(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-29",
            created_at="2026-11-29T18:00:00",
        )
        workout_id = workout.workout_id

        assert workout.weight_kg == 90.0
        assert workout.reps == 8

        session.commit()

        new_workout = update_workout(
            session=session,
            user_id=user_id,
            workout_id=workout_id,
            weight_kg=100.0,
            reps=5,
        )

        assert isinstance(new_workout, Workout)
        assert new_workout.weight_kg == 100.0
        assert new_workout.reps == 5
        assert new_workout.user_id == user_id
        assert new_workout.exercise == "bench_press"
        assert new_workout.set_number == 1
        assert new_workout.training_date == "2026-11-29"
        assert new_workout.created_at == "2026-11-29T18:00:00"
        assert new_workout.workout_id == workout_id

        session.commit()

    with Session(db_engine) as session:
        result = session.scalars(select(Workout)).one()

        assert result.workout_id == workout_id
        assert result.user_id == user_id
        assert result.exercise == "bench_press"
        assert result.set_number == 1
        assert result.weight_kg == 100.0
        assert result.reps == 5
        assert result.training_date == "2026-11-29"
        assert result.created_at == "2026-11-29T18:00:00"


def test_delete_workout(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        workout = create_workout(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-29",
            created_at="2026-11-29T18:00:00",
        )
        workout_id_1 = workout.workout_id

        create_workout(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=2,
            weight_kg=85.0,
            reps=10,
            training_date="2026-11-29",
            created_at="2026-11-29T18:15:00",
        )

        session.commit()

        result = delete_workout(
            session=session, user_id=user_id, workout_id=workout_id_1
        )

        assert result is None

        session.commit()

    with Session(db_engine) as session:
        result = session.scalars(select(Workout)).all()

        assert len(result) == 1
        assert result[0].user_id == user_id
        assert result[0].exercise == "bench_press"
        assert result[0].set_number == 2
        assert result[0].weight_kg == 85.0
        assert result[0].reps == 10
        assert result[0].training_date == "2026-11-29"
        assert result[0].created_at == "2026-11-29T18:15:00"


def test_workout_not_found(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            require_workout(session=session, user_id=user_id, workout_id=999)

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            update_workout(
                session=session, user_id=user_id, workout_id=999, weight_kg=90, reps=10
            )

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            delete_workout(session=session, user_id=user_id, workout_id=999)


def test_update_other_user_workout(db_engine):

    with Session(db_engine) as session:
        user_a = create_user(session=session, name="小明")
        user_b = create_user(session=session, name="小華")

        user_id_a = user_a.user_id
        user_id_b = user_b.user_id

        workout_b = create_workout(
            session=session,
            user_id=user_id_b,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-29",
            created_at="2026-11-29T18:00:00",
        )

        workout_id_b = workout_b.workout_id

        session.commit()

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            update_workout(
                session=session,
                user_id=user_id_a,
                workout_id=workout_id_b,
                weight_kg=85.0,
                reps=10,
            )

        session.commit()

    with Session(db_engine) as session:
        result = session.scalars(select(Workout)).one()

        assert result.workout_id == workout_id_b
        assert result.user_id == user_id_b
        assert result.exercise == "bench_press"
        assert result.set_number == 1
        assert result.weight_kg == 90.0
        assert result.reps == 8
        assert result.training_date == "2026-11-29"
        assert result.created_at == "2026-11-29T18:00:00"


def test_delete_other_user_workout(db_engine):

    with Session(db_engine) as session:
        user_a = create_user(session=session, name="小明")
        user_b = create_user(session=session, name="小華")

        user_id_a = user_a.user_id
        user_id_b = user_b.user_id

        workout_b = create_workout(
            session=session,
            user_id=user_id_b,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-29",
            created_at="2026-11-29T18:00:00",
        )

        workout_id_b = workout_b.workout_id

        session.commit()

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            delete_workout(session=session, user_id=user_id_a, workout_id=workout_id_b)

        session.commit()

    with Session(db_engine) as session:
        result = session.scalars(select(Workout)).one()  # 查無資料就會拋出例外

        assert result.workout_id == workout_id_b
        assert result.user_id == user_id_b
        assert result.exercise == "bench_press"
        assert result.set_number == 1
        assert result.weight_kg == 90.0
        assert result.reps == 8
        assert result.training_date == "2026-11-29"
        assert result.created_at == "2026-11-29T18:00:00"


def test_repository_rollback(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        workout = create_workout(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-11-29",
            created_at="2026-11-29T18:00:00",
        )

        workout_id = workout.workout_id

        assert user.name == "小明"
        assert user_id is not None
        assert workout_id is not None
        assert isinstance(user, User)
        assert isinstance(workout, Workout)
        assert workout.user_id == user_id
        assert workout.exercise == "bench_press"
        assert workout.set_number == 1
        assert workout.weight_kg == 90.0
        assert workout.reps == 8
        assert workout.training_date == "2026-11-29"
        assert workout.created_at == "2026-11-29T18:00:00"
        assert session.scalars(select(User.user_id)).all() == [user_id]

        assert session.scalars(select(Workout.workout_id)).all() == [workout_id]

        session.rollback()

    with Session(db_engine) as session:
        assert session.scalars(select(User)).all() == []
        assert session.scalars(select(Workout)).all() == []
