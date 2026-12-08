import pymupdf

def load_pdf(file_path):
    doc = pymupdf.open(file_path)

    extracted_text = ""

    for page in doc:
        extracted_text += page.get_text() + "\n"

    doc.close()

    return extracted_text