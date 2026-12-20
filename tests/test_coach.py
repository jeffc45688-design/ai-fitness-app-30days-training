import pytest
from sqlalchemy.orm import Session

from coach_prompt import build_coach_prompt
from coach_service import generate_coach_response
from mock_coach import generate_mock_response
from repository import create_user
from schemas import CoachRequest, CoachResponse
from service import add_training_set


@pytest.mark.parametrize(
    "compare_date, training_volume, compare_volume, "
    "change_percent, data_sufficient, source_ids, expected_answer",
    [
        (None, 720.0, None, None, True, [2], "你今天的訓練量為720.0公斤"),
        (
            "2026-12-01",
            1440.0,
            1280.0,
            12.5,
            True,
            [2, 1],
            "你的訓練量由1280.0增加至1440.0公斤，成長12.5%",
        ),
        (
            "2026-12-01",
            720.0,
            800.0,
            -10.0,
            True,
            [2, 1],
            "你的訓練量由800.0減少至720.0公斤，下降10.0%",
        ),
        (
            "2026-12-01",
            720.0,
            720.0,
            0.0,
            True,
            [2, 1],
            "你的訓練量維持720.0公斤，沒有變化",
        ),
        (
            "2026-12-01",
            720.0,
            None,
            None,
            False,
            [2],
            "你今天的訓練量為720.0公斤，但比較日期沒有紀錄，因此無法比較",
        ),
        (
            "2026-12-01",
            None,
            640.0,
            None,
            False,
            [1],
            "今天沒有訓練紀錄，過去的訓練量為640.0公斤，因此無法比較",
        ),
        (
            "2026-12-01",
            None,
            None,
            None,
            False,
            [],
            "兩個日期都沒有訓練紀錄，無法進行比較",
        ),
        (None, None, None, None, False, [], "今天沒有訓練紀錄，無法分析訓練量"),
    ],
)
def test_mock_response(
    compare_date,
    training_volume,
    compare_volume,
    change_percent,
    data_sufficient,
    source_ids,
    expected_answer,
):

    context = {
        "compare_date": compare_date,
        "training_volume": training_volume,
        "compare_volume": compare_volume,
        "change_percent": change_percent,
        "data_sufficient": data_sufficient,
        "source_workout_ids": source_ids,
    }
    result = generate_mock_response(context=context)

    assert isinstance(result, CoachResponse)
    assert result.answer == expected_answer
    assert result.data_sufficient is data_sufficient
    assert result.change_percent == change_percent
    assert result.source_workout_ids == source_ids


def test_mock_response_missing_change_percent():

    context = {
        "compare_date": "2026-12-01",
        "training_volume": 720.0,
        "compare_volume": 800.0,
        "change_percent": None,
        "data_sufficient": True,
        "source_workout_ids": [2, 1],
    }

    with pytest.raises(ValueError, match="比較資料存在，但缺少變化百分比"):
        generate_mock_response(context=context)


def test_build_coach_prompt():

    question = "我的臥推有進步嗎？"

    context = {
        "exercise": "bench_press",
        "training_volume": 1440.0,
        "compare_volume": 1280.0,
        "change_percent": 12.5,
        "data_sufficient": True,
        "source_workout_ids": [3, 4, 1, 2],
    }

    prompt = build_coach_prompt(question=question, context=context)

    assert isinstance(prompt, str)

    expected_prompt = [
        "你是一位專業的 AI 健身教練",
        "不得捏造不存在的數據",
        "使用繁體中文回答",
        '"training_volume": 1440.0',
        '"change_percent": 12.5',
        '"data_sufficient": true',
        "我的臥推有進步嗎？",
    ]

    for item in expected_prompt:
        assert item in prompt


def test_build_coach_prompt_insufficient_data():

    question = "我的臥推有進步嗎？"

    context = {
        "exercise": "bench_press",
        "training_volume": 720.0,
        "compare_volume": None,
        "change_percent": None,
        "data_sufficient": False,
        "source_workout_ids": [1],
    }

    prompt = build_coach_prompt(question=question, context=context)

    assert isinstance(prompt, str)

    expected_prompt = [
        '"compare_volume": null',
        '"change_percent": null',
        '"data_sufficient": false',
        "如果資料不足，必須說明缺少哪些資料",
    ]  # all() 是檢查裡面的元素，不是檢查 List 本身是否為空。 all([]) is True  # True：沒有任何元素違反條件
    assert all(item in prompt for item in expected_prompt)
    # all() 只能接收一個可迭代物件（Iterable）作為參數，例如 List、Tuple、Dict、Set。


def test_response_service(db_engine):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        workout_1 = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=80.0,
            reps=8,
            training_date="2026-12-01",
        )

        workout_1_id = workout_1["workout_id"]

        workout_2 = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-06",
        )

        workout_2_id = workout_2["workout_id"]

        request = CoachRequest(
            question="我想知道我這兩天胸推的訓練量變化",
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01",
        )

        response = generate_coach_response(
            session=session, user_id=user_id, request=request
        )

        assert isinstance(response, CoachResponse)
        assert response.answer == "你的訓練量由640.0增加至720.0公斤，成長12.5%"
        assert response.change_percent == 12.5
        assert response.data_sufficient is True
        assert response.source_workout_ids == [workout_2_id, workout_1_id]


def test_response_missing_compare_volume(db_engine):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-06",
        )

        workout_id = workout["workout_id"]

        request = CoachRequest(
            question="我想知道我這兩天胸推的訓練量變化",
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01",
        )

        response = generate_coach_response(
            session=session, user_id=user_id, request=request
        )

        assert isinstance(response, CoachResponse)
        assert (
            response.answer
            == "你今天的訓練量為720.0公斤，但比較日期沒有紀錄，因此無法比較"
        )
        assert response.change_percent is None
        assert response.data_sufficient is False
        assert response.source_workout_ids == [workout_id]


def test_response_invalid_compare_date(db_engine):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        request = CoachRequest(
            question="我的臥推有進步嗎",
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-07",
        )

        with pytest.raises(ValueError, match="比較日期必須早於訓練日期"):
            generate_coach_response(session=session, user_id=user_id, request=request)
