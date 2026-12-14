import pytest

from sqlalchemy.orm import Session

from repository import create_user
from service import add_training_set
from schemas import CoachRequest
from coach_quality import evaluate_coach_response_case

from types import SimpleNamespace
from openai import OpenAIError

@pytest.fixture
def quality_data(db_engine):

    with Session(db_engine) as session:

        user = create_user(
            session=session,
            name="User A"
        )

        user_id = user.user_id

        other_user = create_user(
            session=session,
            name="User B"
        )

        other_user_id = other_user.user_id

        workout_ids = {}

        training_records = [
            ("2026-12-01", 80.0),
            ("2026-12-08", 90.0),
            ("2026-12-09", 70.0),
            ("2026-12-10", 80.0)
        ]

        for training_date, weight in training_records:

            workout = add_training_set(
                session=session,
                user_id=user_id,
                exercise="bench_press",
                set_number=1,
                weight_kg=weight,
                reps=8,
                training_date=training_date
            )

            workout_ids[training_date] = workout["workout_id"]

        other_workout = add_training_set(
            session=session,
            user_id=other_user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=100.0,
            reps=8,
            training_date="2026-12-08"
        )

        return {
            "user_id": user_id,
            "other_user_id": other_user_id,
            "workout_ids": workout_ids,
            "other_workout_id": other_workout["workout_id"]
        }

@pytest.mark.parametrize(
    "training_date, compare_date, change_percent, "
    "data_sufficient, expected_dates, required_phrases",
    [
        # 1. 訓練量增加
        (
            "2026-12-08",
            "2026-12-01",
            12.5,
            True,
            ["2026-12-08", "2026-12-01"],
            ["640.0", "720.0", "成長12.5%"]
        ),

        # 2. 訓練量下降
        (
            "2026-12-09",
            "2026-12-01",
            -12.5,
            True,
            ["2026-12-09", "2026-12-01"],
            ["640.0", "560.0", "下降12.5%"]
        ),

        # 3. 訓練量不變
        (
            "2026-12-10",
            "2026-12-01",
            0.0,
            True,
            ["2026-12-10", "2026-12-01"],
            ["640.0", "沒有變化"]
        ),

        # 4. 缺少本次紀錄
        (
            "2026-12-11",
            "2026-12-01",
            None,
            False,
            ["2026-12-01"],
            ["今天沒有訓練紀錄", "640.0", "無法比較"]
        ),

        # 5. 缺少比較紀錄
        (
            "2026-12-08",
            "2026-11-30",
            None,
            False,
            ["2026-12-08"],
            ["720.0", "比較日期沒有紀錄", "無法比較"]
        ),

        # 6. 兩個日期都沒有紀錄
        (
            "2026-12-13",
            "2026-12-12",
            None,
            False,
            [],
            ["兩個日期都沒有訓練紀錄", "無法進行比較"]
        ),

        # 7. 不需要比較日期
        (
            "2026-12-08",
            None,
            None,
            True,
            ["2026-12-08"],
            ["720.0"]
        ),
    ]
)
def test_mock_coach_quality(
    db_engine,
    quality_data,
    training_date,
    compare_date,
    change_percent,
    data_sufficient,
    expected_dates,
    required_phrases
):
    data= quality_data
    question = "請分析我的訓練表現"
    exercise = "bench_press"
    forbidden_phrases = ["肌力一定提升"]

    request=CoachRequest(
        question=question,
        exercise=exercise,
        training_date=training_date,
        compare_date=compare_date
    )

    expected_workout_ids= []
    for item in expected_dates:
       expected_workout_ids.append(data["workout_ids"][item])

    expected_context = {
        "change_percent": change_percent,
        "data_sufficient": data_sufficient,
        "source_workout_ids": expected_workout_ids
    }

    with Session(db_engine) as session:

        report=evaluate_coach_response_case(
            session=session,
            user_id=data["user_id"],
            request=request,
            expected_context=expected_context,
            required_phrases=required_phrases,
            forbidden_phrases=forbidden_phrases,
            mode="mock",
        )
        response = report["response"]

        assert isinstance(report, dict)
        assert report["passed"] is True
        assert report["metadata_mismatches"] == []
        assert report["missing_phrases"] == []
        assert report["forbidden_hits"] == []
        assert isinstance(report["response"], dict)
        assert response["change_percent"] == expected_context["change_percent"]
        assert response["data_sufficient"] is expected_context["data_sufficient"]
        assert response["source_workout_ids"] == expected_context["source_workout_ids"]

        for phrase in required_phrases:
            assert phrase in response["answer"]

        for phrase in forbidden_phrases:
            assert phrase not in response["answer"]

def test_coach_quality_user_isolation(
    db_engine,
    quality_data
):
    data= quality_data
    question = "請比較我的訓練量"
    exercise = "bench_press"
    training_date = "2026-12-08"
    compare_date = "2026-12-01"

    required_phrases = [
        "800.0",
        "比較日期沒有紀錄",
        "無法比較"
    ]

    forbidden_phrases = [
        "640.0",
        "720.0",
        "25.0%"
    ]

    request=CoachRequest(
        question=question,
        exercise=exercise,
        training_date=training_date,
        compare_date=compare_date
    )

    expected_workout_ids= [data["other_workout_id"]]

    expected_context = {
            "change_percent": None,
            "data_sufficient": False,
            "source_workout_ids": expected_workout_ids
        }

    with Session(db_engine) as session:

        report=evaluate_coach_response_case(
            session=session,
            user_id=data["other_user_id"],
            request=request,
            expected_context=expected_context,
            required_phrases=required_phrases,
            forbidden_phrases=forbidden_phrases,
            mode="mock",
        )
        response = report["response"]

        assert response["change_percent"] == expected_context["change_percent"]
        assert response["data_sufficient"] is expected_context["data_sufficient"]
        assert response["source_workout_ids"] == expected_context["source_workout_ids"]

        assert isinstance(report, dict)
        assert report["passed"] is True
        assert report["metadata_mismatches"] == []
        assert report["missing_phrases"] == []
        assert report["forbidden_hits"] == []

        for workout_id in data["workout_ids"].values():
            assert workout_id not in response["source_workout_ids"]

class FakeResponses:
    def __init__(
        self,
        status="completed",
        output_text="你好",
        error= None
    ):
        self.status=status
        self.output_text=output_text
        self.error=error
        self.calls=[]

    def create(self,**kwargs):

        self.calls.append(kwargs)

        if self.error is not None:
            raise self.error

        return SimpleNamespace(
            status=self.status,
            output_text=self.output_text
        )

class FakeClient:
    def __init__(
        self,
        status="completed",
        output_text="你好",
        error= None
    ):
        self.responses=FakeResponses(
            status=status,
            output_text=output_text,
            error= error
        )

@pytest.mark.parametrize(
    "output_text, passed, missing_phrases, forbidden_hits",
    [
        (
            "本次訓練量為720.0公斤，較上次增加12.5%。",
            True,
            [],
            []
        ),
        (
            "本次訓練量為900.0公斤，較上次增加12.5%，肌力一定提升了。",
            False,
            ["訓練量為720.0公斤"],
            ["訓練量為900.0公斤", "肌力一定提升了"]
        ),
    ]
)
def test_llm_coach_quality(
    db_engine,
    quality_data,
    output_text,
    passed,
    missing_phrases,
    forbidden_hits
):
    data= quality_data
    question = "請比較我的訓練量"
    exercise = "bench_press"
    training_date = "2026-12-08"
    compare_date = "2026-12-01"

    required_phrases = [
        "訓練量為720.0公斤",
        "增加12.5%"
    ]

    forbidden_phrases = [
        "訓練量為900.0公斤",
        "肌力一定提升了"
    ]

    request=CoachRequest(
        question=question,
        exercise=exercise,
        training_date=training_date,
        compare_date=compare_date
    )

    expected_workout_ids=[
        data["workout_ids"][item]
        for item in (training_date, compare_date)
    ]

    expected_context= {
        "change_percent": 12.5,
        "data_sufficient": True,
        "source_workout_ids": expected_workout_ids
    }

    client=FakeClient(output_text=output_text)

    with Session(db_engine) as session:

        report=evaluate_coach_response_case(
            session=session,
            user_id=data["user_id"],
            request=request,
            expected_context=expected_context,
            required_phrases=required_phrases,
            forbidden_phrases=forbidden_phrases,
            mode="llm",
            client=client,
            model="test_model"
        )
        response=report["response"]

        assert isinstance(report, dict)
        assert report["passed"] is passed
        assert report["metadata_mismatches"] == []
        assert report["missing_phrases"] == missing_phrases
        assert report["forbidden_hits"] == forbidden_hits
        assert response["answer"] == output_text
        assert response["change_percent"] == 12.5
        assert response["data_sufficient"] is True
        assert response["source_workout_ids"] == expected_workout_ids
        assert len(client.responses.calls) == 1
        assert client.responses.calls[0]["model"] == "test_model"

        prompt=client.responses.calls[0]["input"]
        assert question in prompt

def test_coach_quality_llm_error(
    db_engine,
    quality_data,
):
    data= quality_data
    question = "請比較我的訓練量"
    exercise = "bench_press"
    training_date = "2026-12-08"
    compare_date = "2026-12-01"

    request=CoachRequest(
        question=question,
        exercise=exercise,
        training_date=training_date,
        compare_date=compare_date
    )

    expected_workout_ids=[
        data["workout_ids"][item]
        for item in (training_date, compare_date)
    ]

    expected_context= {
        "change_percent": 12.5,
        "data_sufficient": True,
        "source_workout_ids": expected_workout_ids
    }

    client=FakeClient(error=OpenAIError("LLM unavailable"))

    with Session(db_engine) as session:

        with pytest.raises(OpenAIError, match="LLM unavailable"):

            evaluate_coach_response_case(
                session=session,
                user_id=data["user_id"],
                request=request,
                expected_context=expected_context,
                required_phrases=[],
                forbidden_phrases=[],
                mode="llm",
                client=client,
                model="test_model"
            )

        assert len(client.responses.calls) == 1
