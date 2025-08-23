import os
from PIL import Image
import pytesseract
from pdf2image import convert_from_path

import re
import pprint

import sqlite3
import shutil

INPUT_DIR = 'invoices_input'
PROCESSED_DIR = 'invoices_processed'
DB_FILE = 'invoices.db'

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

def parse_invoice_text(text):
    invoice_data = {
        'vendor_name': None,
        'invoice_date': None,
        'total_amount': None
    }

    date_pattern = re.compile(r'\b(\d{1,2}/\d{1,2}/\d{2,4})\b')
    total_pattern = re.compile(r'(?:Total|Amount Due|Balance)[\s:]*\$?([\d,]+\.\d{2})')

    lines = text.split('\n')
    for line in lines:
        if line.strip():
            invoice_data['vendor_name'] = line.strip()
            break
    
    date_match = date_pattern.search(text)
    if date_match:
        invoice_data['invoice_date'] = date_match.group(1)

    total_match = total_pattern.search(text)
    if total_match:
        amount_str = total_match.group(1).replace('.', '')
        invoice_data['total_amount'] = float(amount_str)

    return invoice_data

def setup_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS invoices (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        vendor_name TEXT,
                        invoice_date TEXT,
                        total_amount REAL,
                        source_file TEXT NOT NULL,
                        processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                   
                    )
                   ''')
    conn.commit()
    conn.close()
    print(f"Database setup complete: {DB_FILE}")

def insert_invoice_data(data, filename):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO invoices (vendor_name, invoice_date, total_amount, source_file)
        VALUES (?, ?, ?, ?)
    ''', (data['vendor_name'], data['invoice_date'], data['total_amount'], filename))

    conn.commit()
    conn.close()

    print(f"Inserted invoice data into database: {DB_FILE}")

if __name__ == "__main__":

    setup_database()
    
    files_to_process = [f for f in os.listdir(INPUT_DIR) if os.path.isfile(os.path.join(INPUT_DIR, f))]

    if not files_to_process:
        print(f"No files found in {INPUT_DIR}. Please add some invoices to process.")

    else:
        print(f"Found {len(files_to_process)} invoices to process...")
    for filename in files_to_process:
        source_path = os.path.join(INPUT_DIR, filename)

        extracted_text = extract_text_from(source_path)
        if extracted_text:
            print("\n--- PARSING EXTRACTED TEXT ---\n")
            parsed_data = parse_invoice_text(extracted_text)

            if parsed_data and parsed_data['total_amount']:
                insert_invoice_data(parsed_data, filename)
            else:
                print(f"Could not parse required data from {filename}. Skipping database insert.")

            

            destination_path = os.path.join(PROCESSED_DIR, filename)
            shutil.move(source_path, destination_path)
            print(f"Moved {filename} to the '{PROCESSED_DIR}' folder.\n")

    print("Processing complete.")

