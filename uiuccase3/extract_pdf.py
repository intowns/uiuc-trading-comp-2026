import PyPDF2

def extract_text_from_pdf(pdf_path):
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
    return text

if __name__ == "__main__":
    pdf_path = r"c:\Users\winst\OneDrive\Desktop\uiuccase3\UIUC_Trading_Competition_Case_Packet-3 (1).pdf"
    text = extract_text_from_pdf(pdf_path)
    print(text)