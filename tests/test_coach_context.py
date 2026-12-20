import pytest
from sqlalchemy.orm import Session

from coach_context import build_training_context, calculate_volume
from repository import create_user
from service import add_training_set


def test_calculate_volume_single():

    result = calculate_volume([{"weight_kg": 90.0, "reps": 8}])

    assert result == 720.0
    assert isinstance(result, float)


def test_calculate_volume_multiple():

    workouts = [
        {"weight_kg": 90.0, "reps": 8},
        {"weight_kg": 85.0, "reps": 10},
        {"weight_kg": 80.0, "reps": 12},
    ]

    result = calculate_volume(workouts)

    assert result == 2530.0
    assert isinstance(result, float)


def test_calculate_volume_empty():

    result = calculate_volume([])

    assert result is None


def test_build_training_context_single_date(db_engine):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        first_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-06",
        )
        workout_id_first = first_workout["workout_id"]

        second_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=2,
            weight_kg=85.0,
            reps=10,
            training_date="2026-12-06",
        )
        workout_id_second = second_workout["workout_id"]

        result = build_training_context(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            training_date="2026-12-06",
        )

        assert result["exercise"] == "bench_press"
        assert result["training_date"] == "2026-12-06"
        assert result["compare_date"] is None
        assert result["training_sets"] == [
            {
                "workout_id": workout_id_first,
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 8,
            },
            {
                "workout_id": workout_id_second,
                "set_number": 2,
                "weight_kg": 85.0,
                "reps": 10,
            },
        ]
        assert result["compare_sets"] == []
        assert result["training_volume"] == 1570.0
        assert result["compare_volume"] is None
        assert result["change_percent"] is None
        assert result["data_sufficient"] is True
        assert result["source_workout_ids"] == [workout_id_first, workout_id_second]


def test_build_training_context_compare(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        first_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=80.0,
            reps=8,
            training_date="2026-12-01",
        )
        workout_id_first = first_workout["workout_id"]

        second_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=2,
            weight_kg=80.0,
            reps=8,
            training_date="2026-12-01",
        )
        workout_id_second = second_workout["workout_id"]

        third_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-06",
        )
        workout_id_third = third_workout["workout_id"]

        fourth_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=2,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-06",
        )
        workout_id_fourth = fourth_workout["workout_id"]

        result = build_training_context(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01",
        )

        expected = {
            "exercise": "bench_press",
            "training_date": "2026-12-06",
            "compare_date": "2026-12-01",
            "training_sets": [
                {
                    "workout_id": workout_id_third,
                    "set_number": 1,
                    "weight_kg": 90.0,
                    "reps": 8,
                },
                {
                    "workout_id": workout_id_fourth,
                    "set_number": 2,
                    "weight_kg": 90.0,
                    "reps": 8,
                },
            ],
            "compare_sets": [
                {
                    "workout_id": workout_id_first,
                    "set_number": 1,
                    "weight_kg": 80.0,
                    "reps": 8,
                },
                {
                    "workout_id": workout_id_second,
                    "set_number": 2,
                    "weight_kg": 80.0,
                    "reps": 8,
                },
            ],
            "training_volume": 1440.0,
            "compare_volume": 1280.0,
            "change_percent": 12.5,
            "data_sufficient": True,
            "source_workout_ids": [
                workout_id_third,
                workout_id_fourth,
                workout_id_first,
                workout_id_second,
            ],
        }

        assert result == expected


def test_build_training_context_same_volume(db_engine):

    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        first_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-01",
        )
        workout_id_first = first_workout["workout_id"]

        second_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=80.0,
            reps=9,
            training_date="2026-12-06",
        )
        workout_id_second = second_workout["workout_id"]

        result = build_training_context(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01",
        )

        expected = {
            "exercise": "bench_press",
            "training_date": "2026-12-06",
            "compare_date": "2026-12-01",
            "training_sets": [
                {
                    "workout_id": workout_id_second,
                    "set_number": 1,
                    "weight_kg": 80.0,
                    "reps": 9,
                },
            ],
            "compare_sets": [
                {
                    "workout_id": workout_id_first,
                    "set_number": 1,
                    "weight_kg": 90.0,
                    "reps": 8,
                }
            ],
            "training_volume": 720.0,
            "compare_volume": 720.0,
            "change_percent": 0.0,
            "data_sufficient": True,
            "source_workout_ids": [
                workout_id_second,
                workout_id_first,
            ],
        }

        assert result == expected
        assert isinstance(result["change_percent"], float)


def test_build_training_context_decreased_volume(db_engine):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        first_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=100.0,
            reps=8,
            training_date="2026-12-01",
        )
        workout_id_first = first_workout["workout_id"]

        second_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-06",
        )
        workout_id_second = second_workout["workout_id"]

        result = build_training_context(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01",
        )

        expected = {
            "exercise": "bench_press",
            "training_date": "2026-12-06",
            "compare_date": "2026-12-01",
            "training_sets": [
                {
                    "workout_id": workout_id_second,
                    "set_number": 1,
                    "weight_kg": 90.0,
                    "reps": 8,
                },
            ],
            "compare_sets": [
                {
                    "workout_id": workout_id_first,
                    "set_number": 1,
                    "weight_kg": 100.0,
                    "reps": 8,
                }
            ],
            "training_volume": 720.0,
            "compare_volume": 800.0,
            "change_percent": -10.0,
            "data_sufficient": True,
            "source_workout_ids": [
                workout_id_second,
                workout_id_first,
            ],
        }

        assert result == expected


def test_build_training_context_missing_compare_data(db_engine):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        training_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-06",
        )
        tra_workout_id = training_workout["workout_id"]

        result = build_training_context(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01",
        )

        expected = {
            "exercise": "bench_press",
            "training_date": "2026-12-06",
            "compare_date": "2026-12-01",
            "training_sets": [
                {
                    "workout_id": tra_workout_id,
                    "set_number": 1,
                    "weight_kg": 90.0,
                    "reps": 8,
                },
            ],
            "compare_sets": [],
            "training_volume": 720.0,
            "compare_volume": None,
            "change_percent": None,
            "data_sufficient": False,
            "source_workout_ids": [
                tra_workout_id,
            ],
        }

        assert result == expected


def test_build_training_context_missing_training_data(db_engine):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        compare_workout = add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=80.0,
            reps=8,
            training_date="2026-12-01",
        )
        com_workout_id = compare_workout["workout_id"]

        result = build_training_context(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01",
        )

        expected = {
            "exercise": "bench_press",
            "training_date": "2026-12-06",
            "compare_date": "2026-12-01",
            "training_sets": [],
            "compare_sets": [
                {
                    "workout_id": com_workout_id,
                    "set_number": 1,
                    "weight_kg": 80.0,
                    "reps": 8,
                },
            ],
            "training_volume": None,
            "compare_volume": 640.0,
            "change_percent": None,
            "data_sufficient": False,
            "source_workout_ids": [
                com_workout_id,
            ],
        }

        assert result == expected


@pytest.mark.parametrize("compare_date", [None, "2026-12-01"])
def test_build_training_context_no_data(db_engine, compare_date):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        result = build_training_context(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date=compare_date,
        )

        expected = {
            "exercise": "bench_press",
            "training_date": "2026-12-06",
            "compare_date": compare_date,
            "training_sets": [],
            "compare_sets": [],
            "training_volume": None,
            "compare_volume": None,
            "change_percent": None,
            "data_sufficient": False,
            "source_workout_ids": [],
        }

        assert result == expected


def test_build_training_context_data_isolation(db_engine):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_b = create_user(session=session, name="小華")
        user_id = user.user_id
        user_b_id = user_b.user_id

        session.commit()

        user_workouts = [
            {
                "user_id": user_id,
                "exercise": "bench_press",
                "set_number": 2,
                "weight_kg": 85.0,
                "reps": 10,
                "training_date": "2026-12-06",
            },
            {
                "user_id": user_id,
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 90.0,
                "reps": 8,
                "training_date": "2026-12-06",
            },
            {
                "user_id": user_id,
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 80.0,
                "reps": 8,
                "training_date": "2026-12-01",
            },
            {
                "user_id": user_id,
                "exercise": "squat",
                "set_number": 1,
                "weight_kg": 120.0,
                "reps": 6,
                "training_date": "2026-12-06",
            },
            {
                "user_id": user_id,
                "exercise": "squat",
                "set_number": 1,
                "weight_kg": 110.0,
                "reps": 6,
                "training_date": "2026-12-01",
            },
            {
                "user_id": user_id,
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 100.0,
                "reps": 8,
                "training_date": "2026-12-03",
            },
        ]

        user_b_workouts = [
            {
                "user_id": user_b_id,
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 200.0,
                "reps": 5,
                "training_date": "2026-12-06",
            },
            {
                "user_id": user_b_id,
                "exercise": "bench_press",
                "set_number": 1,
                "weight_kg": 180.0,
                "reps": 5,
                "training_date": "2026-12-01",
            },
        ]
        workout_items = [
            add_training_set(session=session, **item) for item in user_workouts
        ]

        workout_id_1 = workout_items[1]["workout_id"]
        workout_id_2 = workout_items[0]["workout_id"]
        workout_id_3 = workout_items[2]["workout_id"]

        for item in user_b_workouts:
            add_training_set(session=session, **item)

        result = build_training_context(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01",
        )

        expected = {
            "exercise": "bench_press",
            "training_date": "2026-12-06",
            "compare_date": "2026-12-01",
            "training_sets": [
                {
                    "workout_id": workout_id_1,
                    "set_number": 1,
                    "weight_kg": 90.0,
                    "reps": 8,
                },
                {
                    "workout_id": workout_id_2,
                    "set_number": 2,
                    "weight_kg": 85.0,
                    "reps": 10,
                },
            ],
            "compare_sets": [
                {
                    "workout_id": workout_id_3,
                    "set_number": 1,
                    "weight_kg": 80.0,
                    "reps": 8,
                },
            ],
            "training_volume": 1570.0,
            "compare_volume": 640.0,
            "change_percent": 145.31,
            "data_sufficient": True,
            "source_workout_ids": [workout_id_1, workout_id_2, workout_id_3],
        }

        assert result == expected


@pytest.mark.parametrize(
    "exercise,training_date,compare_date",
    [
        ("bench_press", "2026-02-30", None),
        ("bench_press", "2026-12-6", None),
        ("bench_press", "2026-12-06", "2026-02-30"),
        ("bench_press", "2026-12-06", "2026-12-1"),
        ("bench_press", "2026-12-06", "2026-12-06"),
        ("bench_press", "2026-12-06", "2026-12-07"),
        ("  ", "2026-12-06", None),
    ],
)
def test_build_training_context_invalid_input(
    db_engine, exercise, training_date, compare_date
):
    with Session(db_engine) as session:
        user = create_user(session=session, name="小明")
        user_id = user.user_id

        session.commit()

        with pytest.raises(ValueError):
            build_training_context(
                session=session,
                user_id=user_id,
                exercise=exercise,
                training_date=training_date,
                compare_date=compare_date,
            )
