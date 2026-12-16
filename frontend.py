import streamlit as st
from datetime import date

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
    st.session_state["last_coach_payload"] = None
    st.session_state["last_workout_payload"] = None

if "last_coach_payload" not in st.session_state:
    st.session_state["last_coach_payload"] = None #key ->"last_coach_payload" , value ->None

if "last_workout_payload" not in st.session_state:
    st.session_state["last_workout_payload"] = None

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

        coach_payload= {
            "question": coach_question,
            "exercise": coach_exercise,
            "training_date": coach_training_date.isoformat(),
            "compare_date": coach_compare_date.isoformat() if compare else None
        }

        st.session_state["last_coach_payload"]= coach_payload

    if st.session_state["last_coach_payload"] is not None:
        st.json(st.session_state["last_coach_payload"])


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

        workout_payload= {
            "exercise": workout_exercise,
            "set_number": set_number,
            "weight_kg": weight_kg,
            "reps": reps,
            "training_date": workout_training_date.isoformat()
        }
        st.session_state["last_workout_payload"]= workout_payload

    if st.session_state["last_workout_payload"] is not None:
        st.json(st.session_state["last_workout_payload"])
