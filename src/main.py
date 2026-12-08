
from src.document_loader import load_pdf
from src.text_splitter import split_text
from src.pdf_search import PDFSearch

# PDF location
file_path = "documents/dbms_notes.pdf"

# Load PDF
print("Loading PDF...")

text = load_pdf(file_path)

# Split text
print("Splitting PDF into chunks...")

chunks = split_text(
    text,
    chunk_size=200,
    overlap=40
)

print("Total chunks:", len(chunks))

# Create search engine
search_engine = PDFSearch()

# Create FAISS index
search_engine.create_index(chunks)

# Ask questions
while True:

    question = input(
        "\nAsk a question (type exit to stop): "
    )

    if question.lower() == "exit":
        break

    results = search_engine.search(
        question,
        k=min(3, len(chunks))
    )

    print("\nRelevant information:")

    for i, result in enumerate(results):

        print(f"\nResult {i + 1}:")
        print(result)
