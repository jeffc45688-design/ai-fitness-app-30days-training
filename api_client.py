import httpx

BASE_URL = "http://127.0.0.1:8000"

def post_json(
    url:str,
    payload:dict,
    *,
    timeout: float = 10.0
) -> dict:

    response=httpx.post(
        url=url,
        json=payload,
        timeout=timeout
    )

    response.raise_for_status()

    result=response.json()

    return result

def create_workout(
    user_id: int,
    payload: dict
) -> dict:

    url = f"{BASE_URL}/users/{user_id}/workouts"

    result=post_json(
        url=url,
        payload=payload,
    )

    return result

def ask_coach(
    user_id: int,
    payload: dict
) -> dict:

    url = f"{BASE_URL}/users/{user_id}/coach"

    result=post_json(
            url=url,
            payload=payload,
        )

    return result
