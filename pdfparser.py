import fitz  # PyMuPDF

def parse_pdf(file_path):
    doc = fitz.open(file_path)
    data = {"pages": []}
    
    for page_num, page in enumerate(doc):
        text = page.get_text("text")
        data["pages"].append({
            "page_number": page_num + 1,
            "text": text.strip()
        })
    
    doc.close()
    return data
