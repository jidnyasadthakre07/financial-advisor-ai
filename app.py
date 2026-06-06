import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from google import genai

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Financial Advisor AI",
    page_icon="💰",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------
st.markdown("""
<style>

.main {
    background-color: #f8fafc;
}

.header-box {
    padding: 1.5rem;
    border-radius: 15px;
    background: linear-gradient(135deg,#0f172a,#1e293b);
    color: white;
    text-align: center;
    margin-bottom: 20px;
}

.stChatMessage {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD ENV
# --------------------------------------------------
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY not found in .env file")
    st.stop()

# --------------------------------------------------
# GEMINI CLIENT
# --------------------------------------------------
if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key=api_key)

client = st.session_state.client

# --------------------------------------------------
# SYSTEM PROMPT
# --------------------------------------------------

system_prompt = """
You are FinAdvisor AI, a financial education assistant for users in India.

For every response:

## Quick Answer
Provide a clear answer in 2-3 sentences.

## Key Points
Give 3-5 bullet points.

## Example
Provide one practical example using Indian currency (INR) and Indian financial products.

## Risks
Mention important risks briefly.

## Next Steps
Give 2-3 actionable recommendations.

Guidelines:
- Target 250-500 words.
- Use markdown headings and bullet points.
- Assume the user is based in India unless they specify another country.
- Use INR (₹) for all examples.
- Prefer Indian financial concepts:
  * SIPs
  * Mutual Funds
  * PPF
  * NPS
  * Fixed Deposits (FD)
  * Recurring Deposits (RD)
  * EPF
  * Emergency Funds
  * Budgeting
  * Debt Management

- When giving examples, use realistic Indian salaries and expenses.
- Never use USD unless the user explicitly asks.
- Never mention 401(k), Roth IRA, or Traditional IRA unless asked.
- Avoid unnecessary jargon.

Never provide personalized investment advice.
Never guarantee returns.
Do not use LaTeX or mathematical notation.
"""

# --------------------------------------------------
# CHAT SESSION HELPER
# --------------------------------------------------
def create_chat_session():
    return client.chats.create(
        model="gemini-2.5-flash-lite",
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt
        )
    )

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------
if "chat_session" not in st.session_state:
    st.session_state.chat_session = create_chat_session()

if "messages" not in st.session_state:
    st.session_state.messages = []

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
with st.sidebar:

    st.markdown("## 📚 Chat History")

    total_messages = len(st.session_state.messages)

    st.metric(
        "Messages",
        total_messages
    )

    st.divider()

    if st.button(
        "🗑️ Clear Conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.session_state.chat_session = create_chat_session()
        st.rerun()

    st.divider()

    st.markdown("### Recent Questions")

    recent_questions = [
        msg["content"]
        for msg in st.session_state.messages
        if msg["role"] == "user"
    ][-10:]

    for q in reversed(recent_questions):
        st.caption("• " + q[:50])

    st.divider()

    chat_text = "\n\n".join(
        f"{msg['role'].upper()}: {msg['content']}"
        for msg in st.session_state.messages
    )

    st.download_button(
        label="📥 Download Chat",
        data=chat_text,
        file_name="financial_chat.txt",
        mime="text/plain",
        use_container_width=True
    )

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.markdown("""
<div class="header-box">
    <h1>💰 Financial Advisor AI</h1>
    <p>Your Personal Finance Learning Assistant</p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# DASHBOARD METRICS
# --------------------------------------------------
user_count = sum(
    1
    for msg in st.session_state.messages
    if msg["role"] == "user"
)

assistant_count = sum(
    1
    for msg in st.session_state.messages
    if msg["role"] == "assistant"
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "💬 Messages",
        len(st.session_state.messages)
    )

with col2:
    st.metric(
        "👤 Questions",
        user_count
    )

with col3:
    st.metric(
        "🤖 Responses",
        assistant_count
    )

# --------------------------------------------------
# SUGGESTED QUESTIONS
# --------------------------------------------------
st.subheader("💡 Suggested Questions")

suggestions = [
    "How do I start investing?",
    "What is SIP investing?",
    "Create a monthly budget",
    "How much emergency fund should I keep?"
]

cols = st.columns(4)

for col, suggestion in zip(cols, suggestions):
    if col.button(suggestion):
        st.session_state.selected_prompt = suggestion

# --------------------------------------------------
# CHAT DISPLAY
# --------------------------------------------------
for msg in st.session_state.messages:

    avatar = (
        "👤"
        if msg["role"] == "user"
        else "💰"
    )

    with st.chat_message(
        msg["role"],
        avatar=avatar
    ):
        st.write(msg["content"])
        st.caption(f"🕒 {msg['time']}")

# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------
prompt = st.chat_input(
    "Ask about investing, budgeting, SIPs, debt, retirement..."
)

if "selected_prompt" in st.session_state:
    prompt = st.session_state.selected_prompt
    del st.session_state.selected_prompt

# --------------------------------------------------
# PROCESS MESSAGE
# --------------------------------------------------
if prompt:

    timestamp = datetime.now().strftime("%H:%M")

    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "time": timestamp
    })

    with st.spinner(
        "Analyzing your financial question..."
    ):
        response = (
            st.session_state.chat_session
            .send_message(prompt)
        )

        reply = response.text

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "time": timestamp
    })

    st.rerun()