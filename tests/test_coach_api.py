import pytest

from sqlalchemy.orm import Session

from repository import create_user

@pytest.fixture
def coach_api_data(api_client, db_engine):

    with Session(db_engine) as session:
        user= create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

    workout_ids={}

    workout_a=api_client.post(
        f"/users/{user_id}/workouts",
        json= {
            "exercise": "bench_press",
            "set_number": 1,
            "weight_kg": 80.0,
            "reps": 8,
            "training_date": "2026-12-01"
        }
    )
    workout_b=api_client.post(
        f"/users/{user_id}/workouts",
        json= {
            "exercise": "bench_press",
            "set_number": 1,
            "weight_kg": 90.0,
            "reps": 8,
            "training_date": "2026-12-08"
        }
    )

    assert workout_a.status_code == 201
    assert workout_b.status_code == 201

    workout_ids[workout_a.json()["training_date"]] = workout_a.json()["workout_id"]
    workout_ids[workout_b.json()["training_date"]] = workout_b.json()["workout_id"]

    return  {
        "user_id": user_id,
        "workout_ids": workout_ids
    }

@pytest.mark.parametrize(
    "training_date, compare_date, change_percent, "
    "data_sufficient, expected_dates, required_phrases",
    [
        (
            "2026-12-08",
            "2026-12-01",
            12.5,
            True,
            ["2026-12-08", "2026-12-01"],
            ["640.0", "720.0", "成長12.5%"]
        ),
        (
            "2026-12-08",
            None,
            None,
            True,
            ["2026-12-08"],
            ["720.0"]
        ),
        (
            "2026-12-08",
            "2026-11-30",
            None,
            False,
            ["2026-12-08"],
            ["720.0", "比較日期沒有紀錄", "無法比較"]
        ),
    ]
)
def test_coach_api_success(
    coach_api_data,
    api_client,
    training_date,
    compare_date,
    change_percent,
    data_sufficient,
    expected_dates,
    required_phrases
):
    data=coach_api_data

    response=api_client.post(
        f"/users/{data['user_id']}/coach",
        json= {
            "question": "請分析我的訓練表現",
            "exercise": "bench_press",
            "training_date": training_date,
            "compare_date": compare_date
        }
    )

    assert response.status_code == 200
    response_d=response.json()
    assert isinstance(response_d, dict)
    assert isinstance(response_d["answer"], str)
    assert response_d["data_sufficient"] is data_sufficient
    assert response_d["change_percent"] == change_percent

    workout_ids=[
        data["workout_ids"][item]
        for item in expected_dates
    ]
    assert response_d["source_workout_ids"] == workout_ids

    for item in required_phrases:
        assert item in response_d["answer"]

    assert "肌力一定提升" not in response_d["answer"]

@pytest.mark.parametrize(
    "training_date, compare_date, expected_detail",
    [
        (
            "apple",
            None,
            None
        ),
        (
            "2026-12-08",
            "2026-12-08",
            "比較日期必須早於訓練日期"
        ),
        (
            "2026-12-08",
            "2026-12-09",
            "比較日期必須早於訓練日期"
        ),
    ]
)
def test_coach_api_invalid_dates(
    coach_api_data,
    api_client,
    training_date,
    compare_date,
    expected_detail
):
    data=coach_api_data


    response=api_client.post(
        f"/users/{data['user_id']}/coach",
        json= {
            "question": "請分析我的訓練表現",
            "exercise": "bench_press",
            "training_date": training_date,
            "compare_date": compare_date
        }
    )
    assert response.status_code == 400

    detail = response.json()["detail"]

    assert isinstance(detail, str)
    assert detail.strip()

    if expected_detail is not None:
        assert detail == expected_detail

@pytest.mark.parametrize(
    "payload, expected_field",
    [
        (
            {
                "question": "   ",
                "exercise": "bench_press",
                "training_date": "2026-12-08"
            },
            "question"
        ),
        (
            {
                "question": "請分析我的訓練表現",
                "exercise": "bench_press"
            },
            "training_date"
        ),
    ]
)
def test_coach_api_invalid_payload(
    api_client,
    payload,
    expected_field,
    coach_api_data
):
    data=coach_api_data

    response=api_client.post(
        f"/users/{data['user_id']}/coach",
        json= payload
    )

    assert response.status_code == 422

    detail = response.json()["detail"]

    assert isinstance(detail, list)
    assert detail
    assert detail[0]["loc"] == ["body",expected_field]
