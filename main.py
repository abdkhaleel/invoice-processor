import os
from PIL import Image
import pytesseract
from pdf2image import convert_from_path

INPUT_DIR = 'invoices_input'
PROCESSED_DIR = 'invoices_processed'

def extract_text_from(doc_path):
    print(f"Processing document: {doc_path}")
    _, file_extension = os.path.splitext(doc_path)
    full_text = ""

    try:
        if file_extension.lower() == '.pdf':
            images = convert_from_path(doc_path)
            for i, image in enumerate(images):
                print(f"    - Reading page {i + 1}...")
                text = pytesseract.image_to_string(image, lang='eng')
                full_text += text + "\n"

        elif file_extension.lower() in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
            print("    - Reading image...")
            text = pytesseract.image_to_string(doc_path, lang='eng')
            full_text = text

        else:
            print(f"Unsupported file type: {file_extension}")
            return None
        
    except Exception as e:
        print(f"Error processing {doc_path}: {e}")
        return None
    
    return full_text

if __name__ == "__main__":
    
    if not os.path.isdir(INPUT_DIR):
        print(f"Input directory {INPUT_DIR} does not exist. Please create it and add some invoices.")
    else:
        files_to_process = [f for f in os.listdir(INPUT_DIR) if os.path.isfile(os.path.join(INPUT_DIR, f))]

        if not files_to_process:
            print(f"No files found in {INPUT_DIR}. Please add some invoices to process.")

        else:
            first_file = files_to_process[0]
            file_path = os.path.join(INPUT_DIR, first_file)

            extracted_text = extract_text_from(file_path)
            if extracted_text:
                print("\n--- EXTRACTED TEXT ---")
                print(extracted_text)
                print("----------------------")

