
import re

def sentence_chunker(text):

    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    chunks = []

    for sentence in sentences:
        if sentence:
            chunks.append(sentence)

    return chunks


text = """
Python is a programming language.
It is used in AI development.
RAG combines retrieval and generation.
"""

chunks = sentence_chunker(text)

for i, chunk in enumerate(chunks):
    print(f"Chunk {i + 1}: {chunk}")
