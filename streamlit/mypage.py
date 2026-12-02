# 1. 기본 환경 및 모듈 임포트
from pathlib import Path
import pandas as pd
import streamlit as st
from common2 import parse_sales, summarize

@st.cache_data(ttl=60)
def get_cached_summary(rows):
    return summarize(rows)

st.set_page_config(page_title="운동 기록 트래커", layout="wide")
st.title("👟운동 기록 트래커👟")
st.markdown("**운동 목표**")

# 2. 세션 상태 및 캐싱 함수
if "pos_orders" not in st.session_state:
    st.session_state.pos_orders = []
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "안녕하세요! '운동종목', '최애운동', '세트 횟수' 등을 물어보세요."}]

#3. 사이드바 데이터 로드 및 초기화
st.sidebar.header("⚙️ 데이터 관리")
uploaded = st.sidebar.file_uploader("운동 기록 CSV 업로드 (UTF-8)", type=["csv"])

sample_path = Path(__file__).resolve().parent / "data" / "health.csv"
if uploaded is not None:
    try:
        base_rows = parse_sales(uploaded.getvalue())
        st.sidebar.success(f"CSV에서 {len(base_rows)}행을 불러왔습니다.")
    except ValueError as exc:
        st.sidebar.error(str(exc))
        base_rows = []
else:
    if sample_path.exists():
        base_rows = parse_sales(sample_path.read_bytes())
    else:
        base_rows = [
            {"fitness": "랫폴다운", "sets": 5, "number": 10, "weight":90},
            {"fitness": "시트디로우", "sets": 5, "number": 10, "weight":70}
            ]

if st.sidebar.button("요약 캐시 초기화"):
    get_cached_summary.clear()
    st.sidebar.success("캐시를 초기화했습니다.")

if st.sidebar.button("운동 입력 내용 초기화"):
    st.session_state.pos_orders = []
    st.sidebar.warning("운동 입력 내용이 초기화되었습니다.")

# 기본 데이터 + POS 현장 주문 데이터 통합
all_rows = base_rows + st.session_state.pos_orders
# 탭1
tab1, tab2, tab3 = st.tabs(["운동 정보", "운동 추가 내용", "💬 운동 도우미 챗봇"])
with tab1:
    choices = ["전체"] + sorted({row["fitness"] for row in all_rows})
    selected = st.selectbox("상품", choices)
    filtered = all_rows if selected == "전체" else [
        row for row in all_rows if row["fitness"] == selected
    ]
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        summary = get_cached_summary(filtered)
        st.metric("총 개수", f"{summary['revenue']:,}회")
    with col2:
        st.metric("총 세트 수", f"{summary['sets']:,}세트")
    with col3:
        st.metric("운동 종목", f"{len(summary['by_fitness'])}종목")
    with col4:
        total_volume = sum(
            row["sets"] * row["number"] * row["weight"]
            for row in filtered
        )
        st.metric("총 운동 ", f"{total_volume:,}kg")

    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("운동 상세 내역")
        if filtered:
            df = pd.DataFrame(filtered)
            df["subtotal"] = df["sets"] * df["number"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("표시할 데이터가 없습니다.")
    with right:
        st.subheader("운동별 실행 비중")
        if summary["by_fitness"]:
            st.bar_chart(summary["by_fitness"])

#탭2
with tab2:
    st.subheader("신규 운동 추가 등록")

    with st.form("pos_form", clear_on_submit=True):
        p_name = st.text_input("운동명 (1~40자)")
        c1, c2, c3 = st.columns(3)
        with c1:
            p_qty = c1.number_input("세트 수", min_value=1, max_value=10, value=1)
        with c2:
            p_number = c2.number_input("횟수", min_value=5, max_value=20, value=10, step=1)
        with c3:
            p_weight = st.number_input(
                "무게 (kg)", min_value=0.0,
                max_value=1000.0, value=10.0, step=2.5
            )
        submitted = st.form_submit_button("운동 추가")
        if submitted:
            clean_name = p_name.strip()
            if not clean_name or len(clean_name) > 40:
                st.error("운동명은 공백 제외 1~40글자로 입력하세요.")
            else:
                st.session_state.pos_orders.append({"fitness": clean_name, "sets": int(p_qty), "number": int(p_number),"weight": float(p_weight)})
                st.success(f"'{clean_name}' {p_qty}세트, "f"{p_number}회, {p_weight}kg 운동이 등록되었습니다!")

#탭3
with tab3:
    st.subheader("데이터 기반 간단 Q&A")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    prompt = st.chat_input("운동에 대해 질문해보세요 (예: 내 운동 기록 알려줘, 가장 많이 한 운동 종목은?)")
    total_summary = get_cached_summary(all_rows)
    if prompt and prompt.strip():
        # 사용자 질문 저장 및 출력
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        with st.chat_message("user"):
            st.write(prompt)
        #-----------
        if "세트" in prompt:
            reply = (f"현재 총 세트 수는 **{total_summary['sets']:,}세트**입니다.")
        elif "기록" in prompt or "총" in prompt:
            reply = (f"현재 누적 운동 횟수는 **{total_summary['revenue']:,}회**입니다.")
            
        elif "많이" in prompt or "가장" in prompt or "종목" in prompt:
            if total_summary["by_fitness"]:
                best = max(total_summary["by_fitness"].items(), key=lambda x: x[1])
                reply = (f"가장 많이 운동한 종목은 **{best[0]}**이며, 총 **{best[1]:,}개**의 운동을 기록했습니다.")
            else:
                reply = "아직 등록된 운동 데이터가 없습니다."
        else:
            reply = "질문을 이해하지 못했습니다. **'운동 기록'**, **'많이 한 운동'**, **'세트 수'** 키워드를 포함해 질문해 주세요!"

        st.session_state.messages.append({
            "role": "assistant",
            "content": reply
        })
        with st.chat_message("assistant"):
            st.write(reply)