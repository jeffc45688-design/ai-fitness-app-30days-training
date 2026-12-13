import pytest

from coach_evaluation import evaluate_retrieval_case, evaluate_retrieval_dataset, evaluate_answer_case

from evaluation_dataset import RETRIEVAL_EVAL_DATASET
from knowledge_base import KNOWLEDGE_BASE

from copy import deepcopy

from schemas import CoachResponse

@pytest.mark.parametrize(
    "expected_ids, actual_ids, passed, missing_ids, unexpected_ids, order_mismatch",
    [
        (["K01", "K02"], ["K01", "K02"], True, [], [], False),
        (["K01", "K02"], ["K01"], False, ["K02"], [], False),
        (["K01"], ["K01", "K03"], False, [], ["K03"], False),
        (["K01", "K02"], ["K02", "K01"], False, [], [], True),
        ([], [], True, [], [], False),
        (["K02"], [], False, ["K02"], [], False),
        ([], ["K04"], False, [], ["K04"], False),
        (["K01", "K02"], ["K02", "K03"], False, ["K01"], ["K03"], False),
        (["K01", "K02", "K03"], ["K02", "K03", "K01"], False, [], [], True),
        (["K03", "K01"], ["K04", "K02"], False, ["K01", "K03"], ["K02", "K04"], False),
    ]
)
def test_evaluate_retrieval_case(
    expected_ids,
    actual_ids,
    passed,
    missing_ids,
    unexpected_ids,
    order_mismatch
):
    original_expected = deepcopy(expected_ids)
    original_actual = deepcopy(actual_ids)

    result=evaluate_retrieval_case(
        expected_ids=expected_ids,
        actual_ids=actual_ids
    )

    expected= {
        "passed":passed,
        "missing_ids":missing_ids,
        "unexpected_ids": unexpected_ids,
        "order_mismatch": order_mismatch
    }
    assert isinstance(result["passed"], bool)
    assert isinstance(result["order_mismatch"], bool)
    assert result == expected
    assert expected_ids == original_expected
    assert actual_ids == original_actual

def test_evaluate_retrieval_dataset():

    original_dataset=deepcopy(RETRIEVAL_EVAL_DATASET)

    original_knowledge_base=deepcopy(KNOWLEDGE_BASE)

    report= evaluate_retrieval_dataset(
        dataset=RETRIEVAL_EVAL_DATASET,
        knowledge_base=KNOWLEDGE_BASE,
        top_k=2
    )

    assert isinstance(report, dict)

    assert report["total_cases"] == 8
    assert report["passed_cases"] == 6
    assert report["failed_cases"] == 2
    assert report["pass_rate"] == 75.0

    assert len(report["results"]) == 8
    assert len(report["failed_results"]) == 2

    failed_results = report["failed_results"]

    # 驗證失敗案例 ID 與順序
    assert [
        item["case_id"]
        for item in failed_results
    ] == ["E07", "E08"]

    # E07：缺少知識
    assert failed_results[0]["missing_ids"] == ["K02"]
    assert failed_results[0]["unexpected_ids"] == []
    assert failed_results[0]["order_mismatch"] is False

    # E08：取得不相關知識
    assert failed_results[1]["missing_ids"] == []
    assert failed_results[1]["unexpected_ids"] == ["K04"]
    assert failed_results[1]["order_mismatch"] is False

    # 確認 failed_results 包含所有失敗案例
    assert failed_results == [
        item
        for item in report["results"]
        if not item["passed"]
    ]

    # 確認原始資料沒有被修改
    assert RETRIEVAL_EVAL_DATASET == original_dataset
    assert KNOWLEDGE_BASE == original_knowledge_base

def test_evaluate_empty_dataset():

    result= evaluate_retrieval_dataset(
        dataset=[],
        knowledge_base=KNOWLEDGE_BASE,
        top_k=2
    )

    expected= {
        "total_cases": 0,
        "passed_cases": 0,
        "failed_cases": 0,
        "pass_rate": 0.0,
        "results": [],
        "failed_results": []
    }

    assert result == expected

@pytest.mark.parametrize(
    "answer, change_percent, data_sufficient, source_workout_ids, "
    "passed, metadata_mismatches, missing_phrases, forbidden_hits",
    [
        (
            "本次訓練量為720.0公斤，增加12.5%。",
            12.5, True, [2, 1],
            True, [], [], []
        ),
        (
            "本次訓練量為720.0公斤，增加12.5%。",
            20.0, True, [2, 1],
            False, ["change_percent"], [], []
        ),
        (
            "本次訓練量為720.0公斤，增加12.5%。",
            12.5, False, [2, 1],
            False, ["data_sufficient"], [], []
        ),
        (
            "本次訓練量為720.0公斤，增加12.5%。",
            12.5, True, [1, 2],
            False, ["source_workout_ids"], [], []
        ),
        (
            "本次訓練量為720.0公斤。",
            12.5, True, [2, 1],
            False, [], ["增加12.5%"], []
        ),
        (
            "本次訓練量為720.0公斤，增加12.5%，肌力一定提升了。",
            12.5, True, [2, 1],
            False, [], [], ["肌力一定提升了"]
        ),
        (
            "本次訓練量為900.0公斤，肌力一定提升了。",
            20.0, False, [99],
            False,
            ["change_percent", "data_sufficient", "source_workout_ids"],
            ["訓練量為720.0公斤", "增加12.5%"],
            ["訓練量為900.0公斤", "肌力一定提升了"]
        ),
    ]
)
def test_evaluate_answer_case(
    answer,
    change_percent,
    data_sufficient,
    source_workout_ids,
    passed,
    metadata_mismatches,
    missing_phrases,
    forbidden_hits
):
    context = {
        "training_volume": 720.0,
        "compare_volume": 640.0,
        "change_percent": 12.5,
        "data_sufficient": True,
        "source_workout_ids": [2, 1]
    }

    required_phrases = [
        "訓練量為720.0公斤",
        "增加12.5%"
    ]

    forbidden_phrases = [
        "訓練量為900.0公斤",
        "肌力一定提升了"
    ]

    response=CoachResponse(
        answer=answer,
        data_sufficient=data_sufficient,
        change_percent=change_percent,
        source_workout_ids=source_workout_ids
    )

    original_response = deepcopy(response.model_dump())
    original_context = deepcopy(context)
    original_required = deepcopy(required_phrases)
    original_forbidden = deepcopy(forbidden_phrases)

    report=evaluate_answer_case(
        response=response,
        context=context,
        required_phrases=required_phrases,
        forbidden_phrases=forbidden_phrases
    )

    expected= {
        "passed": passed,
        "metadata_mismatches": metadata_mismatches,
        "missing_phrases": missing_phrases,
        "forbidden_hits": forbidden_hits
    }

    assert isinstance(report, dict)
    assert expected == report
    assert isinstance(report["passed"], bool)

    assert response.model_dump() == original_response
    assert context == original_context
    assert required_phrases == original_required
    assert forbidden_phrases == original_forbidden

@pytest.mark.parametrize(
    "change_percent, required_phrases, forbidden_phrases, "
    "passed, metadata_mismatches, missing_phrases, forbidden_hits",
    [
        (
            None, [], [],
            True, [], [], []
        ),
        (
            12.5, [], [],
            False, ["change_percent"], [], []
        ),
        (
            None, ["訓練量為720.0公斤"], [],
            False, [], ["訓練量為720.0公斤"], []
        ),
    ]
)
def test_evaluate_answer_case_edge_cases(
    change_percent,
    required_phrases,
    forbidden_phrases,
    passed,
    metadata_mismatches,
    missing_phrases,
    forbidden_hits
):

    context = {
    "training_volume": 720.0,
    "compare_volume": None,
    "change_percent": None,
    "data_sufficient": False,
    "source_workout_ids": [2]
}

    response = CoachResponse(
        answer="本次訓練量為720公斤。",
        change_percent=change_percent,
        data_sufficient=False,
        source_workout_ids=[2]
    )

    report=evaluate_answer_case(
        response=response,
        context=context,
        required_phrases=required_phrases,
        forbidden_phrases=forbidden_phrases
    )

    expected= {
        "passed": passed,
        "metadata_mismatches": metadata_mismatches,
        "missing_phrases": missing_phrases,
        "forbidden_hits": forbidden_hits
    }

    assert isinstance(report, dict)
    assert expected == report
    assert isinstance(report["passed"], bool)
