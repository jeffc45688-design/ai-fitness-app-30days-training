import pytest

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import User, Workout

from repository import create_user

from service import (
    add_training_set,
    update_training_set,
    delete_training_set,
    get_training_sets,
    get_training_volume,
    compare_training_volume,
)

def test_add_training_set(db_engine):

    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        result=add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=92.5,
            reps=8,
            training_date="2026-12-01"
        )

        assert isinstance(result, dict)
        assert result["workout_id"] is not None

        created_at = datetime.fromisoformat(result["created_at"])

        assert created_at.tzinfo == timezone.utc
        assert created_at.microsecond == 0

        assert result["user_id"] == user_id
        assert result["exercise"] == "bench_press"
        assert result["set_number"] == 1
        assert result["weight_kg"] == 92.5
        assert result["reps"] == 8
        assert result["training_date"] == "2026-12-01"

    with Session(db_engine) as session:

        workout = session.scalars(select(Workout)).one()

        assert {                       # getattr(物件, 屬性名稱)
            key: getattr(workout, key) # getattr(workout, "weight_kg") == workout.weight_kg
            for key in result
        } == result


@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("weight_kg", 500),
        ("weight_kg", True),
        ("weight_kg", float("nan")),
        ("weight_kg", float("inf")),
        ("reps", 0),
        ("reps", 8.5),
        ("reps", True),
        ("exercise", "   "),
        ("exercise", None),
        ("set_number", 0),
        ("set_number", 1.5),
        ("set_number", True),
        ("training_date", "2026-02-30"),
        ("training_date", "20261201"),
        ("training_date", None),
    ]
)
def test_add_training_set_invalid(
    db_engine,
    field,
    invalid_value
):
    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        data = {
            "session": session,
            "user_id": user_id,
            "exercise": "bench_press",
            "set_number": 1,
            "weight_kg": 90.0,
            "reps": 8,
            "training_date": "2026-12-01"
        }

        data[field]=invalid_value

        with pytest.raises(ValueError):
            add_training_set(**data)

    with Session(db_engine) as session:

        result_W=session.scalars(select(Workout)).all()
        result_U=session.scalars(select(User)).all()

        assert result_W == [] # 空 list 不等於 None
        assert len(result_U) == 1
        assert result_U[0].name == "小明"
        assert result_U[0].user_id == user_id


def test_add_training_set_duplicate_rollback(db_engine):
    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90,
            reps=8,
            training_date="2026-12-01"
        )

        with pytest.raises(IntegrityError):
            add_training_set(
                session=session,
                user_id=user_id,
                exercise="bench_press",
                set_number=1,
                weight_kg=100,
                reps=8,
                training_date="2026-12-01"
            )

        add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=2,
            weight_kg=85,
            reps=8,
            training_date="2026-12-01"
        )

    with Session(db_engine) as session:

        results = session.scalars(
            select(Workout).order_by(Workout.set_number)
        ).all()

        assert len(results) == 2

        assert [item.set_number for item in results] == [1, 2]

        assert [item.weight_kg for item in results] == [90.0, 85.0]

        assert [item.reps for item in results] == [8, 8]

        for item in results:
            assert item.user_id == user_id
            assert item.exercise == "bench_press"
            assert item.training_date == "2026-12-01"

def test_update_training_set(db_engine):

    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        original=add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01"
        )

        result=update_training_set( #dict
            session=session,
            user_id=user_id,
            workout_id=original["workout_id"],
            weight_kg=100.0,
            reps=5
        )

    expected = {
        **original,
        "weight_kg": 100.0,
        "reps": 5
    }

    assert result == expected

    with Session(db_engine) as session:

        workout=session.scalars(select(Workout)).one() #物件

        assert {
            key : getattr(workout, key)
            for key in expected
        } == expected

def test_delete_training_set(db_engine):

    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        original_a=add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01"
        )

        original_b=add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=2,
            weight_kg=85.0,
            reps=10,
            training_date="2026-12-01"
        )

        result=delete_training_set(
            session=session,
            user_id=user_id,
            workout_id=original_a["workout_id"]
        )

    assert result is  None

    with Session(db_engine) as session:
        workout=session.scalars(select(Workout)).one()

        assert {
            key : getattr(workout, key)
            for key in original_b
        } == original_b

def test_update_training_set_invalid(db_engine):

    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        original=add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01"
        )

        with pytest.raises(ValueError, match="訓練重量必須大於 0 公斤且不超過 250 公斤"):
            update_training_set(
                session=session,
                user_id=user_id,
                workout_id=original["workout_id"],
                weight_kg=500.0,
                reps=5
            )

    with Session(db_engine) as session:
        result=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result, key)
            for key in original
        } == original

def test_delete_other_user_training_set(db_engine):

    with Session(db_engine) as session:

        user_a=create_user(session=session,name="小明")
        user_a_id=user_a.user_id

        user_b=create_user(session=session,name="小華")
        user_b_id=user_b.user_id

        session.commit()

        original_b=add_training_set(
            session=session,
            user_id=user_b_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01"
        )

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            delete_training_set(
                session=session,
                user_id=user_a_id,
                workout_id=original_b["workout_id"]
            )

    with Session(db_engine) as session:
        result=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result, key)
            for key in original_b
        } == original_b

def test_update_other_user_training_set(db_engine):

    with Session(db_engine) as session:

        user_a=create_user(session=session,name="小明")
        user_a_id=user_a.user_id

        user_b=create_user(session=session,name="小華")
        user_b_id=user_b.user_id

        session.commit()

        original_b=add_training_set(
            session=session,
            user_id=user_b_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01"
        )

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            update_training_set(
                session=session,
                user_id=user_a_id,
                workout_id=original_b["workout_id"],
                weight_kg=85.0,
                reps=10
            )

    with Session(db_engine) as session:
        result=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result, key)
            for key in original_b
        } == original_b

def test_get_training_sets(db_engine):

    with Session(db_engine) as session:

        user_a=create_user(session=session,name="小明")
        user_a_id=user_a.user_id

        user_b=create_user(session=session,name="小華")
        user_b_id=user_b.user_id

        session.commit()

        original_a1=add_training_set(
            session=session,
            user_id=user_a_id,
            exercise="bench_press",
            set_number=2,
            weight_kg=85.0,
            reps=10,
            training_date="2026-12-01"
        )
        original_a2=add_training_set(
            session=session,
            user_id=user_a_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01"
        )

        original_a3=add_training_set(
            session=session,
            user_id=user_a_id,
            exercise="squat",
            set_number=1,
            weight_kg=100.0,
            reps=8,
            training_date="2026-12-01"
        )

        original_a4=add_training_set(
            session=session,
            user_id=user_a_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=80.0,
            reps=8,
            training_date="2026-11-30"
        )

        original_b1=add_training_set(
            session=session,
            user_id=user_b_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=60.0,
            reps=10,
            training_date="2026-12-01"
        )

        results=get_training_sets(
            session=session,
            user_id=user_a_id,
            training_date="2026-12-01",
            exercise="bench_press"
        )

    assert isinstance(results, list)

    assert all(
        isinstance(item, dict)
        for item in results
    )

    original_list=[original_a2,original_a1]

    assert results == original_list

def test_get_training_sets_empty(db_engine):

    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        result=get_training_sets(
            session=session,
            user_id=user_id,
            training_date="2026-12-01",
            exercise="bench_press"
        )

        assert result == []

def test_get_training_volume(db_engine):

    with Session(db_engine) as session:

        user_a=create_user(session=session,name="小明")
        user_a_id=user_a.user_id

        user_b=create_user(session=session,name="小華")
        user_b_id=user_b.user_id

        session.commit()

        original_a1=add_training_set(
            session=session,
            user_id=user_a_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01"
        )
        original_a2=add_training_set(
            session=session,
            user_id=user_a_id,
            exercise="bench_press",
            set_number=2,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01"
        )

        original_a3=add_training_set(
            session=session,
            user_id=user_a_id,
            exercise="bench_press",
            set_number=3,
            weight_kg=85.0,
            reps=10,
            training_date="2026-12-01"
        )

        original_b1=add_training_set(
            session=session,
            user_id=user_b_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=80.0,
            reps=8,
            training_date="2026-12-01"
        )

        total_volume=get_training_volume(
            session=session,
            user_id=user_a_id,
            training_date="2026-12-01",
            exercise="bench_press"
        )

        assert isinstance(total_volume, float)
        assert total_volume == 2290.0


def test_get_training_volume_not_found(db_engine):

    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            get_training_volume(
                session=session,
                user_id=user_id,
                training_date="2026-12-01",
                exercise="bench_press"
            )

@pytest.mark.parametrize(
    "after_weight, expected_change, expected_percent, expected_trend",
    [
        (100.0, 80.0, 11.11, "increase"),
        (80.0, -80.0, -11.11, "decrease"),
        (90.0, 0.0, 0.0, "same"),
    ]
)
def test_compare_training_volume(
    db_engine,
    after_weight,
    expected_change,
    expected_percent,
    expected_trend
):

    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        add_training_set(
            session= session,
            user_id= user_id,
            exercise= "bench_press",
            set_number= 1,
            weight_kg= 90.0,
            reps= 8,
            training_date= "2026-11-30"
        )

        add_training_set(
            session= session,
            user_id= user_id,
            exercise= "bench_press",
            set_number= 1,
            weight_kg= after_weight,
            reps= 8,
            training_date= "2026-12-01"
        )

        result=compare_training_volume(
            session=session,
            user_id=user_id,
            before_date="2026-11-30",
            after_date="2026-12-01",
            exercise="bench_press"
        )

        expected_result = {
            "exercise": "bench_press",
            "before_date": "2026-11-30",
            "after_date": "2026-12-01",
            "before_volume": 720.0,
            "after_volume": after_weight * 8,
            "change": expected_change,
            "change_percent": expected_percent,
            "trend": expected_trend
        }

        assert result == expected_result

@pytest.mark.parametrize(
    "existing_date",
    ["2026-11-30", "2026-12-01"]
)
def test_compare_training_volume_not_found(
    db_engine,
    existing_date
):
    with Session(db_engine) as session:

        user=create_user(session=session,name="小明")
        user_id=user.user_id

        session.commit()

        add_training_set(
            session= session,
            user_id= user_id,
            exercise= "bench_press",
            set_number= 1,
            weight_kg= 90.0,
            reps= 8,
            training_date= existing_date
        )

        with pytest.raises(ValueError, match="找不到訓練紀錄"):
            compare_training_volume(
                session=session,
                user_id=user_id,
                before_date="2026-11-30",
                after_date="2026-12-01",
                exercise="bench_press"
            )
