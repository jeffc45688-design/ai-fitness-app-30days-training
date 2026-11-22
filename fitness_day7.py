from fitness_day2 import workout
from fitness_day3 import get_sets

def total_kg(
    workout: dict,
    date,
    exercise
) -> int | float:
    total_volume=0

    for item in workout[date][exercise]:
        total= item["weight_kg"] * item["reps"]

        total_volume += total

    return total_volume

def compare_training_volume(
    workout: dict,
    date_before: str,
    date_after: str,
    exercise: str,
) -> dict:

    before: list[dict]=get_sets(workout, date_before, exercise)
    if before == []:
        raise ValueError("找不到該日期或動作")
    after: list[dict]=get_sets(workout, date_after,exercise)
    if after == []:
        raise ValueError("找不到該日期或動作")

    total_before=total_kg(workout, date_before, exercise)

    total_after=total_kg(workout, date_after, exercise)

    change_kg=total_after - total_before

    def trend(change_kg : int | float) -> str:
        if change_kg >0:
            return "increase"

        elif change_kg <0:
            return "decrease"

        else:
            return "same"


    return {
        "before_volume_kg":total_before,
        "after_volume_kg":total_after,
        "change_kg":change_kg,
        "trend":trend(change_kg)
    }

if __name__ == "__main__":
    result=compare_training_volume(workout, "2026-11-17", "2026-11-24", "bench_press")
    print(result)

    try:
        result=compare_training_volume(workout, "2026-11-18", "2026-11-24", "bench_press")

    except ValueError as e:
        print(e)
