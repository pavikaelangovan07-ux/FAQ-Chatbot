import streamlit as st
from datetime import datetime
from chatbot import SmartFAQChatbot
from database import create_database, save_message, get_history, clear_history

st.set_page_config(
    page_title="SmartFAQ AI",
    page_icon="🤖",
    layout="wide"
)

# Initialize chatbot
@st.cache_resource
def load_chatbot():
    return SmartFAQChatbot()

bot = load_chatbot()
create_database()

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "total_questions" not in st.session_state:
    st.session_state.total_questions = 0

if "answered" not in st.session_state:
    st.session_state.answered = 0

if "unanswered" not in st.session_state:
    st.session_state.unanswered = 0

if "history" not in st.session_state:
    st.session_state.history = []

# Dark theme CSS
st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background: #111827;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

.stMarkdown, p, label {
    color: #e2e8f0;
}

[data-testid="stChatInput"] {
    background: #17223b;
    border: 1px solid #6366f1;
    border-radius: 14px;
}

[data-testid="stChatInput"] textarea {
    color: white !important;
    background: #17223b !important;
}

[data-testid="stChatMessage"] {
    background: #17223b;
    border: 1px solid #263653;
    border-radius: 14px;
    padding: 14px;
}

div.stButton > button {
    background: linear-gradient(90deg, #6366f1, #8b5cf6);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px;
    font-weight: bold;
}

div.stButton > button:hover {
    background: #4f46e5;
    color: white;
    border: 1px solid #a78bfa;
}

[data-testid="stMetric"] {
    background: #17223b;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #334155;
}

h1, h2, h3 {
    color: #c4b5fd !important;
}
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🤖 SmartFAQ")
    st.caption("AI-Powered FAQ Assistant")
    st.divider()

    page = st.radio(
        "Navigation",
        ["💬 Chat Assistant", "📊 Analytics", "📚 FAQ Categories", "🕘 Chat History"]
    )

    st.divider()

    st.subheader("Quick Actions")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if st.button("🔄 Reset Analytics", use_container_width=True):
        st.session_state.total_questions = 0
        st.session_state.answered = 0
        st.session_state.unanswered = 0
        st.session_state.history = []
        st.rerun()

    st.divider()
    st.caption("SmartFAQ AI | Version 1.0")

# Header
st.markdown(
    '<div class="main-title">SmartFAQ AI Assistant 🤖</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Your intelligent knowledge assistant</div>',
    unsafe_allow_html=True
)

st.write("")

# Chat page
if page == "💬 Chat Assistant":

    st.subheader("💬 Chat with SmartFAQ")

    st.write("Ask questions about Python, AI, Data Science and Technology.")

    st.markdown("**Suggested Questions**")

    suggestions = [
        "What is Python?",
        "What is Artificial Intelligence?",
        "What is Machine Learning?",
        "What is GitHub?"
    ]

    cols = st.columns(4)

    for i, question in enumerate(suggestions):
        if cols[i].button(question, key=f"suggest_{i}"):
            result = bot.get_response(question)

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            st.session_state.messages.append({
                "role": "assistant",
                "content": result["answer"]
            })

            st.session_state.total_questions += 1

            if result["category"] != "Unknown":
                st.session_state.answered += 1
            else:
                st.session_state.unanswered += 1

            st.session_state.history.append({
                "question": question,
                "answer": result["answer"],
                "category": result["category"],
                "time": datetime.now().strftime("%H:%M:%S")
            })

            st.rerun()

    st.divider()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_input = st.chat_input("Type your question here...")

    if user_input:
        result = bot.get_response(user_input)
        save_message(
    user_input,
    result["answer"],
    result["category"]
)

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        st.session_state.messages.append({
            "role": "assistant",
            "content": result["answer"]
        })

        st.session_state.total_questions += 1

        if result["category"] != "Unknown":
            st.session_state.answered += 1
        else:
            st.session_state.unanswered += 1

        st.session_state.history.append({
            "question": user_input,
            "answer": result["answer"],
            "category": result["category"],
            "time": datetime.now().strftime("%H:%M:%S")
        })

        st.rerun()

# Analytics page
elif page == "📊 Analytics":

    st.subheader("📊 Chatbot Analytics")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Questions", st.session_state.total_questions)
    c2.metric("Answered", st.session_state.answered)
    c3.metric("Unanswered", st.session_state.unanswered)

    st.divider()
    st.subheader("Recent Question History")

    if st.session_state.history:
        st.dataframe(
            st.session_state.history,
            use_container_width=True
        )
    else:
        st.info("No questions asked yet.")

    if st.session_state.history:
        import pandas as pd

        csv = pd.DataFrame(
            st.session_state.history
        ).to_csv(index=False).encode("utf-8")

        st.download_button(
            "📥 Download Chat History",
            csv,
            "chat_history.csv",
            "text/csv"
        )

# Categories page
elif page == "📚 FAQ Categories":

    st.subheader("📚 Knowledge Base")

    for category in bot.get_categories():

        with st.expander(category):

            for question in bot.get_sample_questions(category):
                st.write("•", question)
elif page == "🕘 Chat History":

    st.subheader("🕘 Permanent Chat History")

    history = get_history()

    if history:
        for item in history:
            with st.expander(item["question"]):
                st.write("**Answer:**", item["answer"])
                st.caption(item["category"])
                st.caption(item["created_at"])

        if st.button("Delete All History"):
            clear_history()
            st.success("Chat history deleted!")
            st.rerun()
    else:
        st.info("No saved conversations yet.")