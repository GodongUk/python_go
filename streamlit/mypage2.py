
from pathlib import Path
from datetime import date
import pandas as pd
import streamlit as st
from common2 import parse_sales, summarize

@st.cache_data(ttl=60)
def get_cached_summary(rows):
    return summarize(rows)

st.set_page_config(page_title="운동 기록 트래커", layout="wide")
st.title("👟 운동 기록 트래커 👟")

# 세션 상태
if "pos_orders" not in st.session_state:
    st.session_state.pos_orders = []

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "안녕하세요! 운동에 대해 질문해 보세요."}
    ]

if "goal" not in st.session_state:
    st.session_state.goal = 100

# 데이터 불러오기
st.sidebar.header("⚙️ 데이터 관리")
uploaded = st.sidebar.file_uploader("운동 기록 CSV 업로드", type=["csv"])

sample_path = Path(__file__).resolve().parent / "data" / "health.csv"

if uploaded:
    try:
        base_rows = parse_sales(uploaded.getvalue())
    except ValueError as exc:
        st.sidebar.error(str(exc))
        base_rows = []
elif sample_path.exists():
    base_rows = parse_sales(sample_path.read_bytes())
else:
    base_rows = [
        {"fitness": "랫풀다운", "sets": 5, "number": 10},
        {"fitness": "시티드로우", "sets": 5, "number": 10}
    ]

if st.sidebar.button("요약 캐시 초기화"):
    get_cached_summary.clear()
    st.sidebar.success("캐시를 초기화했습니다.")

if st.sidebar.button("운동 입력 초기화"):
    st.session_state.pos_orders = []

all_rows = base_rows + st.session_state.pos_orders

# 탭
tab1, tab2, tab3, tab4 = st.tabs([
    "운동 정보", "운동 추가", "날짜별 기록", "💬 운동 도우미"
])

# 탭1: 운동 정보
with tab1:
    st.subheader("📊 운동 통계")

    choices = ["전체"] + sorted({row["fitness"] for row in all_rows})
    selected = st.selectbox("운동 종목", choices)

    filtered = all_rows if selected == "전체" else [
        row for row in all_rows if row["fitness"] == selected
    ]

    summary = get_cached_summary(filtered)

    c1, c2, c3 = st.columns(3)
    c1.metric("총 운동 횟수", f"{summary['revenue']:,}회")
    c2.metric("총 세트 수", f"{summary['sets']:,}세트")
    c3.metric("운동 종목 수", f"{len({r['fitness'] for r in filtered})}종목")

    # 운동 목표 설정
    st.subheader("🎯 하루 운동 목표")
    st.session_state.goal = st.number_input(
        "하루 목표 횟수",
        min_value=1,
        value=st.session_state.goal
    )

    today_count = sum(
        row["sets"] * row["number"]
        for row in st.session_state.pos_orders
        if row.get("date") == str(date.today())
    )

    progress = min(today_count / st.session_state.goal, 1.0)

    st.progress(progress)
    st.write(f"오늘 운동량: {today_count}회 / 목표: {st.session_state.goal}회")
    st.write(f"목표 달성률: {progress * 100:.1f}%")

    if progress >= 1:
        st.success("🎉 오늘 운동 목표를 달성했습니다!")
    else:
        st.info("조금만 더 운동해 보세요!")

    # 운동 상세 내역
    st.subheader("운동 상세 내역")
    if filtered:
        df = pd.DataFrame(filtered)
        df["subtotal"] = df["sets"] * df["number"]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("운동 데이터가 없습니다.")

    st.subheader("운동별 실행 비중")
    if summary["by_fitness"]:
        st.bar_chart(summary["by_fitness"])

# 탭2: 운동 추가
with tab2:
    st.subheader("➕ 신규 운동 추가")

    with st.form("pos_form", clear_on_submit=True):
        p_name = st.text_input("운동명")
        p_qty = st.number_input("세트 수", 1, 10, 1)
        p_number = st.number_input("횟수", 5, 20, 10)

        submitted = st.form_submit_button("운동 추가")

        if submitted:
            clean_name = p_name.strip()

            if not clean_name or len(clean_name) > 40:
                st.error("운동명을 1~40자로 입력하세요.")
            else:
                st.session_state.pos_orders.append({
                    "fitness": clean_name,
                    "sets": int(p_qty),
                    "number": int(p_number),
                    "date": str(date.today())
                })

                st.success(f"{clean_name} 운동이 등록되었습니다!")

# 탭3: 날짜별 기록
with tab3:
    st.subheader("📅 날짜별 운동 기록")

    selected_date = st.date_input("조회할 날짜", value=date.today())

    daily_rows = [
        row for row in st.session_state.pos_orders
        if row.get("date") == str(selected_date)
    ]

    if daily_rows:
        df = pd.DataFrame(daily_rows)
        df["총 횟수"] = df["sets"] * df["number"]

        st.dataframe(df, use_container_width=True, hide_index=True)

        total = df["총 횟수"].sum()
        st.metric("해당 날짜 총 운동 횟수", f"{total:,}회")
    else:
        st.info("해당 날짜의 운동 기록이 없습니다.")

# 탭4: 챗봇
with tab4:
    st.subheader("💬 운동 도우미 챗봇")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    prompt = st.chat_input("운동에 대해 질문해 보세요.")

    total_summary = get_cached_summary(all_rows)

    if prompt and prompt.strip():
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        if "기록" in prompt or "총" in prompt:
            reply = f"현재 총 운동 횟수는 {total_summary['revenue']:,}회입니다."

        elif "많이" in prompt or "가장" in prompt or "종목" in prompt:
            if total_summary["by_fitness"]:
                best = max(
                    total_summary["by_fitness"].items(),
                    key=lambda x: x[1]
                )
                reply = f"가장 많이 한 운동은 {best[0]}입니다."
            else:
                reply = "아직 운동 기록이 없습니다."

        elif "목표" in prompt:
            reply = f"오늘 목표는 {st.session_state.goal}회이고, 현재 {today_count}회 운동했습니다."

        else:
            reply = "총 기록, 가장 많이 한 운동, 운동 목표에 대해 질문해 주세요."

        st.session_state.messages.append({
            "role": "assistant",
            "content": reply
        })

        st.rerun()
