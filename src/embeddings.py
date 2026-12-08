
from sentence_transformers import SentenceTransformer

# Load a pretrained embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Our example sentences
sentences = [
    "I love programming",
    "I enjoy coding",
    "The weather is very hot"
]

# Convert sentences into embeddings
embeddings = model.encode(sentences)

# Display results
for sentence, embedding in zip(sentences, embeddings):

    print("\nSentence:", sentence)

    print("Embedding:", embedding)

    print("Vector dimensions:", len(embedding))
