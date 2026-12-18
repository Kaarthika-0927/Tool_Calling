
import streamlit as st
import requests

st.set_page_config(
    page_title="Tool Calling AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# Deployed Backend URL
BACKEND_URL = "https://tool-calling-backend.onrender.com/"

# Session state
if "active_tool" not in st.session_state:
    st.session_state.active_tool = None


# Sidebar
with st.sidebar:

    st.title("🤖 Tool Calling AI")
    st.divider()

    if st.button("🏠 Dashboard", use_container_width=True):
        st.session_state.active_tool = None
        st.rerun()

    st.divider()
    st.caption("Powered by LangChain")


# Dashboard
st.title("Dashboard")

st.write(
    "Welcome to Tool Calling AI Assistant. "
    "Choose a tool to retrieve information."
)

st.divider()

col1, col2 = st.columns(2)

with col1:

    st.markdown("## 🌐 Web Search")
    st.write("Search information from external websites using AI and LangChain.")

    if st.button("Start Web Search", use_container_width=True):
        st.session_state.active_tool = "web"
        st.rerun()


with col2:

    st.markdown("## 🗄️ Database Calling")
    st.write("Retrieve information from PostgreSQL using natural language questions.")

    if st.button("Start DB Search", use_container_width=True):
        st.session_state.active_tool = "db"
        st.rerun()


# Web Search Dialog
@st.dialog("Web Search")
def web_search_dialog():

    st.write("Ask a question to search the internet.")

    question = st.text_input("Enter your question", key="web_question")

    if st.button("Search", use_container_width=True):

        if not question.strip():
            st.warning("Please enter a question.")

        else:
            with st.spinner("Searching the web..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/web-search",
                        json={"question": question},
                        timeout=120
                    )

                    response.raise_for_status()
                    data = response.json()

                    st.success("Search completed!")
                    st.subheader("Answer")
                    st.markdown(data["answer"])

                except requests.exceptions.RequestException as e:
                    st.error(f"Backend error: {e}")


# Database Calling Dialog
@st.dialog("Database Calling")
def db_search_dialog():

    st.write("Ask a question to retrieve information from the database.")

    st.markdown("### Database Schema")

    st.button(
        "🗄️ students",
        help=(
            "Table Columns:\n"
            "id, name, email, department, year, cgpa, "
            "course_name, instructor, credits, grade"
        ),
        disabled=True
    )

    st.divider()

    question = st.text_input("Enter your question", key="db_question")

    if st.button("Search", use_container_width=True):

        if not question.strip():
            st.warning("Please enter a question.")

        else:
            with st.spinner("Searching the database..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/db-search",
                        json={"question": question},
                        timeout=120
                    )

                    response.raise_for_status()
                    data = response.json()

                    st.success("Database search completed!")
                    st.subheader("Answer")
                    st.markdown(data["answer"])

                except requests.exceptions.RequestException as e:
                    st.error(f"Backend error: {e}")


# Open selected dialog
if st.session_state.active_tool == "web":
    web_search_dialog()

elif st.session_state.active_tool == "db":
    db_search_dialog()
