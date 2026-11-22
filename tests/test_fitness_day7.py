from fitness_day2 import workout
from fitness_day7 import compare_training_volume
from fitness_day4 import delete_set

import pytest

from copy import deepcopy

def sample_workout() ->dict:
   workout_new=deepcopy(workout)

   return workout_new


def test_invalid_date():
    workout=sample_workout()

    with pytest.raises(ValueError, match="找不到該日期或動作"):
        compare_training_volume(workout,"2026-11-17", "2026-11-25", "bench_press")

    with pytest.raises(ValueError, match="找不到該日期或動作"):
        compare_training_volume(workout,"2026-11-18", "2026-11-24", "bench_press")

def test_invalid_exercise():
    workout=sample_workout()

    with pytest.raises(ValueError, match="找不到該日期或動作"):
        compare_training_volume(workout,"2026-11-17", "2026-11-24", "squate")

def test_valid_compare():
    workout=sample_workout()

    result=compare_training_volume(workout, "2026-11-17", "2026-11-24", "bench_press")

    assert result["before_volume_kg"] == 2290
    assert result["after_volume_kg"] == 2107.5
    assert result["change_kg"] == -182.5
    assert result["trend"] == "decrease"

def test_different_sets():
    workout=sample_workout()
    before=deepcopy(workout)

    delete_set(workout, "2026-11-17", "bench_press", 2)

    result=compare_training_volume(workout, "2026-11-17", "2026-11-24", "bench_press")

    assert before != workout

    assert result["before_volume_kg"] == 1440
    assert result["after_volume_kg"] == 2107.5
    assert result["change_kg"] == 667.5
    assert result["trend"] == "increase"

def test_same_volume():
    workout={
        "first":{
            "exercise":[
                {
                    "weight_kg":50,
                    "reps":10
                }
            ]
        },
        "second":{
            "exercise":[
                {
                    "weight_kg":50,
                    "reps":10
                }
            ]
        }
    }

    result=compare_training_volume(workout, "first", "second", "exercise")

    assert result["before_volume_kg"] == 500
    assert result["after_volume_kg"] == 500
    assert result["change_kg"] == 0
    assert result["trend"] == "same"

def test_compare_does_not_modify_workout():
    workout = sample_workout()

    before = deepcopy(workout)

    result=compare_training_volume(workout, "2026-11-17", "2026-11-24", "bench_press")

    assert workout == before
