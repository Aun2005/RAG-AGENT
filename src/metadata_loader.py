
import pymupdf


def load_pdf_with_metadata(file_path):

    doc = pymupdf.open(file_path)

    documents = []

    for page_number, page in enumerate(doc, start=1):

        text = page.get_text().strip()

        if text:

            document = {
                "text": text,
                "page": page_number,
                "source": file_path
            }

            documents.append(document)

    doc.close()

    return documents
