workout = {
    "2026-11-17": {
        "bench_press": [
            {"weight_kg": 90, "reps": 8},
            {"weight_kg": 90, "reps": 8},
            {"weight_kg": 85, "reps": 10},
        ],
        "incline_dumbbell_press": [
            {"weight_kg": 32, "reps": 10},
            {"weight_kg": 32, "reps": 9},
        ],
    },
    "2026-11-24": {
        "bench_press": [
            {
                "weight_kg": 92.5,
                "reps": 8,
            },
            {"weight_kg": 92.5, "reps": 7},
            {"weight_kg": 90, "reps": 8},
        ]
    },
}

if __name__ == "__main__":
    print(workout["2026-11-17"]["bench_press"][0]["weight_kg"])
    print(workout["2026-11-24"]["bench_press"][0]["weight_kg"])
    print(workout["2026-11-24"]["bench_press"][1]["reps"])
