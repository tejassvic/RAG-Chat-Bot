import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
import hashlib
import json
import nltk
from nltk.tokenize import sent_tokenize
from tqdm import tqdm
from config import TEXT_OUTPUT_DIR, CHUNKS_FILE, CHUNK_SIZE, OVERLAP

nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)


def read_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"[READ ERROR] {filepath}: {e}")
        return ""

def clean_text(text):
    """Additional cleaning before chunking."""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z0-9.,;:?!()\-\n ]", "", text)
    return text.strip()

def content_hash(text):
    """Generate a unique hash for duplicate detection."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def deduplicate_texts(texts):
    """Remove duplicate or near-duplicate documents."""
    seen = set()
    unique = []
    for text in texts:
        h = content_hash(text)
        if h not in seen:
            seen.add(h)
            unique.append(text)
    return unique

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    """Split text into overlapping chunks."""
    sentences = sent_tokenize(text)
    chunks = []
    current_chunk = []
    word_count = 0

    for sentence in sentences:
        words = sentence.split()
        if word_count + len(words) > chunk_size:
            chunks.append(" ".join(current_chunk))
            overlap_words = current_chunk[-overlap:] if overlap < len(current_chunk) else current_chunk
            current_chunk = overlap_words.copy()
            word_count = len(current_chunk)
        current_chunk.extend(words)
        word_count += len(words)

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks

def process_cleaned_folder():
    texts = []

    for file in tqdm(os.listdir(TEXT_OUTPUT_DIR), desc="Loading files"):
        if not file.endswith(".txt"):
            continue
        path = os.path.join(TEXT_OUTPUT_DIR, file)
        text = read_file(path)
        if not text.strip():
            continue
        text = clean_text(text)
        texts.append(text)

    print(f"\nDeduplicating {len(texts)} documents...")
    unique_texts = deduplicate_texts(texts)
    print(f"{len(unique_texts)} unique documents remain.\n")

    print("Chunking documents...")
    all_chunks = []
    for doc_id, text in enumerate(unique_texts):
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "doc_id": doc_id,
                "chunk_id": i,
                "text": chunk
            })

    os.makedirs(os.path.dirname(CHUNKS_FILE), exist_ok=True)
    with open(CHUNKS_FILE, "w", encoding="utf-8") as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"\n✅ Cleaning & chunking complete! Total chunks: {len(all_chunks)}")
    print(f"📄 Saved at: {CHUNKS_FILE}")

if __name__ == "__main__":
    try:
        import nltk
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        import nltk
        nltk.download('punkt')

    process_cleaned_folder()
    print("DONE")
