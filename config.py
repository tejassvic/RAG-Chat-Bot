import os


# MISC
START_URL = "https://www.dituniversity.edu.in"
THREAD_LIMIT = 10
CHUNK_SIZE = 800                                # Approx words per chunk
OVERLAP = 150 


# Web
HOST = "127.0.0.1"
PORT = 8000                        

# Folders
TEXT_OUTPUT_DIR = "./data/raw"
FILE_OUTPUT_DIR = "./data/files"


# Files
CHUNKS_FILE = "./data/chunks.jsonl"             # JSONL file for chunks
INDEX_FILE = "./data/faiss_index.index"
DOC_MAPPING_FILE = "./data/doc_mapping.json"    # store original text per vector


# AI
EMBED_MODEL = "models/text-embedding-004"
TOP_K = 10                                 # No. of nearest vectors for context retrieval
GENERATIVE_MODEL = "gemini-2.0-flash"
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", None)

if GOOGLE_API_KEY is None:
    print("FATAL: GOOGLE_API_KEY environment variable not set.")
    print("Please set the GOOGLE_API_KEY environment variable before running.")
    exit()






