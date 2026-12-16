import os
from dotenv import load_dotenv

from langchain_chroma import Chroma
#from langchain_community.document_loaders import UnstructuredFileLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_classic.chains import RetrievalQA
from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
import streamlit as st

# Load environment variables locally
load_dotenv()

# Configure Groq API key
# groq_api_key = st.secrets.get(
#     "GROQ_API_KEY",
#     os.getenv("GROQ_API_KEY")
# )

# Get API key from Streamlit Cloud or local .env
try:
    groq_api_key = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError("GROQ_API_KEY is not configured.")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.0,
    api_key=groq_api_key
)
#loading environment variables from .env file
#load_dotenv()

file_path = os.path.dirname(os.path.abspath((__file__)))

# Dedicated ChromaDB directory
chroma_path = os.path.join(file_path, "chroma_db")

os.makedirs(chroma_path, exist_ok=True)

#loading embedding model
embedding = HuggingFaceEmbeddings()

# define model specs
#llm = ChatGroq(model = "openai/gpt-oss-20b", temperature=0.0)

# processing file to db
def process_file_to_chromaDB(file_name):
    loader = PyPDFLoader(file_name)
    documents = loader.load()
    if not documents:
        raise ValueError("No readable content found in PDF.")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap = 500)
    text_chunk = text_splitter.split_documents(documents)
    vector_db = Chroma.from_documents(documents=text_chunk, persist_directory=chroma_path,embedding=embedding)
    return 0

# 
def answer_question(user_query):
    vector_db = Chroma(persist_directory=chroma_path,embedding_function=embedding)
    retriever = vector_db.as_retriever()
    prompt_template = """
    You are a helpful AI assistant that answers questions
    based on the uploaded document.

    Use the provided context to answer the question.

    Instructions:
    1. Understand the user's question carefully.
    2. For questions asking for highlights, summarize the
       important points from the available context.
    3. For summary requests, provide a structured summary.
    4. For specific questions, provide detailed answers.
    5. Organize answers using headings and bullet points.
    6. Do not invent information.
    7. If the answer is not available in the context,
       clearly mention that.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """

    PROMPT = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )
    qa_chain = RetrievalQA.from_chain_type(llm = llm, chain_type="stuff",retriever = retriever, chain_type_kwargs={"prompt": PROMPT})
    response = qa_chain.invoke({"query": user_query})
    answer = response["result"]
    return answer




# user query > embedding > similarty search > prompt > llm > response    
