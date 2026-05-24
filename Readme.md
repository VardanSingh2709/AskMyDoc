# 📄 AskMyDoc

A simple AI-powered app that lets you upload PDF documents and ask questions about them in plain English.

Built with **Streamlit**, **LangChain**, **FAISS**, and **Groq**.

---

## 🚀 Features

- Upload one or more PDF files
- Ask questions about the content
- AI answers using only what's in your documents
- Supports multiple PDFs at once
- Chat history shown in the UI
- Clear everything with one click

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Streamlit | Web UI |
| LangChain | AI pipeline |
| FAISS | Vector search (find relevant chunks) |
| HuggingFace Embeddings | Convert text to vectors |
| Groq (LLaMA 3.1) | LLM for answering questions |
| PyPDF | Read PDF files |

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourname/AskMyDoc.git
cd AskMyDoc
```

### 2. Create a virtual environment

```bash
python -m venv myenv
myenv\Scripts\activate      # Windows
source myenv/bin/activate   # Mac/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_groq_api_key_here
```

Get a free Groq API key at [console.groq.com](https://console.groq.com)

### 5. Run the app

```bash
python -m streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 📁 Project Structure

```
AskMyDoc/
├── app.py               # Main application code
├── requirements.txt     # Python dependencies
├── .env                 # API keys (not pushed to GitHub)
├── .gitignore           # Files to exclude from git
└── README.md            # This file
```

---

## 🔒 Environment Variables

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Your Groq API key |

---

## 📝 Usage

1. Run the app
2. Upload one or more PDFs using the sidebar
3. Wait for indexing to complete
4. Type your question in the chat box
5. Get answers based on your documents

---

## ⚠️ Notes

- The app only answers from the uploaded documents — it won't make things up
- Large PDFs may take a few seconds to index
- Refreshing the page clears all uploaded files and chat history