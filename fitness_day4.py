from fitness_day2 import workout
from fitness_day1 import validate_workout

from copy import deepcopy

def update_set(
    workout: dict,
    date: str,
    exercise: str,
    index_set: int,   #1
    weight_kg: float,
    reps: int
) ->None:

    validate_workout(weight_kg, reps)

    # new_set={
    #     "weight_kg":weight_kg,
    #     "reps":reps
    # }

    # workout[date][exercise].pop(index_set)

    # workout[date][exercise].insert(index_set, new_set)
    if date not in workout:
        raise ValueError(f"找不到該日期:{date}")

    if exercise not in workout[date]:
        raise ValueError(f"找不到該動作:{exercise}")

    if type(index_set) is not int or index_set < 0 or index_set >= len(workout[date][exercise]):
        raise ValueError("組別索引不合法")

    workout[date][exercise][index_set]["weight_kg"]=weight_kg
    workout[date][exercise][index_set]["reps"]=reps

update_set(workout, "2026-11-17", "bench_press", 1, 92.5, 7)
print(workout)

def delete_set(
    workout: dict,
    date: str,
    exercise: str,
    index_set: int
) -> None:

    if date not in workout:
        raise ValueError(f"找不到該日期:{date}")

    if exercise not in workout[date]:
        raise ValueError(f"找不到該動作:{exercise}")

    if type(index_set) is not int or index_set < 0 or index_set >= len(workout[date][exercise]):
        raise ValueError("組別索引不合法")

    workout[date][exercise].pop(index_set)

delete_set(workout, "2026-11-17", "bench_press", 2)
print(workout)

before = deepcopy(workout)

try:
    update_set(
        workout,
        "2026-11-17",
        "bench_press",
        1,
        50,
        100
    )
except ValueError as e:
    print("成功阻止錯誤操作：", e)

print("資料沒有改變：", workout == before)
