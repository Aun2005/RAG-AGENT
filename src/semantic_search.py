
from sentence_transformers import SentenceTransformer
import faiss

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Our document chunks
chunks = [
    "Python is a programming language.",
    "Java is used for software development.",
    "Machine learning is a branch of artificial intelligence.",
    "RAG combines retrieval and generation.",
    "Cricket is a popular sport."
]

# Convert document chunks into embeddings
embeddings = model.encode(chunks)

# Convert to float32
embeddings = embeddings.astype("float32")

# Get vector dimensions
dimension = embeddings.shape[1]

# Create FAISS index
index = faiss.IndexFlatL2(dimension)

# Store document embeddings
index.add(embeddings)

# Ask user for a question
question = input("Ask your question: ")

# Convert question into embedding
question_embedding = model.encode([question])

# Convert question embedding to float32
question_embedding = question_embedding.astype("float32")

# Search for the 2 most relevant chunks
distances, indices = index.search(question_embedding, k=2)

# Display results
print("\nRelevant results:")

for i in indices[0]:
    print(chunks[i])
