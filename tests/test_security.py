import pytest

from sqlalchemy import select

from sqlalchemy.orm import Session

from repository import create_user

from models import User

import app as app_module
from fastapi.testclient import TestClient

from service import UserNotFoundError,require_user

@pytest.mark.parametrize("user_exists", [True, False])
def test_require_user(
    user_exists,
    db_engine
):
    if user_exists is True:
        with Session(db_engine) as session:
            user=create_user(session=session, name="小明")
            user_id=user.user_id

            session.commit()

            result=require_user(session=session, user_id=user_id)

            assert isinstance(result, User)
            assert result.user_id == user_id

    else:
        with Session(db_engine) as session:
            with pytest.raises(UserNotFoundError, match="使用者不存在"):
                require_user(session=session, user_id=999)

@pytest.mark.parametrize(
    "method, path, payload, params",
    [
        (
            "POST",
            "/workouts",
            {
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 8,
                "training_date": "2026-12-08"
            },
            None
        ),
        (
            "GET",
            "/workouts",
            None,
            {
                "training_date": "2026-12-08",
                "exercise": "bench_press"
            }
        ),
        (
            "PUT",
            "/workouts/1",
            {"weight_kg": 100.0, "reps": 5},
            None
        ),
        (
            "DELETE",
            "/workouts/1",
            None,
            None
        ),
        (
            "POST",
            "/coach",
            {
                "question": "我的訓練有進步嗎？",
                "exercise": "bench_press",
                "training_date": "2026-12-08",
                "compare_date": "2026-12-01"
            },
            None
        ),
    ],
    ids=["create", "read", "update", "delete", "coach"]
)
def test_unknown_user_endpoints(
    method,
    path,
    payload,
    params,
    api_client
):
    user_id = 9999

    response=api_client.request(
        method= method,
        url=f"/users/{user_id}{path}",
        json=payload,
        params=params
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "使用者不存在"

@pytest.mark.parametrize(
    "overrides, expected_fields",
    [
        (
            {"question": "PRIVATE_MARKER" + "a" * 500},
            {"question"}
        ),
        (
            {
                "question": "PRIVATE_MARKER" + "a" * 500,
                "exercise": "PRIVATE_MARKER" + "a" * 50
            },
            {"question", "exercise"}
        )
    ],
    ids=["single_error", "multiple_errors"]
)
def test_validation_error_hides_input(
    overrides,
    expected_fields,
    db_engine,
    api_client
):
    with Session(db_engine) as session:
        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

    payload={
        "question": "我的訓練有進步嗎？",
        "exercise": "bench_press",
        "training_date": "2026-12-08",
        "compare_date": "2026-12-01"
    }
    payload.update(overrides)

    response=api_client.post(
        f"/users/{user_id}/coach",
        json=payload
    )

    assert response.status_code == 422
    assert len(response.json()["detail"]) == len(expected_fields)
    errors = response.json()["detail"]

    actual_fields = {
        item["loc"][-1]
        for item in errors
    }

    assert actual_fields == expected_fields

    for item in response.json()["detail"]:
        assert set(item) == {"type", "loc", "msg"}
        assert item["type"] == "string_too_long"
        assert item["msg"] == "輸入資料不符合規格"

    assert "PRIVATE_MARKER" not in response.text

def test_unexpected_api_error_hides_details(
    monkeypatch,
    db_engine,
    api_client
):
    with Session(db_engine) as session:
        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

    def fake_generate_coach_response(*args,**kwargs):
        raise RuntimeError("INTERNAL_SECRET_MARKER")

    monkeypatch.setattr(
        app_module,
        "generate_coach_response",
        fake_generate_coach_response
    )
    with TestClient(
        app_module.app,
        raise_server_exceptions=False
    )as error_client:

        response=error_client.post(
            f"/users/{user_id}/coach",
            json={
                "question": "我的訓練有進步嗎？",
                "exercise": "bench_press",
                "training_date": "2026-12-08",
                "compare_date": "2026-12-01"
            }
        )

        assert response.status_code == 500
        assert response.json()["detail"] == "伺服器內部錯誤"
        assert "INTERNAL_SECRET_MARKER" not in response.text
