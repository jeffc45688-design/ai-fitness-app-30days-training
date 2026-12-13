from knowledge_retriever import retrieve_relevant_knowledge

from schemas import CoachResponse

def evaluate_retrieval_case(
    expected_ids: list[str],
    actual_ids: list[str]
) -> dict:

    expected=set(expected_ids)
    actual=set(actual_ids)

    missing_ids = sorted(expected - actual)
    unexpected_ids = sorted(actual - expected)

    return {
        "passed": expected_ids == actual_ids,
        "missing_ids":missing_ids,
        "unexpected_ids": unexpected_ids,
        "order_mismatch": expected == actual and expected_ids != actual_ids
    }


def evaluate_retrieval_dataset(
    dataset: list[dict],
    knowledge_base: list[dict],
    top_k: int =2 ,
) -> dict:

    passed_cases= 0
    results=[]
    failed_results= []

    for item in dataset:

        top_k_results= retrieve_relevant_knowledge(
            question= item["question"],
            knowledge_base=knowledge_base,
            top_k=top_k
        )

        actual_ids=[chunk["chunk_id"] for chunk in top_k_results]
        expected_ids=item["expected_ids"]

        eval_results=evaluate_retrieval_case(
            expected_ids=expected_ids,
            actual_ids=actual_ids
        )
        result={
            "case_id": item["case_id"],
            "question": item["question"],
            "expected_ids": expected_ids,
            "actual_ids": actual_ids,
            **eval_results
        }

        results.append(result)

        if eval_results["passed"] is True:
            passed_cases += 1

        else:
            failed_results.append(result)

    pass_rate=round(passed_cases / len(dataset) * 100, 2) if dataset else 0.0

    return {
        "total_cases": len(dataset),
        "passed_cases": passed_cases,
        "failed_cases": len(failed_results),
        "pass_rate":pass_rate,
        "results": results,
        "failed_results": failed_results
    }

def evaluate_answer_case(
    response: CoachResponse,
    context: dict,
    required_phrases: list[str],
    forbidden_phrases: list[str]
) ->dict:

    metadata_mismatches= []

    if response.change_percent != context["change_percent"]:
        metadata_mismatches.append("change_percent")

    if response.data_sufficient != context["data_sufficient"]:
        metadata_mismatches.append("data_sufficient")

    if response.source_workout_ids != context["source_workout_ids"]:
        metadata_mismatches.append("source_workout_ids")

    missing_phrases=[
        re_phrase
        for re_phrase in required_phrases
        if re_phrase not in response.answer

    ]

    forbidden_hits=[
        for_phrase
        for for_phrase in forbidden_phrases
        if for_phrase in response.answer
    ]

    return  {
        "passed": not metadata_mismatches and not missing_phrases and not forbidden_hits,
        "metadata_mismatches": metadata_mismatches,
        "missing_phrases": missing_phrases,
        "forbidden_hits": forbidden_hits
    }
