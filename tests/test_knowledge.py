import pytest

from copy import deepcopy
from knowledge_retriever import retrieve_relevant_knowledge
from knowledge_base import KNOWLEDGE_BASE

@pytest.mark.parametrize(
    "question, top_k, expected",
    [
        ("訓練量增加代表肌力進步嗎？", 2, [("K02", 2), ("K01", 1)]),
        ("訓練量增加代表肌力進步嗎？", 1, [("K02", 2)]),
        ("訓練量與肌力", 2, [("K01", 1), ("K02", 1)]),
        ("肌力肌力肌力", 2, [("K02", 1)]),
        ("VOLUME", 10, [("K01", 1)]),
        ("今天天氣如何？", 2, []),
    ]
)
def test_retrieve_relevant_knowledge(
    question,
    top_k,
    expected
):

    knowledge_base=KNOWLEDGE_BASE[::-1]

    top_results= retrieve_relevant_knowledge(
        question=question,
        knowledge_base=knowledge_base,
        top_k=top_k
    )

    results= [
        (item["chunk_id"], item["score"])
        for item in top_results
    ]

    assert isinstance(top_results, list)
    assert expected == results

def test_retrieve_duplicate_keywords():

    knowledge_base = [
        {
            "chunk_id": "K01",
            "title": "訓練量計算",
            "text": "重量乘以次數後加總。",
            "keywords": ["volume", "VOLUME", "Volume"]
        }
    ]

    original = deepcopy(knowledge_base)

    question = "VOLUME volume volume"

    top_results= retrieve_relevant_knowledge(
            question=question,
            knowledge_base=knowledge_base,
            top_k=2
        )

    expected= [
        {
            "chunk_id": "K01",
            "title": "訓練量計算",
            "text": "重量乘以次數後加總。",
            "score": 1
        }
    ]
    assert expected == top_results
    assert knowledge_base == original

@pytest.mark.parametrize(
    "question, top_k, expected",
    [
        ("", 2, "問題不能為空白"),
        ("  ", 2, "問題不能為空白"),
        (None, 2, "問題不能為空白"),
        ("訓練量", 0, "top_k 必須為正整數"),
        ("訓練量", -1, "top_k 必須為正整數"),
        ("訓練量", True, "top_k 必須為正整數"),
        ("訓練量", 1.5, "top_k 必須為正整數"),
    ]
)
def test_retrieve_invalid_input(
    question,
    top_k,
    expected,
):

    with pytest.raises(ValueError, match= expected):
        retrieve_relevant_knowledge(
            question=question,
            knowledge_base=KNOWLEDGE_BASE,
            top_k=top_k
        )
