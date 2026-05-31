import streamlit as st
import requests

# ==================================
# Page Config
# ==================================

st.set_page_config(
    page_title="AI Resume Screening Agent",
    page_icon="🤖",
    layout="wide"
)

# ==================================
# Session State
# ==================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ==================================
# Sidebar
# ==================================

with st.sidebar:

    st.title("🤖 Resume Agent")

    st.info(
        """
        Upload a resume,
        compare it against a Job Description,
        and chat with the candidate profile.
        """
    )

    st.divider()

    st.subheader("Tech Stack")

    st.write("""
    • FastAPI

    • Streamlit

    • Gemini API

    • ChromaDB

    • Sentence Transformers

    • RAG
    """)

# ==================================
# Header
# ==================================

st.title("🤖 AI Resume Screening Agent")

st.markdown(
    """
Analyze resumes against Job Descriptions and
interact with the candidate profile using RAG.
"""
)

# ==================================
# Resume Upload
# ==================================

uploaded_file = st.file_uploader(
    "📄 Upload Resume",
    type=["pdf"]
)

jd_text = st.text_area(
    "📋 Paste Job Description"
)

# ==================================
# Resume Analysis
# ==================================

if st.button("Analyze Resume"):

    if uploaded_file is None:

        st.warning("Please upload a resume.")

    elif jd_text.strip() == "":

        st.warning("Please enter a Job Description.")

    else:

        files = {
            "file": uploaded_file
        }

        data = {
            "jd_text": jd_text
        }

        with st.spinner("Analyzing Resume..."):

            response = requests.post(
                "http://127.0.0.1:8000/analyze-resume",
                files=files,
                data=data
            )

        if response.status_code == 200:

            result = response.json()

            ai = result["ai_analysis"]

            st.success("Analysis Complete")

            st.header("📊 Resume Analysis")

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Keyword Match Score",
                    f"{result['match_score']}%"
                )

            with col2:

                st.metric(
                    "AI Match Score",
                    f"{ai['match_score']}%"
                )

            st.subheader("Recommendation")

            st.info(
                result["recommendation"]
            )

            st.subheader("✅ Strengths")

            for item in ai["strengths"]:

                st.markdown(
                    f"✅ {item}"
                )

            st.subheader("❌ Missing Skills")

            if len(ai["missing_skills"]) == 0:

                st.success(
                    "No Missing Skills Found"
                )

            else:

                for item in ai["missing_skills"]:

                    st.markdown(
                        f"❌ {item}"
                    )

            st.subheader("📁 Project Evidence")

            for project in ai["project_evidence"]:

                with st.expander(
                    project["project_name"]
                ):

                    st.write(
                        project["reason"]
                    )

            st.subheader("🤖 AI Recommendation")

            st.write(
                ai["recommendation"]
            )

        else:

            st.error(
                f"API Error: {response.status_code}"
            )

            st.code(
                response.text
            )

# ==================================
# Resume Chat
# ==================================

st.divider()

st.header("💬 Resume Assistant")

question = st.text_input(
    "Ask a question about the resume"
)

if st.button("Ask Resume"):

    if question.strip() == "":

        st.warning(
            "Please enter a question."
        )

    else:

        with st.spinner(
            "Generating Answer..."
        ):

            response = requests.post(
                "http://127.0.0.1:8000/ask-resume",
                json={
                    "question": question
                }
            )

        if response.status_code == 200:

            result = response.json()

            answer = result["answer"]

            st.session_state.chat_history.append(
                {
                    "question": question,
                    "answer": answer
                }
            )

        else:

            st.error(
                response.text
            )

# ==================================
# Clear Chat
# ==================================

col1, col2 = st.columns([1, 5])

with col1:

    if st.button("Clear Chat"):

        st.session_state.chat_history = []

        st.rerun()

# ==================================
# Chat History
# ==================================

st.subheader("📝 Previous Questions")

for chat in reversed(
    st.session_state.chat_history
):

    st.markdown(
        f"### ❓ Question\n{chat['question']}"
    )

    st.markdown(
        f"### 💡 Answer\n{chat['answer']}"
    )

    st.divider()

# ==================================
# Footer
# ==================================

st.divider()

st.caption(
    "Built with FastAPI • Streamlit • Gemini API • ChromaDB • RAG"
)