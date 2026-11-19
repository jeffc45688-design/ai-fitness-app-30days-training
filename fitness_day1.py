def validate_workout(weight_kg: int | float, reps: int) -> None:

   if not isinstance(weight_kg, (int,float))or isinstance(weight_kg, bool) or weight_kg <= 0 or weight_kg > 250 :
        raise ValueError("訓練重量必須大於 0 公斤且不超過 250 公斤")

   if type(reps) is not int or reps <= 0 or reps >= 100:
        raise ValueError("次數必須大於 0 小於 100次 ")


def add_workout(workouts: list[dict], workout: dict) -> list[dict]:

    weight_kg= workout["weight_kg"]
    reps=workout["reps"]

    validate_workout(weight_kg, reps)

    workouts.append(workout)

    return workouts


workout_ok={
    "date": "2026-01-01",
    "exercise": "bench_press",
    "weight_kg": 90.0,
    "sets": 3,
    "reps": 8,
}

workout_sets={
    "date": "2026-01-01",
    "exercise": "bench_press",
    "weight_kg": 90.0,
    "sets": 0,
    "reps": 8,
}

workout_reps={
    "date": "2026-01-01",
    "exercise": "bench_press",
    "weight_kg": 90.0,
    "sets": 3,
    "reps": -1,
}

workout_lists=[
    workout_ok,
    workout_sets,
    workout_reps
]


workouts: list[dict] = []

add_workout(workouts,workout_ok)

print(workouts)
print(type(workouts[0]))
print(len(workouts))
