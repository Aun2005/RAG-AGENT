from app.services.rag_service import rag_service

question = "What is normalization in DBMS?"

response = rag_service.ask_question(question)

print("\n--- FINAL AI ANSWER ---")
print(response["answer"])

print("\n--- SOURCES ---")

for source in response["sources"]:
    print(source)