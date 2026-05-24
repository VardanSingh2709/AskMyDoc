import os
import tempfile
import streamlit as st
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

load_dotenv(override=True)

st.set_page_config(page_title="AskMyDoc", page_icon="📄")
st.title("📄 AskMyDoc")
st.caption("Upload PDFs. Ask anything.")

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
llm = ChatGroq(model="llama-3.1-8b-instant")

PROMPT = ChatPromptTemplate.from_template("""
You are a helpful assistant. Answer using ONLY the context below.
If not found, say "I couldn't find that in the documents."
Also consider the chat history for follow-up questions.

Chat History:
{history}

Context:
{context}

Question:
{question}

Answer:
""")

if "index" not in st.session_state:
    st.session_state.index = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "indexed_files" not in st.session_state:
    st.session_state.indexed_files = []

with st.sidebar:
    st.header("📂 Upload PDFs")
    uploaded_files = st.file_uploader(
        "Upload one or more PDFs",
        type="pdf",
        accept_multiple_files=True
    )

    if uploaded_files:
        new_files = []
        for f in uploaded_files:
            if f.name not in st.session_state.indexed_files:
                new_files.append(f.name)


        if new_files:
            with st.spinner(f"Indexing {len(new_files)} new file(s)..."):
                all_docs = []
                for file in uploaded_files:
                    if file.name not in st.session_state.indexed_files:
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                            tmp.write(file.read())
                            tmp_path = tmp.name

                        pages = PyPDFLoader(tmp_path).load()
                        os.remove(tmp_path)

                        docs = RecursiveCharacterTextSplitter(
                            chunk_size=800,
                            chunk_overlap=100
                        ).split_documents(pages)

                        for doc in docs:
                            doc.metadata["source"] = file.name

                        all_docs.extend(docs)
                        st.session_state.indexed_files.append(file.name)

                if all_docs:
                    if st.session_state.index is None:
                        st.session_state.index = FAISS.from_documents(all_docs, embeddings)
                    else:
                        new_index = FAISS.from_documents(all_docs, embeddings)
                        st.session_state.index.merge_from(new_index)

            st.success(f"✅ Indexed: {', '.join(new_files)}")

    if st.session_state.indexed_files:
        st.markdown("### 📋 Indexed Files")
        for name in st.session_state.indexed_files:
            st.markdown(f"- {name}")

    if st.button("🗑️ Clear All"):
        st.session_state.index = None
        st.session_state.messages = []
        st.session_state.indexed_files = []
        st.rerun()

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

question = st.chat_input("Ask a question about your PDFs...")

if question:
    if st.session_state.index is None:
        st.warning("Please upload at least one PDF first.")
    else:
        st.session_state.messages.append({"role": "user", "content": question})
        st.chat_message("user").write(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                results = st.session_state.index.similarity_search(question, k=4)

                context = "\n\n".join([
                    f"[{d.metadata.get('source', '?')} - Page {d.metadata.get('page', '?')}]: {d.page_content}"
                    for d in results
                ])

                history = "\n".join([
                    f"{m['role'].capitalize()}: {m['content']}"
                    for m in st.session_state.messages[-6:]
                ])

                chain = (
                    {
                        "context": RunnablePassthrough(),
                        "question": RunnablePassthrough(),
                        "history": RunnablePassthrough()
                    }
                    | PROMPT
                    | llm
                    | StrOutputParser()
                )

                answer = chain.invoke({
                    "context": context,
                    "question": question,
                    "history": history
                })

                st.write(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})