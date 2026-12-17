import streamlit as st
from datetime import date

import httpx

from api_client import create_workout, ask_coach

st.set_page_config(
    page_title="Fitness AI Coach",
    page_icon="💪"
)

st.title("Fitness AI Coach")

user_id=st.number_input(
        "使用者 ID",
        min_value=1,
        value=1,
    )
if "active_user_id" not in st.session_state:
    st.session_state["active_user_id"] = user_id

if st.session_state["active_user_id"] != user_id:

    st.session_state["active_user_id"] = user_id
    st.session_state["last_coach_response"] = None
    st.session_state["last_workout_response"] = None

if "last_coach_response" not in st.session_state:
    st.session_state["last_coach_response"] = None #key ->"last_coach_response" , value ->None

if "last_workout_response" not in st.session_state:
    st.session_state["last_workout_response"] = None

tab1, tab2=st.tabs(["AI教練", "新增訓練紀錄"])

with tab1:
    with st.form("ai_coach"):

        coach_exercise=st.text_input(
            "訓練動作",
            value="bench_press"
        )

        col1, col2=st.columns(2)

        with col1:
            coach_training_date=st.date_input(
                "訓練日期",
                value=date(2026, 12, 8)
            )
        with col2:
            coach_compare_date=st.date_input(
                "比較日期",
                value=date(2026, 12, 1)
            )

        compare=st.checkbox("啟用日期比較", value=True)

        coach_question=st.text_area(
            "想詢問教練的問題",
            value="我的臥推有進步嗎？ "
        )

        coach_submitted=st.form_submit_button("分析訓練表現")

    if coach_submitted:

        st.session_state["last_coach_response"]= None

        coach_payload= {
            "question": coach_question,
            "exercise": coach_exercise,
            "training_date": coach_training_date.isoformat(),
            "compare_date": coach_compare_date.isoformat() if compare else None
        }

        try:
            with st.spinner("處理中，請稍候..."):
                coach_reponse=ask_coach(
                    user_id=user_id,
                    payload=coach_payload
                )
                st.session_state["last_coach_response"]= coach_reponse

        except httpx.HTTPStatusError as se:
            st.error(f"HTTP 錯誤: {se.response.status_code}")

        except httpx.RequestError:
            st.error("無法完成 API 請求")

    if st.session_state["last_coach_response"] is not None:

        coach_result1=st.session_state["last_coach_response"]

        st.write(f"教練回答: {coach_result1["answer"]}")

        if coach_result1["change_percent"] is not None:
            st.metric(
                "訓練量變化",
                f"{coach_result1["change_percent"]}%"
            )

        if coach_result1["data_sufficient"] is True:
            st.success("資料提供充足")

        else:
            st.warning("資料提供不足")

        st.write(f"來源紀錄 ID :{coach_result1["source_workout_ids"]}")
with tab2:
    with st.form("add_workouts"):

        workout_exercise=st.text_input(
            "訓練動作",
            value= "bench_press"
        )

        workout_training_date=st.date_input(
            "訓練日期",
            value=date(2026, 12, 8)
        )

        col1, col2, col3=st.columns(3)

        with col1:
            set_number=st.number_input(
                "組數編號",
                value=1,
                min_value=1,
                max_value=50,
                step=1
            )
        with col2:
            weight_kg=st.number_input(
                "重量(kg)",
                value=90.0,
                max_value=250.0,
                min_value=1.0
            )
        with col3:
            reps=st.number_input(
                "次數",
                value=8,
                min_value=1,
                max_value=100
            )

        workout_submitted=st.form_submit_button("新增訓練紀錄")

    if workout_submitted:

        st.session_state["last_workout_response"]= None

        workout_payload= {
            "exercise": workout_exercise,
            "set_number": set_number,
            "weight_kg": weight_kg,
            "reps": reps,
            "training_date": workout_training_date.isoformat()
        }
        try:
            with st.spinner("處理中，請稍後..."):
                workout_response=create_workout(
                    user_id=user_id,
                    payload=workout_payload
                )
                st.success("資料建立成功")
                st.session_state["last_workout_response"]= workout_response


        except httpx.HTTPStatusError as se:
            st.error(f"HTTP 錯誤: {se.response.status_code}")

        except httpx.RequestError:
            st.error("無法完成 API 請求")

    if st.session_state["last_workout_response"] is not None:
        st.json(st.session_state["last_workout_response"])
