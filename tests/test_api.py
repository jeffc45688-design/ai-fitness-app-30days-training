import pytest

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import User, Workout
from repository import create_user

from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError

import app as app_module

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


def test_update_training_set(api_client, db_engine):

    with Session(db_engine) as session:
        # Arrange
        user=create_user(session= session,name="小明")
        user_id=user.user_id

        session.commit()

        workout=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 8,
                "training_date": "2026-12-05"
            }
        )

        assert workout.status_code == 201

        workout_id= workout.json()["workout_id"]
        # Act
        result=api_client.put(
            f"/users/{user_id}/workouts/{workout_id}",
            json={
                "weight_kg": 100.0,
                "reps": 5
            }
        )
        expected={
            **workout.json(),
            "weight_kg": 100.0,
            "reps": 5
        }
        # Assert

        assert result.status_code == 200
        assert isinstance(result.json(), dict)
        assert expected == result.json()

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()
        result_b=session.scalars(select(User)).one()

        assert result_b.name == "小明"
        assert result_b.user_id == user_id

        assert {
            key: getattr(result_a, key)
            for key in expected
        } == expected

def test_delete_training_set(api_client, db_engine):

    with Session(db_engine) as session:
        # Arrange
        user=create_user(session= session, name="小明")
        user_id=user.user_id

        session.commit()

        workout_a=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 8,
                "training_date": "2026-12-05"
            }
        )

        workout_b=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 2,
                "weight_kg": 85.0,
                "reps": 10,
                "training_date": "2026-12-05"
            }
        )
        assert workout_a.status_code == 201
        assert workout_b.status_code == 201

        workout_id=workout_b.json()["workout_id"]
        # Act
        result=api_client.delete(
            f"/users/{user_id}/workouts/{workout_id}",
        )
        # Assert

        assert result.status_code == 204
        assert result.content == b""

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()
        result_b=session.scalars(select(User)).one()

        assert result_b.name == "小明"
        assert result_b.user_id == user_id

        assert {
            key: getattr(result_a, key)
            for key in workout_a.json()
        } == workout_a.json()

        result_c=api_client.get(
            f"/users/{user_id}/workouts",
            params={
                "exercise": "bench_press",
                "training_date": "2026-12-05"
            }

        )

        assert result_c.status_code == 200
        assert isinstance(result_c.json(), list)
        assert len(result_c.json()) == 1
        assert result_c.json()[0] == workout_a.json()

def test_update_training_set_not_found(api_client,db_engine):
    with Session(db_engine) as session:

        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        workout=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 10,
                "training_date": "2026-12-05"
            }
        )

        assert workout.status_code == 201

        missing_id=workout.json()["workout_id"] + 1

        result=api_client.put(
            f"/users/{user_id}/workouts/{missing_id}",
            json={
                "weight_kg": 100.0,
                "reps": 5
            }
        )

        assert result.status_code == 404
        assert result.json()["detail"] == "找不到訓練紀錄"

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()
        result_b=session.scalars(select(User)).one()

        assert {
            key : getattr(result_a, key)
            for key in workout.json()
        } == workout.json()

        assert result_b.name == "小明"
        assert result_b.user_id == user_id

def test_delete_training_set_not_found(api_client,db_engine):
    with Session(db_engine) as session:

        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        workout=api_client.post(
            f"/users/{user_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 10,
                "training_date": "2026-12-05"
            }
        )

        assert workout.status_code == 201

        workout_id=workout.json()["workout_id"] + 1

        result=api_client.delete(
            f"/users/{user_id}/workouts/{workout_id}",
            )

        assert result.status_code == 404
        assert result.json()["detail"] == "找不到訓練紀錄"

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()
        result_b=session.scalars(select(User)).one()

        assert {
            key : getattr(result_a, key)
            for key in workout.json()
        } == workout.json()

        assert result_b.name == "小明"
        assert result_b.user_id == user_id

def test_update_training_set_other_user(api_client,db_engine):
    with Session(db_engine) as session:

        user_a=create_user(session=session, name="小明")
        user_a_id=user_a.user_id

        user_b=create_user(session=session, name="小華")
        user_b_id=user_b.user_id

        session.commit()

        workout_a=api_client.post(
            f"/users/{user_a_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 10,
                "training_date": "2026-12-05"
            }
        )

        assert workout_a.status_code == 201

        workout_b=api_client.post(
            f"/users/{user_b_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 10,
                "training_date": "2026-12-05"
            }
        )

        assert workout_b.status_code == 201

        workout_b_id=workout_b.json()["workout_id"]

        result=api_client.put(
            f"/users/{user_a_id}/workouts/{workout_b_id}",
            json={
                "weight_kg": 100.0,
                "reps": 5
            }
        )

        assert result.status_code == 404
        assert result.json()["detail"] == "找不到訓練紀錄"

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout).order_by(Workout.workout_id)).all()

        assert isinstance(result_a, list)
        assert len(result_a) == 2

        assert [
            {
                key : getattr(item, key)
                for key in workout_a.json()
            }
            for item in result_a
        ] == [workout_a.json(), workout_b.json()]

def test_delete_training_set_other_user(api_client,db_engine):
    with Session(db_engine) as session:

        user_a=create_user(session=session, name="小明")
        user_a_id=user_a.user_id

        user_b=create_user(session=session, name="小華")
        user_b_id=user_b.user_id

        session.commit()

        workout_a=api_client.post(
            f"/users/{user_a_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 10,
                "training_date": "2026-12-05"
            }
        )

        assert workout_a.status_code == 201

        workout_b=api_client.post(
            f"/users/{user_b_id}/workouts",
            json={
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 10,
                "training_date": "2026-12-05"
            }
        )

        assert workout_b.status_code == 201

        workout_b_id=workout_b.json()["workout_id"]

        result=api_client.delete(
            f"/users/{user_a_id}/workouts/{workout_b_id}",
        )

        assert result.status_code == 404
        assert result.json()["detail"] == "找不到訓練紀錄"

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout).order_by(Workout.workout_id)).all()
        result_b=session.scalars(select(User).order_by(User.user_id)).all()

        assert isinstance(result_a, list)
        assert len(result_a) == 2


        assert [
            {
                key : getattr(item, key)
                for key in workout_a.json()
            }
            for item in result_a
        ] == [workout_a.json(), workout_b.json()]


        assert len(result_b) == 2

        assert result_b[0].name == "小明"
        assert result_b[1].name == "小華"

        assert result_b[0].user_id == user_a_id
        assert result_b[1].user_id == user_b_id


@pytest.fixture
def workout_setup(db_engine, api_client):
    with Session(db_engine) as session:

        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

    data={
        "exercise": "bench_press",
        "set_number": 1,
        "weight_kg": 90.0,
        "reps": 8,
        "training_date": "2026-12-05"
    }

    workout=api_client.post(
        f"/users/{user_id}/workouts",
        json=data
    )
    assert workout.status_code == 201

    return user_id, workout

def test_update_training_set_invalid_weight(api_client, db_engine, workout_setup):
    user_id, workout=workout_setup

    workout_id= workout.json()["workout_id"]

    result=api_client.put(
        f"/users/{user_id}/workouts/{workout_id}",
        json={
            "weight_kg": 500.0,
            "reps": 5
        }
    )

    assert result.status_code == 400
    assert result.json()["detail"] == "訓練重量必須大於 0 公斤且不超過 250 公斤"

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result_a, key)
            for key in workout.json()
        } == workout.json()

def test_update_training_set_invalid_reps(api_client, db_engine, workout_setup):
    user_id, workout=workout_setup

    workout_id= workout.json()["workout_id"]

    result=api_client.put(
        f"/users/{user_id}/workouts/{workout_id}",
        json={
            "weight_kg": 100.0,
            "reps": 0
        }
    )

    assert result.status_code == 400
    assert result.json()["detail"] == "次數必須大於 0 小於 100次 "

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result_a, key)
            for key in workout.json()
        } == workout.json()

def test_update_training_set_invalid_type(api_client, db_engine, workout_setup):
    user_id, workout=workout_setup

    workout_id= workout.json()["workout_id"]

    result=api_client.put(
        f"/users/{user_id}/workouts/{workout_id}",
        json={
            "weight_kg": 100.0,
            "reps": "5"
        }
    )

    assert result.status_code == 422

    detail = result.json()["detail"]

    assert isinstance(detail, list)
    assert detail[0]["loc"] == ["body", "reps"]

    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result_a, key)
            for key in workout.json()
        } == workout.json()

def test_update_training_set_extra_field(api_client, db_engine, workout_setup):
    user_id, workout=workout_setup

    workout_id= workout.json()["workout_id"]

    result=api_client.put(
        f"/users/{user_id}/workouts/{workout_id}",
        json={
            "weight_kg": 100.0,
            "reps": 5,
            "user_id": 999
        }
    )

    assert result.status_code == 422
    assert result.json()["detail"][0]["loc"] == ['body','user_id']
    assert result.json()["detail"][0]["type"] == "extra_forbidden"


    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()
        result_b=session.scalars(select(User)).one()

        assert {
            key: getattr(result_a, key)
            for key in workout.json()
        } == workout.json()

        assert result_b.user_id == user_id

def test_update_training_set_missing_field(api_client, db_engine, workout_setup):
    user_id, workout=workout_setup

    workout_id= workout.json()["workout_id"]

    result=api_client.put(
        f"/users/{user_id}/workouts/{workout_id}",
        json={
            "weight_kg": 100.0,
        }
    )

    assert result.status_code == 422
    assert result.json()["detail"][0]["loc"] == ['body','reps']
    assert result.json()["detail"][0]["type"] == "missing"


    with Session(db_engine) as session:
        result_a=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result_a, key)
            for key in workout.json()
        } == workout.json()

def test_delete_training_set_twice(api_client, db_engine, workout_setup):
    user_id, workout=workout_setup

    workout_id= workout.json()["workout_id"]

    response_a=api_client.delete(
        f"/users/{user_id}/workouts/{workout_id}",
    )

    assert response_a.status_code == 204
    assert response_a.content == b""

    response_b=api_client.delete(
        f"/users/{user_id}/workouts/{workout_id}",
    )

    assert response_b.status_code == 404
    assert response_b.json()["detail"] == "找不到訓練紀錄"

    with Session(db_engine) as session:
        result_c=session.scalars(select(Workout)).one_or_none()
        result_d=session.scalars(select(User)).one()

        assert result_c is None

        assert result_d.user_id == user_id
        assert result_d.name == "小明"

def test_update_training_set_integrity_error(
    api_client,
    db_engine,
    workout_setup,
    monkeypatch
):
    user_id, workout=workout_setup

    workout_id= workout.json()["workout_id"]

    def fake_update(*args, **kwargs): # 在定義函式時，代表收集參數；在呼叫函式時，代表展開參數。
        raise IntegrityError(         # * 展開 list 或 tuple  , ** 展開字典
            "Update workouts",
            {},
            Exception("模擬資料庫約束衝突")
        )

    monkeypatch.setattr(
        app_module,
        "update_training_set",
        fake_update
    )

    response=api_client.put(
        f"/users/{user_id}/workouts/{workout_id}",
        json= {
            "weight_kg": 100.0,
            "reps": 5
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "訓練紀錄與資料庫約束衝突"

    with Session(db_engine) as session:
        result=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result, key)
            for key in workout.json()
        } == workout.json()

def test_delete_training_set_integrity_error(
    api_client,
    db_engine,
    workout_setup,
    monkeypatch
):
    user_id, workout=workout_setup

    workout_id= workout.json()["workout_id"]

    def fake_delete(*args, **kwargs):
        raise IntegrityError(
            "Delete workouts",
            {},
            Exception("模擬資料庫約束衝突")
        )

    monkeypatch.setattr(
        app_module,
        "delete_training_set",
        fake_delete
    )

    response=api_client.delete(
        f"/users/{user_id}/workouts/{workout_id}",
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "訓練紀錄與資料庫約束衝突"

    with Session(db_engine) as session:
        result=session.scalars(select(Workout)).one()

        assert {
            key: getattr(result, key)
            for key in workout.json()
        } == workout.json()
