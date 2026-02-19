import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import faiss
import os
import numpy as np
import google.generativeai as genai
from google.api_core import exceptions
from config import INDEX_FILE, DOC_MAPPING_FILE, EMBED_MODEL, GENERATIVE_MODEL, GOOGLE_API_KEY, TOP_K


genai.configure(api_key=GOOGLE_API_KEY)

class CollegeChatbot:
    """
    A RAG-based chatbot for a college, using FAISS for retrieval 
    and the Gemini API for generation.
    """

    def __init__(self, index_path, mapping_path, embed_model, gen_model):
        """
        Initializes the chatbot by loading models, the FAISS index, 
        and the document mapping.
        """
        print("Initializing chatbot...")
        self.embed_model_name = embed_model

        try:
            self.model = genai.GenerativeModel(gen_model)
            print(f"Loading FAISS index from: {index_path}")
            self.index = faiss.read_index(index_path)
            print(f"Loading document mapping from: {mapping_path}")
            with open(mapping_path, "r", encoding="utf-8") as f:
                self.doc_map = json.load(f)
            print("Chatbot initialized successfully.")

        except FileNotFoundError as e:
            print(f"FATAL ERROR: Missing required file: {e.filename}")
            print("Please make sure the index and mapping files are in the correct location.")
            exit()
        except Exception as e:
            print(f"FATAL ERROR during initialization: {e}")
            exit()

    def embed_query(self, query):
        """
        Embeds a single user query using the correct task_type.
        """
        try:
            result = genai.embed_content(
                model=self.embed_model_name,
                content=query,
                task_type="RETRIEVAL_QUERY"
            )
            return result['embedding']
        except exceptions.GoogleAPICallError as e:
            print(f"Error embedding query: {e}")
            return None
        except Exception as e:
            print(f"An unexpected error occurred during query embedding: {e}")
            return None

    def search_index(self, query_vector):
        """
        Searches the FAISS index for the most relevant document chunks.
        """
        if query_vector is None:
            return []

        query_vector_np = np.array([query_vector]).astype("float32")
        distances, indices = self.index.search(query_vector_np, TOP_K)

        retrieved_chunks = []
        for i in indices[0]:
            if i != -1:
                retrieved_chunks.append(self.doc_map[i])

        return retrieved_chunks

    def generate_answer(self, query, context_chunks):
        """
        Generates a final answer using Gemini, based on the query and retrieved context.
        """

        context_str = "\n\n---\n\n".join([chunk['text'] for chunk in context_chunks])
        prompt = f"""
You are a professional and helpful college chatbot.
Your task is to answer the user's query following these critical rules:

**CRITICAL RULES:**
1.  You MUST answer based *only* on the "PROVIDED CONTEXT" below.
2.  DO NOT use any external knowledge.
3.  DO NOT make assumptions or infer information not explicitly stated in the context.
4.  Your *entire* response MUST be formatted using HTML tags. Do not use Markdown or plain text. (e.g., use `<p>Hello</p>`, `<ul><li>Item 1</li></ul>`, `<b>Bold</b>`).
5.  **Fallback:** If the context does not contain the information to answer the query, you MUST respond with *only* this exact HTML:
    `<p>I'm sorry, I don't have that information in my knowledge base.</p>`
6.  **Greetings:** If the query is a simple greeting (like "Hi" or "Hello"), respond with a friendly HTML greeting (e.g., `<p>Hello! How can I help you today?</p>`) and ignore Rule 5.

---
PROVIDED CONTEXT:
{context_str}
---

USER QUERY:
{query}

ANSWER (HTML only):
"""

        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except exceptions.GoogleAPICallError as e:
            print(f"Error generating answer: {e}")
            return "I'm sorry, I encountered an error while processing your request."
        except Exception as e:
            print(f"An unexpected error occurred during answer generation: {e}")
            try:
                if response.prompt_feedback.block_reason:
                    print(f"Response blocked due to: {response.prompt_feedback.block_reason}")
                    return "I'm sorry, I'm unable to provide a response to that query."
            except:
                pass
            return "I'm sorry, I encountered an unexpected error."

    def ask(self, query):
        """
        The main public method to ask the chatbot a question.
        Orchestrates the entire process.
        """
        query_vector = self.embed_query(query)
        context_chunks = self.search_index(query_vector)
        if not context_chunks:
            return "I'm sorry, I don't have that information in my knowledge base."
        answer = self.generate_answer(query, context_chunks)
        return answer.replace(r'```html', '').replace('```', '').replace('`', '').strip()


try:
    bot = CollegeChatbot(
        index_path=INDEX_FILE,
        mapping_path=DOC_MAPPING_FILE,
        embed_model=EMBED_MODEL,
        gen_model=GENERATIVE_MODEL
    )
except Exception as e:
    print(f"Failed to start the chatbot: {e}")