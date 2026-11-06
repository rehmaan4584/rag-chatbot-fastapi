import glob
import os
import re

import chromadb
from chromadb.utils import embedding_functions

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CHROMA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chroma_db")
CHAT_MODEL = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.8-flash")
BATCH_SIZE = 500  # number of files to index per batch
TOP_K = 3         # number of records to retrieve per query
ROLL_NO_RE = re.compile(r"\d{4}-[A-Za-z]{2,3}-\d{4}")

# Local embedding model (all-MiniLM-L6-v2, 384-dim) — no API quota, runs offline.
EMBED_FUNCTION = embedding_functions.DefaultEmbeddingFunction()


class RagService:
    def __init__(self, client):
        self.client = client
        self.chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)
        self.records_collection = self.chroma_client.get_or_create_collection(
            name="student_records",
            embedding_function=EMBED_FUNCTION,
        )

    def load_records(self):
        """Reads all student record files from disk (text + roll no metadata)."""
        paths = sorted(glob.glob(os.path.join(DATA_DIR, "**", "*"), recursive=True))
        records = []
        for path in paths:
            if os.path.isfile(path):
                with open(path, "r", encoding="utf-8") as f:
                    text = f.read().strip()
                if text:
                    roll_no = self._roll_no(text)
                    records.append((path, text, roll_no))
        return records

    @staticmethod
    def _roll_no(text):
        """Extracts the roll number from the record text (for exact-match filtering)."""
        match = re.search(r"Roll No:\s*([^\n]+)", text)
        return match.group(1).strip().upper() if match else None

    def setup_rag(self):
        """Embeds files in batches and stores them in the vector store (only on first run)."""
        already = self.records_collection.count()
        if already > 0:
            print(f"[RAG] {already} records already indexed, skipping re-embedding.")
            return

        records = self.load_records()
        for start in range(0, len(records), BATCH_SIZE):
            batch = records[start:start + BATCH_SIZE]
            documents = [text for _, text, _ in batch]
            metadatas = [{"roll_no": roll_no} for _, _, roll_no in batch]
            ids = [os.path.basename(path) for path, _, _ in batch]
            self.records_collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
            )
        print(f"[RAG] Indexed {len(records)} files.")

    def retrieve(self, question: str, top_k: int = TOP_K):
        """Runs dense (vector) search, plus an exact metadata filter when the question has a roll number."""
        roll_match = ROLL_NO_RE.search(question)
        if roll_match:
            exact = self.records_collection.query(
                query_texts=[question],
                n_results=top_k,
                where={"roll_no": roll_match.group(0).upper()},
            )
            if exact["documents"][0]:
                return "\n\n---\n\n".join(exact["documents"][0])

        results = self.records_collection.query(
            query_texts=[question],
            n_results=top_k,
        )
        return "\n\n---\n\n".join(results["documents"][0])

    def ask_rag(self, question: str):
        """Uses the retrieved records as context to generate an answer via the LLM."""
        retrieved_text = self.retrieve(question)
        prompt = f"""Answer only using the information below.
If the answer is not in this information, say "I don't know".
Information:
{retrieved_text}
Question: {question}"""

        rag_response = self.client.models.generate_content(
            model=CHAT_MODEL,
            contents=prompt,
        )
        return rag_response.text
