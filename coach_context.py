from sqlalchemy.orm import Session

from service import (
    get_training_sets,
    validate_exercise,
    validate_training_date
)

def calculate_volume(workouts:list[dict]) ->float | None:

    if not workouts:
        return None

    return sum(
        (
            item["weight_kg"] * item["reps"]
            for item in workouts
        ),
        0.0
    )

def build_training_context(
    session: Session,
    user_id: int,
    exercise: str,
    training_date: str,
    compare_date: str | None = None,
) ->dict:

    compare_workouts_simple = []
    compare_volume = None
    change_percent = None
    workout_ids_co= []

    validate_training_date(training_date)

    if compare_date is not None:
        validate_training_date(compare_date)

        if compare_date >= training_date:
            raise ValueError("比較日期必須早於訓練日期")

    validate_exercise(exercise)

    training_workouts=get_training_sets(
        session=session,
        user_id=user_id,
        exercise=exercise,
        training_date=training_date
    )

    fields = [
        "workout_id",
        "set_number",
        "weight_kg",
        "reps"
    ]

    training_workouts_simple=[
        {
            key: item[key]
            for key in fields
        }
        for item in training_workouts
    ]
    workout_ids_tr=[item["workout_id"] for item in training_workouts]

    training_volume=calculate_volume(training_workouts)

    data_sufficient = training_volume is not None

    if compare_date is not None:
        compare_workouts=get_training_sets(
            session=session,
            user_id=user_id,
            exercise=exercise,
            training_date=compare_date
        )

        compare_workouts_simple=[
            {
                key: item[key]
                for key in fields
            }
            for item in compare_workouts
        ]
        workout_ids_co=[item["workout_id"] for item in compare_workouts]

        compare_volume=calculate_volume(compare_workouts)

        data_sufficient = (
            training_volume is not None
            and compare_volume is not None
        )

        if training_volume is not None and compare_volume is not None:

            total_compare_volume=training_volume - compare_volume
            change_percent=round((total_compare_volume / compare_volume)*100, 2)

    return {
        "exercise": exercise,
        "training_date": training_date,
        "compare_date": compare_date,
        "training_sets": training_workouts_simple,
        "compare_sets": compare_workouts_simple,
        "training_volume":training_volume,
        "compare_volume":compare_volume,
        "change_percent":change_percent,
        "data_sufficient":data_sufficient,
        "source_workout_ids":workout_ids_tr + workout_ids_co
    }
