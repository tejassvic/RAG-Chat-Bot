import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import faiss
import os
import numpy as np
from tqdm import tqdm
import google.generativeai as genai
from config import INDEX_FILE, CHUNKS_FILE, DOC_MAPPING_FILE, EMBED_MODEL, GOOGLE_API_KEY


genai.configure(api_key=GOOGLE_API_KEY)


def embed_texts(texts):
    """Embed a list of texts using Google's Gemini embeddings."""
    embeddings = []
    for i in tqdm(range(0, len(texts), 20), desc="Embedding chunks"):
        batch = texts[i:i+20]

        try:
            resp = genai.embed_content(
                model=EMBED_MODEL,
                content=batch,
                task_type="RETRIEVAL_DOCUMENT" 
            )
            batch_embeddings = resp['embedding']
            embeddings.extend(batch_embeddings)
        except Exception as e:
            print(f"\nError embedding batch {i}-{i+20}: {e}")
            print("Skipping this batch.")
            pass

    return embeddings

texts = []
doc_map = []
empty_chunks_skipped = 0
malformed_lines = 0

print(f"Loading chunks from {CHUNKS_FILE}...")

with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
    for line_number, line in enumerate(f):
        try:
            obj = json.loads(line)

            # --- START OF FIX ---
            # Use .get() for safer access and check if the text is empty or None
            chunk_text = obj.get("text")

            if not chunk_text or not chunk_text.strip():
                empty_chunks_skipped += 1
                continue  # Skip this empty chunk
            # --- END OF FIX ---

            texts.append(chunk_text)
            doc_map.append({
                "doc_id": obj.get("doc_id", "unknown_doc"),
                "chunk_id": obj.get("chunk_id", line_number),
                "text": chunk_text
            })

        except json.JSONDecodeError:
            malformed_lines += 1
            print(f"Warning: Skipping malformed JSON line {line_number+1}")
            continue

print(f"Successfully loaded {len(texts)} valid chunks.")
if empty_chunks_skipped > 0:
    print(f"Skipped {empty_chunks_skipped} empty/whitespace chunks.")
if malformed_lines > 0:
    print(f"Skipped {malformed_lines} malformed JSON lines.")

if not texts:
    print("Error: No valid text chunks were loaded. Exiting.")
    exit()

print("Starting embedding process...")
vectors = embed_texts(texts)

# Filter out any 'None' results if your helper function added them
valid_vectors = [v for v in vectors if v is not None]
if not valid_vectors:
    print("Error: No vectors were successfully generated. Exiting.")
    exit()

dim = len(valid_vectors[0])
print(f"Embedding dimension: {dim}")

print("Building FAISS index...")
index = faiss.IndexFlatL2(dim)
index.add(np.array(valid_vectors, dtype="float32"))
faiss.write_index(index, INDEX_FILE)

valid_doc_map = [doc for doc, vec in zip(doc_map, vectors) if vec is not None]

print(f"Saving {len(valid_doc_map)} document mappings...")
with open(DOC_MAPPING_FILE, "w", encoding="utf-8") as f:
    json.dump(valid_doc_map, f, ensure_ascii=False, indent=2)

print(f"✅ FAISS index saved: {INDEX_FILE}")
print(f"✅ Doc mapping saved: {DOC_MAPPING_FILE}")
