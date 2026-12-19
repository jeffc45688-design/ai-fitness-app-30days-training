import pytest

from pydantic import ValidationError
from schemas import CoachRequest, CoachResponse



def test_coach_request_valid():
    data = {
        "question": "我的臥推有進步嗎？",
        "exercise": "bench_press",
        "training_date": "2026-12-06",
        "compare_date": "2026-12-01"
    }
    result=CoachRequest(**data)

    result_dict=result.model_dump()

    assert isinstance(result, CoachRequest)
    assert result_dict == data

def test_coach_request_optional_compare_date():
    data= {
        "question": "我的臥推有進步嗎？",
        "exercise": "bench_press",
        "training_date": "2026-12-06",
        "compare_date": None
    }
    result=CoachRequest(**data)

    assert isinstance(result, CoachRequest)
    assert result.model_dump() == data

    data_a= {
        "question": "我的臥推有進步嗎？",
        "exercise": "bench_press",
        "training_date": "2026-12-06",
    }

    result_a=CoachRequest(**data_a)

    assert isinstance(result_a, CoachRequest)
    assert result_a.model_dump() == data

def test_coach_request_strip_whitespace():
    data = {
        "question": "  我的臥推有進步嗎？  ",
        "exercise": "  bench_press  ",
        "training_date": "  2026-12-06  ",
        "compare_date": "  2026-12-01  "
    }

    data_a= {
        "question": "我的臥推有進步嗎？",
        "exercise": "bench_press",
        "training_date": "2026-12-06",
        "compare_date": "2026-12-01"
    }


    result=CoachRequest(**data)

    assert isinstance(result, CoachRequest)
    assert result.model_dump() == data_a

def test_coach_request_max_length():

    data= {
        "question": "a" * 500,
        "exercise": "bench_press",
        "training_date": "2026-12-06",
        "compare_date": "2026-12-01"
    }

    result=CoachRequest(**data)

    assert isinstance(result, CoachRequest)
    assert result.model_dump() == data
    assert len(result.question) == 500

@pytest.mark.parametrize(
    "field, invalid_value, error_type",
    [
        ("question","", "string_too_short"),
        ("question","  ", "string_too_short"),
        ("question","a" * 501, "string_too_long"),
        ("question",123, "string_type"),
        ("exercise","  ", "string_too_short"),
        ("training_date","", "string_too_short"),
        ("compare_date", "  ", "string_too_short"),
        ("compare_date", 123, "string_type")
    ]
)

def test_coach_request_invalid(
    field,
    invalid_value,
    error_type
):
    data = {
        "question": "我的臥推有進步嗎？",
        "exercise": "bench_press",
        "training_date": "2026-12-06"
    }

    data[field]= invalid_value

    with pytest.raises(ValidationError) as exc:
        CoachRequest(**data)

    assert exc.value.errors()[0]["loc"] == (field,)
    assert exc.value.errors()[0]["type"] == error_type

def test_coach_request_missing_field():

    data = {
        "exercise": "bench_press",
        "training_date": "2026-12-06",
        "compare_date": "2026-12-01"
    }

    with pytest.raises(ValidationError) as exc:
        CoachRequest(**data)

    assert exc.value.errors()[0]["loc"] == ("question",)
    assert exc.value.errors()[0]["type"] == "missing"

def test_coach_request_extra_field():
    data = {
        "question": "我的臥推有進步嗎？",
        "exercise": "bench_press",
        "training_date": "2026-12-06",
        "compare_date": "2026-12-01",
        "user_id": 999
    }

    with pytest.raises(ValidationError) as exc:
            CoachRequest(**data)

    assert exc.value.errors()[0]["loc"] == ("user_id",)
    assert exc.value.errors()[0]["type"] == "extra_forbidden"
 # exc.value                     ValidationError 例外物件
 # exc.value.errors()            list[dict]
 # exc.value.errors()[0]["loc"]  tuple

def test_coach_response_valid():
    data = {
        "answer": "你的臥推訓練量提升了11.11%。",
        "data_sufficient": True,
        "change_percent": 11.11,
        "source_workout_ids": [1, 2, 3, 4, 5, 6]
    }

    result=CoachResponse(**data)

    assert isinstance(result, CoachResponse)
    assert result.model_dump() == data

@pytest.mark.parametrize(
        "value",
        [[], [1]]
)
def test_coach_response_insufficient_data(value):

    data = {
        "answer": "目前沒有足夠的訓練紀錄。",
        "data_sufficient": False,
        "change_percent": None,
        "source_workout_ids": []
    }

    data["source_workout_ids"]= value

    result=CoachResponse(**data)

    assert isinstance(result, CoachResponse)
    assert result.model_dump() == data

@pytest.mark.parametrize(
        "value",
        [0.0, None]
)
def test_coach_response_change_percent(value):
    data = {
        "answer": "以下是你的訓練分析結果。",
        "data_sufficient": True,
        "change_percent": None,
        "source_workout_ids": [1,2,3,4]
    }

    data["change_percent"] = value

    result=CoachResponse(**data)

    if value is None:
        assert result.change_percent is None
    else:
        assert result.change_percent == 0.0
        assert isinstance(result.change_percent, float)

    assert isinstance(result, CoachResponse)
    assert result.model_dump() == data

def test_coach_response_strip_whitespace():
    data = {
        "answer": "  你的訓練表現有所進步。  ",
        "data_sufficient": True,
        "change_percent": 11.11,
        "source_workout_ids": [1,2,3,4]
    }

    expected={
        **data,
        "answer": "你的訓練表現有所進步。"
    }

    result=CoachResponse(**data)

    assert isinstance(result, CoachResponse)
    assert result.model_dump() == expected

@pytest.mark.parametrize(
    "field, invalid_value, expected_loc, error_type",
    [
        ("answer", "", ("answer",), "string_too_short"),
        ("answer", "  ", ("answer",), "string_too_short"),
        ("answer", 123, ("answer",), "string_type"),
        ("data_sufficient",	"True",	("data_sufficient",), "bool_type"),
        ("data_sufficient",	1, ("data_sufficient",), "bool_type"),
        ("change_percent", "11.11",	("change_percent",), "float_type"),
        ("source_workout_ids", ["1", 2],	("source_workout_ids", 0 ), "int_type"),
        ("source_workout_ids", [True, 2],	("source_workout_ids", 0 ), "int_type"),
        ("source_workout_ids", "1",	("source_workout_ids",), "list_type"),
    ]
)
def test_coach_response_invalid(
    field,
    invalid_value,
    expected_loc,
    error_type
):
    data = {
        "answer": "目前沒有足夠的訓練紀錄。",
        "data_sufficient": True,
        "change_percent": None,
        "source_workout_ids": [1,2,3,4]
    }
    data[field]= invalid_value

    with pytest.raises(ValidationError) as exc:
        CoachResponse(**data)

    assert exc.value.errors()[0]["loc"] == expected_loc
    assert exc.value.errors()[0]["type"] == error_type

def test_coach_response_missing_field():
    data = {
        "answer": "  你的訓練表現有所進步。  ",
        "data_sufficient": True,
        "source_workout_ids": [1,2,3,4]
    }

    with pytest.raises(ValidationError) as exc:
        CoachResponse(**data)

    assert exc.value.errors()[0]["loc"] == ("change_percent",)
    assert exc.value.errors()[0]["type"] == "missing"

def test_coach_response_extra_field():
    data = {
        "answer": "目前沒有足夠的訓練紀錄。",
        "data_sufficient": True,
        "change_percent": None,
        "source_workout_ids": [1,2,3,4],
        "internal_prompt": "這是不應回傳的內部資訊"
    }

    with pytest.raises(ValidationError) as exc:
        CoachResponse(**data)

    assert exc.value.errors()[0]["loc"] == ("internal_prompt",)
    assert exc.value.errors()[0]["type"] == "extra_forbidden"

@pytest.mark.parametrize(
    "field_name, value, expected",
    [
        ("question", "a", "a"),
        ("question", "a" * 500, "a" * 500),
        ("question", "  我的臥推有進步嗎？  ", "我的臥推有進步嗎？"),
        ("question", "  " + "a" * 500 + "  ", "a" * 500),
        ("exercise", "a", "a"),
        ("exercise", "a" * 50, "a" * 50),
        ("exercise", "  bench_press  ", "bench_press"),
    ]
)

def test_coach_request_valid_text_length(
    field_name,
    value,
    expected
):
    data= {
        "question": "我的臥推有進步嗎",
        "exercise": "bench_press",
        "training_date": "2026-12-08",
        "compare_date": "2026-12-01"
    }

    data[field_name]= value

    request=CoachRequest(**data)

    assert isinstance(request, CoachRequest)
    assert getattr(request, field_name) == expected


@pytest.mark.parametrize(
    "field_name, value",
    [
        ("question", "a" * 501),
        ("question", ""),
        ("question", "   "),
        ("exercise", "a" * 51),
        ("exercise", ""),
        ("exercise", "   "),
    ]
)
def test_coach_request_invalid_text_length(
    field_name,
    value
):
    data = {
        "question": "我的臥推有進步嗎",
        "exercise": "bench_press",
        "training_date": "2026-12-08",
        "compare_date": "2026-12-01"
    }

    data[field_name] = value

    with pytest.raises(ValidationError):
        CoachRequest(**data)
