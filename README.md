```markdown
# Automated Invoice Processor

## Project Overview

This project is a local, automated pipeline for extracting structured data from unstructured invoice documents (PDFs and images). It watches an input folder for new invoices, uses Optical Character Recognition (OCR) to read the text, parses key information like vendor name, date, and total amount, and stores the results in a local SQLite database.

This serves as a foundational example of Intelligent Document Processing (IDP), a high-value enterprise automation task.

## Features

-   **Multi-Format Support:** Processes both PDF and common image formats (`.jpg`, `.png`, etc.).
-   **OCR Powered:** Uses the Tesseract OCR engine to digitize document text.
-   **Rule-Based Parsing:** Extracts key data fields using Regular Expressions.
-   **Data Persistence:** Stores extracted information in a structured SQLite database for easy querying and analysis.
-   **Automated File Handling:** Automatically moves processed files to a separate directory to prevent duplicate processing.

## Tech Stack

-   **Language:** Python 3
-   **Core Libraries:**
    -   `pytesseract`: A Python wrapper for Google's Tesseract-OCR Engine.
    -   `pdf2image`: A library to convert PDF files into images that Tesseract can read.
    -   `Pillow`: For image processing.
    -   `sqlite3`: For database interaction.
-   **System Dependencies:**
    -   Tesseract OCR Engine
    -   Poppler (a PDF rendering library required by `pdf2image`)

## Project Structure

```
invoice-processor/
├── invoices_input/         # Drop new PDF/JPG invoices here
├── invoices_processed/     # Processed files are moved here
├── invoices.db             # The SQLite database file (auto-generated)
├── main.py                 # The main application script
├── venv/                   # Python virtual environment (ignored by git)
└── .gitignore              # Specifies files for git to ignore
```

## Setup and Installation

### 1. Clone the Repository

```bash
git clone https://github.com/abdkhaleel/invoice-processor.git
cd invoice-processor
```

### 2. Install System Dependencies

You must install Tesseract and Poppler on your system.

**On Ubuntu / Debian:**
```bash
sudo apt update
sudo apt install tesseract-ocr poppler-utils
```

**On macOS (using Homebrew):**
```bash
brew install tesseract poppler
```

**On Windows:**
1.  **Tesseract:** Download and run the installer from [Tesseract at UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki). **Important:** During installation, ensure you check the box to add Tesseract to your system's `PATH`.
2.  **Poppler:** Download the latest binary from [this blog post](https://blog.alivate.com.au/poppler-windows/), unzip it somewhere permanent (e.g., `C:\poppler`), and add its `bin` folder to your system's `PATH`.

### 3. Set Up Python Environment

It is highly recommended to use a virtual environment.

```bash
# Create a virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# On Windows, use: venv\Scripts\activate
```

### 4. Install Python Libraries

Install all the required packages using pip.

```bash
pip install -r requirements.txt
```
*(Note: Create a `requirements.txt` file with the content below for easy installation.)*

**`requirements.txt` file:**
```
pytesseract
pdf2image
Pillow
```

## How to Use

1.  **Add Invoices:** Place one or more invoice files (PDF, JPG, PNG) into the `invoices_input` folder.
2.  **Run the Script:** Execute the main script from your terminal:
    ```bash
    python main.py
    ```
3.  **Check the Results:**
    -   The script will print the processing status and extracted data for each file.
    -   Once finished, the invoice files will be moved from `invoices_input` to `invoices_processed`.
    -   A new file, `invoices.db`, will be created or updated. You can use a tool like [DB Browser for SQLite](https://sqlitebrowser.org/) to open this file and view the `invoices` table.

## Future Improvements

This project provides a solid local foundation. The next logical steps are:

-   **Improve Parsing:** Enhance the regular expressions to handle more invoice layouts and extract more fields (e.g., line items, invoice number).
-   **Query Script:** Create a separate Python script (`query_data.py`) to ask questions of the database, such as "What was our total spend with vendor X?".
-   **Cloud Migration:** Transition this local architecture to a scalable, serverless cloud solution on Google Cloud Platform:
    -   **GCS Bucket:** Replace the local `invoices_input` folder.
    -   **Cloud Function:** Replace the `main.py` script, triggered by file uploads to GCS.
    -   **Document AI:** Replace the local Tesseract/Regex engine with Google's powerful pre-trained Invoice Parser for much higher accuracy across varied layouts.
    -   **BigQuery:** Replace the SQLite database with a serverless data warehouse for large-scale analysis.
```

---

### **A Small Suggestion for Your Code**

I noticed a tiny bug in your `parse_invoice_text` function. This line:

```python
amount_str = total_match.group(1).replace('.', '')
```

will incorrectly convert an amount like `"57,915.00"` to `5791500` because it removes the decimal point. The correct way is to only remove the comma:

```python
# Correction
amount_str = total_match.group(1).replace(',', '') # Only remove the comma
invoice_data['total_amount'] = float(amount_str)
```

You might want to update this in your `main.py` for more accurate data storage.
