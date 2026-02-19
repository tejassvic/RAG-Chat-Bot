# RAG Chat Bot

![Chatbot Interface](./screenshot/1.png)

A Retrieval-Augmented Generation (RAG) based Chatbot ecosystem designed for the DIT University website. It leverages Google's Gemini SDK for semantic embeddings and answer generation, FAISS for local offline vector search, and FastAPI via WebSockets for seamless real-time chat interactions.

## 🚀 Features
- **Intelligent Web Scraper**: Multi-threaded scraper to recursively crawl website domains.
- **Native Document Parsing**: Capable of reading PDFs, Word (DOCX), Excel (XLSX), and raw HTML.
- **Advanced Text Processing**: Document deduplication via SHA-256 and configurable chunk strategies using NLTK.
- **High-Performance Vector Search**: Uses FAISS indexing to match query vector distances locally.
- **Real-Time WebSockets**: Exposes the chatbot via an asynchronous WebSocket (`/ws/chat`) endpoint using FastAPI.

## 💻 Tech Stack
- Python 3.10+
- **Google Gemini 2.0 & text-embedding-004**
- **FastAPI & Uvicorn**
- **FAISS (Facebook AI Similarity Search)**
- **BeautifulSoup4, PyMuPDF, python-docx, pandas**
- **NLTK (Natural Language Toolkit)**

## 📂 Project Structure
```text
dit-ai-chatbot/
├── .env.example                 # Template for environment variables
├── requirements.txt             # List of dependencies
├── README.md                    # Project documentation
├── config.py                    # Centralized configuration constants
│
├── core/                        # The brain of the application
│   ├── chatbot.py               # Main RAG logic (Gemini + FAISS)
│   ├── embedder.py              # Script to generate FAISS embeddings 
│   └── web.py                   # FastAPI WebSocket server
│
├── data_pipeline/               # Scripts responsible for data ingestion
│   ├── scraper.py               # Web crawler for the university website
│   ├── files_ingest.py          # Native document extraction
│   └── cleaning_chunking.py     # Text deduplication and chunking
│
├── js/                          
│   └── chatbot-widget.js        # The frontend widget code (if applicable)
│
└── data/                        # Local generated data
    ├── raw/                     # Raw text files
    ├── files/                   # Downloaded PDFs, etc.
    ├── chunks.jsonl             # Processed text chunks
    ├── faiss_index.index        # Vector database
    └── doc_mapping.json         # Document metadata mapping
```

## 🛠️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd dit-ai-chatbot
   ```

2. **Install all dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables:**
   Rename `.env.example` to `.env` and add your Gemini API Key:
   ```env
   GOOGLE_API_KEY=your_google_gemini_api_key_here
   ```

## 🏃‍♂️ How to Run

Follow these steps exactly in order:

1. **Crawl Website Links:**
   ```bash
   python data_pipeline/scraper.py
   ```
2. **Extract Local Documents:**
   ```bash
   python data_pipeline/files_ingest.py
   ```
3. **Clean and Chunk the Data:**
   ```bash
   python data_pipeline/cleaning_chunking.py
   ```
4. **Generate Vector Embeddings:**
   ```bash
   python core/embedder.py
   ```
5. **Start the WebSocket Chat API:**
   ```bash
   uvicorn core.web:app --reload
   ```