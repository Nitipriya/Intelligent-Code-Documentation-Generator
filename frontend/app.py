import streamlit as st
import requests
import re

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="Code Documentation Assistant", layout="wide")
st.title("🤖 Intelligent Code Documentation Assistant")

# -----------------------------------
# SESSION STATE
# -----------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []   
if "last_repo" not in st.session_state:
    st.session_state.last_repo = None
if "readme" not in st.session_state:
    st.session_state.readme = None


def add_message(role: str, content: str):
    st.session_state.messages.append({"role": role, "content": content})


# -----------------------------------
# BACKEND HELPERS
# -----------------------------------
def ingest_repo(repo_url: str):
    repo_url = repo_url.strip()
    try:
        res = requests.post(f"{API}/ingest", json={"repo_url": repo_url})
        if res.status_code == 200:
            return True, res.json()
        else:
            return False, res.text
    except Exception as e:
        return False, str(e)


def chat_backend(message: str):
    try:
        res = requests.post(f"{API}/chat", json={"message": message})
        if res.status_code == 200:
            return res.json().get("answer", "No answer from backend.")
        else:
            return f"Error from backend: {res.text}"
    except Exception as e:
        return f"Error talking to backend: {e}"


def generate_docs():
    try:
        res = requests.post(f"{API}/generate-docs")
        if res.status_code == 200:
            return res.json().get("readme", "")
        else:
            return f"Error from backend: {res.text}"
    except Exception as e:
        return f"Error calling generate-docs: {e}"


# -----------------------------------
# RENDER CHAT HISTORY
# -----------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# -----------------------------------
# CHAT INPUT (like ChatGPT)
# -----------------------------------
user_input = st.chat_input("Send a message or paste a GitHub repo link (e.g. https://github.com/psf/requests)")

if user_input:
    clean = user_input.strip()
    add_message("user", clean)
    with st.chat_message("user"):
        st.markdown(clean)

    # detect GitHub URL
    is_repo = re.search(r"(https?://github\.com/\S+)", clean)

    # If GitHub link → INGEST
    if is_repo:
        repo_url = is_repo.group(1)
        st.session_state.last_repo = repo_url

        with st.chat_message("assistant"):
            st.markdown(f"🔍 Ingesting repository:\n`{repo_url}` ...")

        ok, result = ingest_repo(repo_url)

        with st.chat_message("assistant"):
            if ok:
                msg = "✅ Repository ingested successfully! You can now ask questions about this codebase."
            else:
                msg = f"❌ Failed to ingest repository:\n```\n{result}\n```"
            st.markdown(msg)
            add_message("assistant", msg)

    # Otherwise, normal chat ALWAYS
    else:
        answer = chat_backend(clean)
        with st.chat_message("assistant"):
            st.markdown(answer)
        add_message("assistant", answer)


# -----------------------------------
# GENERATE DOCS SECTION (Right-side small button)
# -----------------------------------
st.markdown("---")
st.subheader("📄 Generate Documentation (README)")

# Custom CSS to reduce button size and right-align it tightly
st.markdown("""
    <style>
        .small-btn > button {
            padding: 0.35rem 0.6rem !important;
            font-size: 0.85rem !important;
            border-radius: 6px !important;
        }
    </style>
""", unsafe_allow_html=True)

left, right = st.columns([0.75, 0.25])

with right:
    generate_btn = st.container()
    with generate_btn:
        st.markdown('<div class="small-btn">', unsafe_allow_html=True)
        btn_clicked = st.button("Generate README", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

if btn_clicked:
    with st.spinner("Generating README..."):
        readme = generate_docs()
        st.session_state.readme = readme
        with st.chat_message("assistant"):
            st.markdown("### 📘 Generated README")
            st.code(readme, language="markdown")
        add_message("assistant", "📘 README generated successfully!")

# Show README preview + download
if st.session_state.readme:
    st.code(st.session_state.readme, language="markdown")
    st.download_button(
        "⬇ Download README.md",
        st.session_state.readme,
        file_name="README_GENERATED.md",
        mime="text/markdown"
    )
