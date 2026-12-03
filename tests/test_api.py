import pytest

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import User, Workout
from repository import create_user

from datetime import datetime, timezone

def test_client(api_client):
    response=api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_training_set(api_client, db_engine):

    with Session(db_engine) as session:
        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        data = {
            "exercise": "bench_press",
            "set_number": 1,
            "weight_kg": 90.0,
            "reps": 8,
            "training_date": "2026-12-03"
        }
        response=api_client.post(
            f"/users/{user_id}/workouts",
            json=data
        )

        assert response.status_code == 201

        result=response.json()

        created_at=datetime.fromisoformat(result["created_at"])

        assert isinstance(result, dict)
        assert result["user_id"] is not None
        assert result["workout_id"] is not None
        assert result["created_at"] is not None

        assert created_at.tzinfo == timezone.utc
        assert created_at.microsecond == 0

        assert {
            **data,
            "user_id": user_id,
            "workout_id": result["workout_id"],
            "created_at": result["created_at"]
        } == result

    with Session(db_engine) as session:
        workout=session.scalars(select(Workout)).one()

        assert {
            key: getattr(workout, key)
            for key in result
        } == result


def test_get_training_sets(api_client, db_engine):

    with Session(db_engine) as session:

        user_a=create_user(session=session, name="小明")
        user_b=create_user(session=session, name="小華")

        user_a_id=user_a.user_id
        user_b_id=user_b.user_id

        session.commit()

        response_a=api_client.post(
            f"/users/{user_a_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 2,
                "weight_kg": 85.0,
                "reps": 10,
                "training_date": "2026-12-03"
            }
        )
        response_b=api_client.post(
            f"/users/{user_a_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 8,
                "training_date": "2026-12-03"
            }
        )

        response_c=api_client.post(
            f"/users/{user_a_id}/workouts",
            json={
                "exercise": "squat",
                "set_number": 1,
                "weight_kg": 100.0,
                "reps": 8,
                "training_date": "2026-12-03"
            }
        )

        response_d=api_client.post(
            f"/users/{user_a_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 80.0,
                "reps": 8,
                "training_date": "2026-12-02"
            }
        )

        response_e=api_client.post(
            f"/users/{user_b_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 60.0,
                "reps": 10,
                "training_date": "2026-12-03"
            }
        )
        response = api_client.get(
            f"/users/{user_a_id}/workouts",
            params={
                "training_date": "2026-12-03",
                "exercise": "bench_press"
            }
        )
        assert response_a.status_code == 201
        assert response_b.status_code == 201
        assert response_c.status_code == 201
        assert response_d.status_code == 201
        assert response_e.status_code == 201

        list_re=[response_b.json(), response_a.json()]

        assert response.status_code == 200
        assert isinstance(response.json(), list)
        assert all(isinstance(item, dict) for item in response.json())
        assert response.json() == list_re

def test_get_training_sets_empty(api_client, db_engine):

    with Session(db_engine) as session:
        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        response= api_client.get(
            f"/users/{user_id}/workouts",
            params={
                "training_date": "2026-12-03",
                "exercise": "bench_press"
            }
        )

        assert response.status_code == 200
        assert response.json() == []

def test_create_training_set_invalid(api_client, db_engine):

    with Session(db_engine) as session:
        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        response=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 500.0,
                "reps": 8,
                "training_date": "2026-12-03"
            }
        )

    assert response.status_code == 400
    assert response.json()["detail"] == "訓練重量必須大於 0 公斤且不超過 250 公斤"

    with Session(db_engine) as session:
        result_user=session.scalars(select(User)).one()
        result_wor=session.scalars(select(Workout)).one_or_none()

        assert result_user.name == "小明"
        assert result_wor is None
        assert result_user.user_id == user_id

def test_create_training_set_duplicate(api_client, db_engine):

    with Session(db_engine) as session:
        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        response_a=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 8,
                "training_date": "2026-12-03"
            }
        )
        response_b=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 100.0,
                "reps": 8,
                "training_date": "2026-12-03"
            }
        )
        response_c=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 2,
                "weight_kg": 85.0,
                "reps": 8,
                "training_date": "2026-12-03"
            }
        )

        assert response_a.status_code == 201
        assert response_b.status_code == 409
        assert response_c.status_code == 201
        assert response_b.json()["detail"] == "訓練紀錄與資料庫約束衝突"

    with Session(db_engine) as session:
        results=session.scalars(select(Workout).order_by(Workout.set_number)).all()

        assert len(results) == 2
        assert [item.weight_kg for item in results] == [90.0, 85.0]
        assert [item.set_number for item in results] == [1, 2]

        assert {
            key: getattr(results[0], key)
            for key in response_a.json()
        } == response_a.json()

        assert {
            key: getattr(results[1], key)
            for key in response_c.json()
        } == response_c.json()

@pytest.mark.parametrize(
    "invalid_reps",
    ["8", True]
)
def test_create_training_set_invalid_type(
    api_client,
    db_engine,
    invalid_reps
):

    with Session(db_engine) as session:
        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        response=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": invalid_reps,
                "training_date": "2026-12-03"
            }
        )

        assert response.status_code == 422
        assert response.json()["detail"][0]["loc"] == ["body", "reps"]

    with Session(db_engine) as session:
        result=session.scalars(select(Workout)).one_or_none()

        assert result is None


def test_get_training_sets_invalid_date(
    api_client,
    db_engine
):
    with Session(db_engine) as session:
        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        response=api_client.get(
            f"/users/{user_id}/workouts",
            params= {
                "exercise":"bench_press",
                "training_date": "2026-02-30"
            }
        )


        detail = response.json()["detail"]

        assert isinstance(detail, str)
        assert detail.strip()

        assert response.status_code == 400
