from schemas import CoachResponse


def generate_mock_response(context: dict) -> CoachResponse:

    compare_date = context["compare_date"]
    training_volume = context["training_volume"]
    compare_volume = context["compare_volume"]
    change_percent = context["change_percent"]
    data_sufficient = context["data_sufficient"]
    source_workout_ids = context["source_workout_ids"]

    if compare_date is None:
        if training_volume is not None:
            answer = f"你今天的訓練量為{training_volume}公斤"

        else:  # 當第二個條件完全是第一個條件的相反情況，就可以使用 else。
            answer = "今天沒有訓練紀錄，無法分析訓練量"

    else:
        if compare_volume is not None and training_volume is not None:
            if change_percent is None:
                raise ValueError("比較資料存在，但缺少變化百分比")

            if change_percent > 0:
                answer = f"你的訓練量由{compare_volume}增加至{training_volume}公斤，成長{change_percent}%"

            elif change_percent < 0:
                answer = f"你的訓練量由{compare_volume}減少至{training_volume}公斤，下降{abs(change_percent)}%"

            else:
                answer = f"你的訓練量維持{training_volume}公斤，沒有變化"

        elif compare_volume is None and training_volume is not None:
            answer = f"你今天的訓練量為{training_volume}公斤，但比較日期沒有紀錄，因此無法比較"

        elif compare_volume is not None and training_volume is None:
            answer = (
                f"今天沒有訓練紀錄，過去的訓練量為{compare_volume}公斤，因此無法比較"
            )

        else:
            answer = "兩個日期都沒有訓練紀錄，無法進行比較"

    return CoachResponse(
        answer=answer,
        data_sufficient=data_sufficient,
        change_percent=change_percent,
        source_workout_ids=source_workout_ids,
    )
