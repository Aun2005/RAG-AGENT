from app.services.llm_service import generate_answer

question = "What is normalization in DBMS?"

context = """
Normalization is a database design process
used to organize data and reduce redundancy.
It helps maintain data consistency.
"""

answer = generate_answer(question, context)

print("\n--- GEMINI ANSWER ---")
print(answer)