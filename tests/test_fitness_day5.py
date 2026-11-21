from fitness_day4 import update_set, delete_set
import pytest
from copy import deepcopy

def sample_workout():
    return {
        "2026-11-17":{
            "bench_press":[
                {
                    "weight_kg":90,
                    "reps":8
                },
                {
                    "weight_kg":90,
                    "reps":8
                },
                {
                    "weight_kg":85,
                    "reps":10
                }
            ]
        }
    }

def test_valid_update_set():
    workout=sample_workout()

    before=deepcopy(workout)
    update_set(
        workout,
        "2026-11-17",
        "bench_press",
        1,
        100,
        5
    )
    assert before != workout
    assert before["2026-11-17"]["bench_press"][2] == workout["2026-11-17"]["bench_press"][2]
    assert before["2026-11-17"]["bench_press"][0] == workout["2026-11-17"]["bench_press"][0]
    assert workout["2026-11-17"]["bench_press"][1]["weight_kg"] == 100
    assert workout["2026-11-17"]["bench_press"][1]["reps"] == 5
    assert len(workout["2026-11-17"]["bench_press"]) == 3

def test_valid_delete_set():
    workout=sample_workout()

    before=deepcopy(workout)

    delete_set(
        workout,
        "2026-11-17",
        "bench_press",
        2
    )

    assert workout != before
    assert before["2026-11-17"]["bench_press"][0] == workout["2026-11-17"]["bench_press"][0]
    assert before["2026-11-17"]["bench_press"][1] == workout["2026-11-17"]["bench_press"][1]
    assert len(workout["2026-11-17"]["bench_press"]) == 2

def test_update_invalid_weight():
    workout=sample_workout()

    before=deepcopy(workout)

    with pytest.raises(ValueError, match= "訓練重量必須大於 0 公斤且不超過 250 公斤"):
        update_set(
            workout,
            "2026-11-17",
            "bench_press",
            1,
            -50,
            5
        )

    assert workout == before

def test_update_missing_date():
    workout=sample_workout()

    before=deepcopy(workout)

    with pytest.raises(ValueError, match= "找不到該日期"):
        update_set(
            workout,
            "2026-11-18",
            "bench_press",
            1,
            100,
            5
        )

    assert workout == before

def test_delete_invalid_index():
    workout=sample_workout()

    before=deepcopy(workout)

    with pytest.raises(ValueError, match= "組別索引不合法"):
        delete_set(
            workout,
            "2026-11-17",
            "bench_press",
            -1
        )

    assert workout == before
