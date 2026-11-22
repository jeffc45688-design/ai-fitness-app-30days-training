from fitness_day2 import workout

def add_set(
    workout: dict,
    date: str,
    exercise: str,
    weight_kg: float,
    reps: int
) -> None:

    new_set={
        "weight_kg": weight_kg,
        "reps":reps
    }

    if  not isinstance(weight_kg, float) or weight_kg <= 0 or weight_kg > 250:
        raise ValueError("訓練重量必須大於 0 公斤且不超過 250 公斤")

    if type(reps) is not int or reps <= 0 or reps >= 100:
            raise ValueError("次數必須大於 0 小於 100次 ")

    if date not in workout:  #in用在dict是檢查字典的key
        workout[date]={}
    #  dict 加入新的key value用 = ,list 用 append
    if exercise not in workout[date]:
        workout[date][exercise]=[]

    workout[date][exercise].append(new_set)

def get_sets(
    workout: dict,
    date: str,
    exercise: str,
) -> list[dict]:

    if date not in workout or exercise not in workout[date]:
        return []

    result=workout[date][exercise]

    return result

if __name__ == "__main__":

    add_set(workout, "2026-11-17", "bench_press", 80.0, 12)

    print(workout)
    print(len(workout["2026-11-17"]["bench_press"]))
    print(workout["2026-11-17"]["bench_press"][3])

    add_set(workout, "2026-11-17", "squat", 100.0, 8)

    print(len(workout["2026-11-17"]["squat"]))

    add_set(workout, "2026-11-25", "deadlift", 120.0, 5)

    print(len(workout["2026-11-25"]["deadlift"]))

    # 測試 1：查詢存在的日期與動作
    result1 = get_sets(
        workout,
        "2026-11-25",
        "deadlift"
    )

    print(result1)


    # 測試 2：查詢不存在的日期
    result2= get_sets(
        workout,
        "2026-12-01",
        "bench_press"
    )

    print(result2)


    # 測試 3：查詢存在日期，但不存在的動作
    result3 = get_sets(
        workout,
        "2026-11-17",
        "lat_pulldown"
    )

    print(result3)
