import pytest

from fitness_day1 import add_workout, workout_ok, workout_reps, workout_sets


def test_valid_workout():
    workouts = []

    result = add_workout(workouts, workout_ok)

    assert len(workouts) == 1
    assert result[0] == workout_ok


def test_invalid_workout_sets():
    workouts = []

    with pytest.raises(ValueError):
        add_workout(workouts, workout_sets)

    assert workouts == []


def test_invalid_workout_reps():
    workouts = []

    with pytest.raises(ValueError):
        add_workout(workouts, workout_reps)

    assert workouts == []
