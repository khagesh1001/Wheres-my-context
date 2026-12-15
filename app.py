
import os
import streamlit as st

from rag_utility import process_file_to_chromaDB, answer_question



st.set_page_config(
    page_title="Where's My Context?",
    page_icon="🧐",
    layout="wide"
)

file_path = os.path.dirname(os.path.abspath(__file__))



st.markdown("""
<style>

    /* Main heading */
    .main-title {
        font-size: 38px;
        font-weight: 750;
        color: #2563EB;
        margin-bottom: 0px;
    }

    .subtitle {
        color: #64748B;
        font-size: 16px;
        margin-bottom: 30px;
    }

    /* Upload container */
    .upload-card {
        background-color: rgba(37, 99, 235, 0.06);
        border: 2px dashed #3B82F6;
        border-radius: 15px;
        padding: 25px;
        text-align: center;
        margin-bottom: 20px;
    }

    .upload-icon {
        font-size: 42px;
    }

    .upload-heading {
        font-size: 20px;
        font-weight: 600;
    }

    .upload-description {
        color: #64748B;
        font-size: 14px;
    }

    /* Document information card */
    .document-card {
        background-color: rgba(34, 197, 94, 0.08);
        border: 1px solid #86EFAC;
        border-radius: 12px;
        padding: 18px;
        margin-top: 15px;
        margin-bottom: 20px;
    }

    .document-name {
        font-size: 17px;
        font-weight: 600;
    }

    .document-info {
        color: #64748B;
        font-size: 13px;
    }

    /* Section headings */
    .section-heading {
        font-size: 21px;
        font-weight: 650;
        margin-top: 25px;
        margin-bottom: 12px;
    }

</style>
""", unsafe_allow_html=True)




st.markdown(
    '<div class="main-title">🧐 Where\'s My Context?</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Lost in documentation? '
    'Don\'t worry, I\'ve got the context. (Hopefully.) 🤖</div>',
    unsafe_allow_html=True
)




st.markdown(
    '<div class="upload-card">'
    '<div class="upload-icon">📄</div>'
    '<div class="upload-heading">Upload your document</div>'
    '<div class="upload-description">'
    'Upload a PDF and let AI help you understand its content.'
    '<br>Supported format: PDF'
    '</div></div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Choose your PDF file",
    type=["pdf"],
    label_visibility="collapsed"
)




if uploaded_file is not None:

    file_size = uploaded_file.size / (1024 * 1024)

    st.markdown(
        f"""
        <div class="document-card">
            <div class="document-name">📕 {uploaded_file.name}</div>
            <div class="document-info">
                PDF Document &nbsp; | &nbsp;
                {file_size:.2f} MB
            </div>
            <div style="color:#16A34A; margin-top:8px;
                        font-weight:600;">
                ✓ Document uploaded successfully
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Save uploaded document
    save_path = os.path.join(file_path, uploaded_file.name)

    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    # Process document
    if st.button(
        "⚡ Process Document",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("Processing your document..."):

            process_file_to_chromaDB(save_path)

            st.session_state.document_processed = True

        st.success("Your document is ready for questions!")




st.markdown(
    '<div class="section-heading">💡 What would you like to know?</div>',
    unsafe_allow_html=True
)

suggested_questions = [
    "Give me a summary of this document",
    "What are the key highlights?",
    "What are the main findings?",
    "Explain the conclusion"
]

# Store selected question
if "selected_question" not in st.session_state:
    st.session_state.selected_question = ""

# Display suggested questions
col1, col2 = st.columns(2)

with col1:

    if st.button(
        "📋 Summarize this document",
        use_container_width=True
    ):
        st.session_state.selected_question = suggested_questions[0]

    if st.button(
        "🔍 Identify the main findings",
        use_container_width=True
    ):
        st.session_state.selected_question = suggested_questions[2]


with col2:

    if st.button(
        "⭐ What are the key highlights?",
        use_container_width=True
    ):
        st.session_state.selected_question = suggested_questions[1]

    if st.button(
        "📖 Explain the conclusion",
        use_container_width=True
    ):
        st.session_state.selected_question = suggested_questions[3]



user_query = st.text_area(
    "Ask your question about the document",
    value=st.session_state.selected_question,
    placeholder="Example: What are the key takeaways?",
    height=100
)



if st.button(
    "🚀 Get Answer",
    type="primary",
    use_container_width=True
):

    if not st.session_state.get("document_processed", False):

        st.warning("Please upload and process a document first.")

    elif user_query.strip():

        with st.spinner("Finding your context..."):

            answer = answer_question(user_query)

        st.markdown("### ✨ AI Response")

        st.markdown(answer)

    else:
        st.warning("Please enter a question.")

st.markdown("---")

st.markdown(
    "<h4 style='text-align: center;'>POWERED BY</h4>",
    unsafe_allow_html=True
)

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown("🦜 **LangChain**")

with col2:
    st.markdown("🗄️ **ChromaDB**")

with col3:
    st.markdown("🤗 **HuggingFace**")

with col4:
    st.markdown("⚡ **Groq**")

with col5:
    st.markdown("🎈 **Streamlit**")

st.markdown("---")

st.caption(
    "Built with ❤️ using Generative AI and RAG"
)

st.caption(
    "© 2026 Where's My Context? | AI Document Assistant"
)