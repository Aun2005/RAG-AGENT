
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Our sentences
sentences = [
    "I love programming",
    "I enjoy coding",
    "The weather is very hot"
]

# Convert sentences into vectors
embeddings = model.encode(sentences)

# Compare vectors using cosine similarity
similarity = cosine_similarity(embeddings)

# Display results
print("Similarity Matrix:")

print(similarity)
