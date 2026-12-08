from app.services.rag_service import rag_service

question = "What is normalization in DBMS?"

results = rag_service.search_documents(question)

print("\n--- SEARCH RESULTS ---")

for result in results:

    print("\nFilename:", result["filename"])
    print("Chunk:", result["chunk_number"])
    print("Similarity:", result["similarity"])
    print("Text:", result["text"][:300])