<<<<<<< HEAD
import streamlit as st
#5.1 / 5.2
st.set_page_config(page_title="파이썬 테스트", layout="wide")
st.title("st타이틀")
st.markdown("**st 마크다운**")
st.sidebar.header("st 사이드바 헤더")
st.sidebar.write("st 사이드바")

#5.2
if "pos_orders" not in st.session_state:
    st.session_state.pos_orders = []
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "안녕하세요! '총매출', '인기상품', '주문건수' 등을 물어보세요."}]

if st.sidebar.button("POS 입력 내역 초기화"):
    st.session_state.pos_orders = []
    st.sidebar.warning("현장 주문 내역이 초기화되었습니다.")

left, right = st.columns(2)
with left:
    st.header("컬럼 헤더")
    st.write("첫번째 컬럼")
with right:
    st.header("컬럼 헤더")
    st.write("두번째 컬럼")

=======
import streamlit as st
#5.1 / 5.2
st.set_page_config(page_title="파이썬 테스트", layout="wide")
st.title("st타이틀")
st.markdown("**st 마크다운**")
st.sidebar.header("st 사이드바 헤더")
st.sidebar.write("st 사이드바")

#5.2
if "pos_orders" not in st.session_state:
    st.session_state.pos_orders = []
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "안녕하세요! '총매출', '인기상품', '주문건수' 등을 물어보세요."}]

if st.sidebar.button("POS 입력 내역 초기화"):
    st.session_state.pos_orders = []
    st.sidebar.warning("현장 주문 내역이 초기화되었습니다.")

left, right = st.columns(2)
with left:
    st.header("컬럼 헤더")
    st.write("첫번째 컬럼")
with right:
    st.header("컬럼 헤더")
    st.write("두번째 컬럼")

>>>>>>> f35a506f6b8fd87307d6dd5368b1f6ca6313576c
