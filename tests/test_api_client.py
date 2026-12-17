import httpx

import api_client

import pytest

@pytest.mark.parametrize(
    "status_code, response_data, timeout",
    [
        (200, {"answer": "分析完成"}, 10.0),
        (201, {"workout_id": 1}, 20.0),
    ]
)
def test_post_json_success(
    monkeypatch,
    status_code,
    response_data,
    timeout
):

    url= "http://127.0.0.1:8000/test"

    payload = {
        "question": "分析我的訓練量"
    }
    calls= []
    def fake_post(
        **kwargs
    ):
        calls.append(kwargs)

        return httpx.Response(
            status_code= status_code,
            json= response_data,
            request=httpx.Request("post", url)
        )

    monkeypatch.setattr(
        httpx,
        "post",
        fake_post
    )

    result=api_client.post_json(
        url,
        payload,
        timeout=timeout
    )

    assert isinstance(result, dict)
    assert result == response_data
    assert len(calls) == 1

    assert calls[0]["url"] == url
    assert calls[0]["json"] == payload
    assert calls[0]["timeout"] == timeout

@pytest.mark.parametrize(
    "status_code",
    [400, 404, 409, 422, 500]
)
def test_post_json_http_error(
    monkeypatch,
    status_code
):
    url= "http://127.0.0.1:8000/test"

    payload = {
        "question": "分析我的訓練量"
    }
    calls= []
    def fake_post(
        **kwargs
    ):
        calls.append(kwargs)

        return httpx.Response(
            status_code= status_code,
            json= {"detail": "模擬 HTTP 錯誤"},
            request=httpx.Request("post", url)
        )

    monkeypatch.setattr(
        httpx,
        "post",
        fake_post
    )

    with pytest.raises(httpx.HTTPStatusError) as hse:
        api_client.post_json(
            url,
            payload,
            timeout= 10
        )
    assert hse.value.response.status_code == status_code

    assert len(calls) == 1

@pytest.mark.parametrize(
    "error_type",
    [
        httpx.ConnectError,
        httpx.ReadTimeout,
    ]
)
def test_post_json_request_error(
    monkeypatch,
    error_type
):
    url= "http://127.0.0.1:8000/test"

    payload = {
        "question": "分析我的訓練量"
    }
    calls= []
    def fake_post(
        **kwargs
    ):
        calls.append(kwargs)

        raise error_type("模擬網路請求失敗")

    monkeypatch.setattr(
            httpx,
            "post",
            fake_post
        )

    with pytest.raises(error_type, match="模擬網路請求失敗"):

        api_client.post_json(
            url,
            payload,
            timeout= 10
        )

    assert len(calls) == 1

@pytest.mark.parametrize(
    "function_name, expected_path",
    [
        ("create_workout", "/users/1/workouts"),
        ("ask_coach", "/users/1/coach"),
    ]
)
def test_api_endpoint(
    monkeypatch,
    function_name,
    expected_path
):
    payload = {
            "question": "分析我的訓練量"
        }

    calls=[]
    def fake_post_json(**kwargs):
        calls.append(kwargs)

        return {"answer": "分析完成"}

    monkeypatch.setattr(
        api_client,
        "post_json",
        fake_post_json
    )

    function = getattr(api_client, function_name)

    result=function(
        user_id=1,
        payload=payload
    )
    assert len(calls) == 1
    assert result == {"answer": "分析完成"}
    assert calls[0]["url"] == api_client.BASE_URL + expected_path
    assert calls[0]["payload"] == payload
