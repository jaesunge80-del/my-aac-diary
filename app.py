import streamlit as st
from openai import OpenAI
import base64

# ==============================
# 🔐 OpenAI API 설정 (Streamlit Secrets 사용)
# ==============================
# 배포 후 Streamlit Cloud 설정의 Secrets 칸에 OPENAI_API_KEY를 입력해야 합니다.
try:
    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
except Exception:
    st.error("🔑 API 키가 설정되지 않았습니다. Streamlit Cloud의 Secrets 설정을 확인해주세요.")
    st.stop()

# ==============================
# 🎁 무료 오퍼 설정
# ==============================
FREE_LIMIT = 3 

if "usage_count" not in st.session_state:
    st.session_state.usage_count = 0

# ==============================
# 🖼 이미지 base64 변환
# ==============================
def image_to_base64(uploaded_file):
    uploaded_file.seek(0)
    image_data = base64.b64encode(uploaded_file.read()).decode("utf-8")
    file_type = uploaded_file.type
    return f"data:{file_type};base64,{image_data}"

# ==============================
# 📝 AAC 키워드 추출
# ==============================
def generate_aac_keywords(image_base64):
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "너는 AAC(보완대체의사소통) 전문가야. "
                    "사진을 보고 핵심 행동을 간단한 단어로 추출해줘. "
                    "반드시 아래 형식으로만 답해줘:\n"
                    "주어: [한 단어]\n목적어: [한 단어]\n동사: [한 단어]"
                )
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "이 사진에서 핵심 행동을 주어, 목적어, 동사 단어로 뽑아줘."},
                    {"type": "image_url", "image_url": {"url": image_base64}}
                ]
            }
        ]
    )
    return response.choices[0].message.content

# ==============================
# 🧩 키워드 파싱
# ==============================
def parse_keywords(keywords_text):
    subject = obj = verb = ""
    for line in keywords_text.strip().split("\n"):
        if "주어:" in line:
            subject = line.split("주어:")[-1].strip()
        elif "목적어:" in line:
            obj = line.split("목적어:")[-1].strip()
        elif "동사:" in line:
            verb = line.split("동사:")[-1].strip()
    return subject, obj, verb

# ==============================
# 📖 일기 문장 생성
# ==============================
def generate_diary_sentence(subject, obj, verb):
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "너는 AAC 사용자를 위한 일기 작성 도우미야. "
                    "주어진 단어로 따뜻하고 긍정적인 짧은 일기 문장 2~3개를 만들어줘. "
                    "문장은 초등학교 저학년도 이해할 수 있을 만큼 쉽고 단순하게 써줘."
                )
            },
            {
                "role": "user",
                "content": f"주어: {subject}, 목적어: {obj}, 동사: {verb}\n이 단어들로 일기 문장을 만들어줘."
            }
        ]
    )
    return response.choices[0].message.content

# ==============================
# 🎨 AAC 그림 생성
# ==============================
def generate_aac_image(subject, obj, verb):
    prompt = (
        f"A simple 2D pastel illustration of a person ({subject}) doing ({verb}) with ({obj}). "
        "AAC PECS communication card style, clear and expressive face, "
        "minimalist white background, thick black outlines, "
        "child-friendly, flat design."
    )
    image_response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        n=1,
        size="1024x1024"
    )
    return image_response.data[0].url

# ==============================
# 🎨 Streamlit UI
# ==============================
st.set_page_config(page_title="나만의 AAC 그림 일기", page_icon="🎨", layout="centered")

# 🎁 무료 오퍼 배너
st.markdown(
    f"""
    <div style="
        background-color:#FFF4E5;
        padding:15px;
        border-radius:10px;
        border:1px solid #FFD8A8;
        margin-bottom:20px;">
        🎁 <b>무료 체험 이벤트</b><br>
        오늘 {FREE_LIMIT}번까지 무료로 AAC 일기를 만들 수 있어요!<br>
        현재 사용 횟수: {st.session_state.usage_count} / {FREE_LIMIT}
    </div>
    """,
    unsafe_allow_html=True
)

st.title("🎨 나만의 AAC 그림 일기")
st.caption("사진을 올리면 AAC 키워드와 일기 문장, 그림을 자동으로 만들어 드려요!")

uploaded_file = st.file_uploader("오늘의 사진을 올려주세요 📷", type=["jpg", "jpeg", "png"])

if uploaded_file:
    st.image(uploaded_file, caption="📸 내가 올린 사진", use_container_width=True)

    if st.button("✏️ 일기 만들기", use_container_width=True):

        # 🚫 무료 횟수 초과 체크
        if st.session_state.usage_count >= FREE_LIMIT:
            st.error("🚫 무료 사용 횟수를 모두 사용했어요.")
            st.info("💎 Pro 버전에서는 무제한으로 사용할 수 있어요!")
            st.stop()

        st.session_state.usage_count += 1

        # 1️⃣ 이미지 분석
        with st.spinner("사진을 분석하고 있어요... 🔍"):
            image_base64 = image_to_base64(uploaded_file)
            keywords_text = generate_aac_keywords(image_base64)

        subject, obj, verb = parse_keywords(keywords_text)

        # 2️⃣ 키워드 표시
        st.subheader("📝 오늘의 AAC 키워드")
        col1, col2, col3 = st.columns(3)
        col1.metric("👤 주어", subject)
        col2.metric("🎯 목적어", obj)
        col3.metric("⚡ 동사", verb)

        # 3️⃣ 일기 생성
        with st.spinner("일기 문장을 만들고 있어요... 📖"):
            diary_text = generate_diary_sentence(subject, obj, verb)

        st.subheader("📖 오늘의 일기")
        st.info(diary_text)

        # 4️⃣ 그림 생성
        with st.spinner("그림을 그리고 있어요... 🎨 (약 15~20초 소요)"):
            aac_image_url = generate_aac_image(subject, obj, verb)

        st.subheader("🖼️ 시각 지원 그림")
        st.image(aac_image_url, caption=f"{subject} + {obj} + {verb}", use_container_width=True)

        st.success("🌟 오늘 하루도 정말 잘했어요! 내일은 어떤 일을 하고 싶나요?")