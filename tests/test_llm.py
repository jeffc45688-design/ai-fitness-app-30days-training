import pytest
import json
from types import SimpleNamespace
from llm_client import call_llm

from openai import OpenAIError

from sqlalchemy.orm import Session

from schemas import CoachRequest, CoachResponse
from repository import create_user
from service import add_training_set

from coach_prompt import (
    COACH_INSTRUCTIONS,
    build_coach_input
)

from coach_service import (
    generate_llm_response,
    generate_coach_response
)

import coach_service as coach_service_module

class FakeResponses:
    def __init__(
        self,
        status="completed",
        output_text="你好",
        error= None
    ):
        self.status=status
        self.output_text=output_text
        self.error=error
        self.calls=[]

    def create(self,**kwargs):

        self.calls.append(kwargs)

        if self.error is not None:
            raise self.error

        return SimpleNamespace(
            status=self.status,
            output_text=self.output_text
        )

class FakeClient:
    def __init__(
        self,
        status="completed",
        output_text="你好",
        error= None
    ):
        self.responses=FakeResponses(
            status=status,
            output_text=output_text,
            error= error
        )

@pytest.mark.parametrize(
    "instructions",
    [
        None,
        "你是一位健身教練"
    ]
)
def test_call_llm_success(instructions):

    client = FakeClient(
        output_text="  訓練量增加了12.5%  "
    )
    model = "test-model"
    prompt = "分析我的訓練量"

    response_text=call_llm(
        client=client,
        model=model,
        prompt=prompt,
        instructions=instructions
    )

    expected= [
        {
            "model": "test-model",
            "input": "分析我的訓練量",
            "max_output_tokens": 500,
            "store": False,
            "instructions": instructions
        }
    ]

    assert isinstance(response_text, str)
    assert response_text == "訓練量增加了12.5%"
    assert len(client.responses.calls) == 1
    assert client.responses.calls == expected

@pytest.mark.parametrize(
    "model, prompt, instructions, expected_error",
    [
        ("", "hello", None, "模型不能為空白"),
        ("  ", "hello", None, "模型不能為空白"),
        ("test_model", "", None, "提示詞不能為空白"),
        ("test_model", "  ", None, "提示詞不能為空白"),
        ("test_model", "hello", "", "說明不能為空白"),
        ("test_model", "hello", "  ", "說明不能為空白"),
    ]
)
def test_call_llm_invalid_input(
    model,
    prompt,
    instructions,
    expected_error
):

    client = FakeClient()

    with pytest.raises(ValueError, match=expected_error):
        call_llm(
            client=client,
            model=model,
            prompt=prompt,
            instructions=instructions
        )

    assert client.responses.calls == []


@pytest.mark.parametrize(
    "status",
    ["incomplete", "failed"]
)
def test_call_llm_incomplete_response(status):

    client = FakeClient(status=status)

    with pytest.raises(RuntimeError, match="模型未完成生成"):
        call_llm(
            client=client,
            model="test_model",
            prompt="hi",
            instructions=None
        )
    expected=[
        {
            "model": "test_model",
            "input": "hi",
            "max_output_tokens": 500,
            "store": False,
            "instructions": None
        }
    ]
    assert client.responses.calls == expected
    assert len(client.responses.calls) == 1

@pytest.mark.parametrize(
    "output_text",
    ["", "   \n   "]
)
def test_call_llm_empty_response(output_text):

    client = FakeClient(
        output_text=output_text
    )
    with pytest.raises(ValueError, match="模型回答不能為空白"):
        call_llm(
            client=client,
            model="test_model",
            prompt="hi",
            instructions=None
        )
    expected=[
        {
            "model": "test_model",
            "input": "hi",
            "max_output_tokens": 500,
            "store": False,
            "instructions": None
        }
    ]
    assert client.responses.calls == expected
    assert len(client.responses.calls) == 1

def test_call_llm_api_error():

    error = OpenAIError("模擬 SDK 呼叫失敗")

    client = FakeClient(error=error)

    with pytest.raises(OpenAIError, match="模擬 SDK 呼叫失敗"):
         call_llm(
            client=client,
            model="test_model",
            prompt="hi",
            instructions=None
        )
    expected=[
            {
                "model": "test_model",
                "input": "hi",
                "max_output_tokens": 500,
                "store": False,
                "instructions": None
            }
        ]
    assert client.responses.calls == expected
    assert len(client.responses.calls) == 1

def test_build_coach_input():

    question = "我的臥推有進步嗎？"

    context = {
        "exercise": "臥推",
        "training_volume": 720.0,
        "compare_volume": None,
        "data_sufficient": False
    }

    prompt=build_coach_input(
        question=question,
        context=context
    )

    prompt_list= [
        question,
        '"exercise": "臥推"',
        '"training_volume": 720.0',
        '"compare_volume": null',
        '"data_sufficient": false',
    ]

    assert isinstance(prompt, str)
    assert all(item in prompt for item in prompt_list)
    assert COACH_INSTRUCTIONS not in prompt

@pytest.mark.parametrize(
    "data_sufficient, change_percent, source_ids",
    [
        (True, 12.5, [2, 1]),
        (False, None, [2])
    ]
)
def test_generate_llm_response(
    data_sufficient,
    change_percent,
    source_ids
):
    client = FakeClient(
        output_text="這是 AI 教練的回答"
    )

    question = "我的臥推有進步嗎？"
    model = "test_model"

    context = {
        "exercise": "bench_press",
        "training_volume": 720.0,
        "compare_volume": 640.0 if data_sufficient else None,
        "data_sufficient": data_sufficient,
        "change_percent": change_percent,
        "source_workout_ids": source_ids
    }

    result=generate_llm_response(
        client=client,
        model=model,
        question=question,
        context=context
    )

    context_json=json.dumps(
        context,
        ensure_ascii=False,
        indent=2
    )

    assert isinstance(result, CoachResponse)
    assert result.answer == "這是 AI 教練的回答"
    assert result.data_sufficient is data_sufficient
    assert result.change_percent == change_percent
    assert result.source_workout_ids == source_ids
    assert len(client.responses.calls) == 1
    assert client.responses.calls[0]["instructions"] == COACH_INSTRUCTIONS
    assert question in client.responses.calls[0]["input"]
    assert context_json in client.responses.calls[0]["input"]

@pytest.mark.parametrize(
    "mode",
    ["mock", "llm"]
)
def test_generate_coach_response_modes(db_engine, mode):

    with Session(db_engine) as session:

        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        workout_a=add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=80.0,
            reps=8,
            training_date="2026-12-01"
        )


        workout_b=add_training_set(
            session=session,
            user_id=user_id,
            exercise="bench_press",
            set_number=1,
            weight_kg=90.0,
            reps=8,
            training_date="2026-12-06"
        )
        compare_id=workout_a["workout_id"]
        training_id=workout_b["workout_id"]

        client = FakeClient(
            output_text="你的臥推訓練量有所增加"
        )

        request = CoachRequest(
            question="我的臥推有進步嗎？",
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01"
        )

        response=generate_coach_response(
            session=session,
            user_id=user_id,
            request=request,
            mode=mode,
            client=client,
            model="test_model"
        )

        assert isinstance(response, CoachResponse)
        assert response.data_sufficient is True
        assert response.change_percent == 12.5
        assert response.source_workout_ids == [training_id, compare_id]

        if mode == "mock":
            assert client.responses.calls == []
            assert response.answer == (
                "你的訓練量由640.0增加至720.0公斤，成長12.5%"
            )

        else:
            assert len(client.responses.calls) == 1
            assert response.answer == "你的臥推訓練量有所增加"

            call = client.responses.calls[0]

            assert call["instructions"] == COACH_INSTRUCTIONS
            assert request.question in call["input"]

            assert '"training_volume": 720.0' in call["input"]
            assert '"compare_volume": 640.0' in call["input"]
            assert '"change_percent": 12.5' in call["input"]

@pytest.mark.parametrize(
    "mode, has_client, model, expected_error",
    [
        ("apple", True, "test_model", "模式只能是mock或llm"),
        ("llm", False, "test_model", "必須提供client"),
        ("llm", True, None, "模型不能為空白"),
        ("llm", True, "", "模型不能為空白"),
        ("llm", True, "  ", "模型不能為空白"),
    ]
)

def test_generate_coach_response_invalid_input(
        db_engine,
        monkeypatch,
        mode,
        has_client,
        model,
        expected_error
    ):

    def forbidden_context(*args, **kwargs):
        pytest.fail("不應該執行 Context Builder")

    monkeypatch.setattr(
        coach_service_module,
        "build_training_context",
        forbidden_context
    )

    with Session(db_engine) as session:

        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        client = FakeClient() if has_client else None

        request = CoachRequest(
            question="我的臥推有進步嗎？",
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01"
        )

        with pytest.raises(ValueError, match=expected_error):
            generate_coach_response(
                session=session,
                user_id=user_id,
                request=request,
                mode=mode,
                client=client,
                model=model
            )

def test_coach_service_llm_error(db_engine):

    with Session(db_engine) as session:

        user=create_user(session=session, name="小明")
        user_id=user.user_id

        session.commit()

        client = FakeClient(
            error=OpenAIError("模型呼叫失敗")
        )

        request = CoachRequest(
            question="我的臥推有進步嗎？",
            exercise="bench_press",
            training_date="2026-12-06",
            compare_date="2026-12-01"
        )

        with pytest.raises(OpenAIError, match="模型呼叫失敗"):
            generate_coach_response(
                session=session,
                user_id=user_id,
                request=request,
                mode="llm",
                client=client,
                model="test_model"
            )

        assert len(client.responses.calls) == 1

@pytest.mark.parametrize(
    "knowledge",
    [
        None,
        [],
        [
            {
                "chunk_id": "K01",
                "title": "訓練量計算",
                "text": "重量乘以次數後加總。",
                "score": 1
            }
        ]
    ]
)
def test_build_coach_input_knowledge(knowledge):

    question = "我的訓練量是多少？"

    context = {
        "training_volume": 720.0
    }

    prompt=build_coach_input(
        question=question,
        context=context,
        knowledge=knowledge
    )

    context_json=json.dumps(
        context,
        ensure_ascii= False,
        indent=2
    )

    assert isinstance(prompt, str)
    assert question in prompt
    assert context_json in prompt

    if knowledge is None:
        assert "相關健身知識" not in prompt

    elif knowledge:
        knowledge_json = json.dumps(
            knowledge,
            ensure_ascii=False,
            indent=2
        )
        assert knowledge_json in prompt
        assert "相關健身知識" in prompt

    else:
        assert "相關健身知識" in prompt
        assert "沒有檢索到相關知識" in prompt

@pytest.mark.parametrize(
    "question, expected_ids",
    [
        ("訓練量增加代表肌力進步嗎？", ["K02", "K01"]),
        ("今天天氣如何？", [])
    ]
)
def test_generate_llm_response_with_rag(
    question,
    expected_ids
):

    client = FakeClient(
        output_text="這是 AI 教練的回答"
    )

    context = {
        "exercise": "bench_press",
        "training_volume": 720.0,
        "compare_volume": 640.0,
        "change_percent": 12.5,
        "data_sufficient": True,
        "source_workout_ids": [2, 1]
    }

    response=generate_llm_response(
        client=client,
        model="test_model",
        question=question,
        context=context,
    )

    assert isinstance(response, CoachResponse)
    assert response.answer == "這是 AI 教練的回答"
    assert response.change_percent == 12.5
    assert response.data_sufficient is True
    assert response.source_workout_ids == [2, 1]

    calls=client.responses.calls

    assert len(calls) == 1

    prompt=calls[0]["input"]

    assert calls[0]["instructions"] == COACH_INSTRUCTIONS
    assert question in prompt
    context_json=json.dumps(
        context,
        ensure_ascii= False,
        indent=2
    )
    assert context_json in prompt

    assert "相關健身知識：\n" in prompt
    assert "\n\n使用者問題：" in prompt

    text_js=prompt.split("相關健身知識：\n", 1)[1].split("\n\n使用者問題：", 1)[0]

    if expected_ids:

        text_py=json.loads(text_js)

        assert [text["chunk_id"] for text in text_py] == expected_ids

    else:
        assert text_js == "沒有檢索到相關知識。"
