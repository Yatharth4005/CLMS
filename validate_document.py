#!/usr/bin/env python3
import os
import sys
import base64
import json
import argparse
import re
import subprocess
import requests
from datetime import datetime
import tempfile

def get_file_extension(file_path):
    """Get the file extension without the dot and convert to lowercase."""
    return os.path.splitext(file_path)[1].lstrip('.').lower()

def detect_doc_type(file_name, provided_doc_type=None):
    """Detect document type from filename or use provided type if valid."""
    valid_doc_types = ["AADHAR", "PASSBOOK", "PF", "ESI", "WORKMAN"]
    
    # If DocType is provided and valid, use it
    if provided_doc_type in valid_doc_types:
        return provided_doc_type
    
    # Check for specific document types in order of priority
    if re.search(r"WORKMAN|workman|WORK MAN|work man", file_name, re.IGNORECASE):
        return "WORKMAN"
    elif re.search(r"ESI|esi|ESIC|esic|insurance", file_name, re.IGNORECASE):
        return "ESI"
    elif re.search(r"PF|pf|PROVIDENT|provident|fund", file_name, re.IGNORECASE):
        return "PF"
    elif re.search(r"PASSBOOK|passbook|PASS BOOK|pass book|bank|account", file_name, re.IGNORECASE):
        return "PASSBOOK"
    elif re.search(r"AADHAR|aadhar|AADHAAR|aadhaar|adhar|ADHAR|uid|UID", file_name, re.IGNORECASE):
        return "AADHAR"
    
    # Default to AADHAR if no match found
    print("Warning: Could not detect document type from filename. Defaulting to AADHAR.")
    return "AADHAR"

def convert_file_to_base64(file_path):
    """Convert file to base64 with optional compression for large files."""
    # Get file size in MB
    file_size = os.path.getsize(file_path) / (1024 * 1024)
    print(f"File size: {file_size:.2f} MB")
    
    # If file is larger than 5MB, try to compress it
    if file_size > 5:
        print("File is larger than 5MB. Attempting to compress...")
        
        # Create a temporary file for the compressed output
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
            temp_file_path = temp_file.name
        
        try:
            # Check if ImageMagick is available
            try:
                # Try to use ImageMagick if available
                subprocess.run(['magick', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                print("Using ImageMagick to compress the file...")
                
                # Compress the file
                subprocess.run([
                    'magick', 'convert', '-density', '150', '-quality', '60', 
                    '-compress', 'JPEG', file_path, temp_file_path
                ], check=True)
                
                # Check if compression was successful
                if os.path.exists(temp_file_path):
                    new_size = os.path.getsize(temp_file_path) / (1024 * 1024)
                    print(f"Compressed file size: {new_size:.2f} MB")
                    
                    if new_size < file_size:
                        print("Using compressed file for conversion.")
                        with open(temp_file_path, 'rb') as f:
                            file_bytes = f.read()
                        os.unlink(temp_file_path)
                        return base64.b64encode(file_bytes).decode('utf-8')
            except (subprocess.SubprocessError, FileNotFoundError):
                print("ImageMagick not found or compression failed.")
        except Exception as e:
            print(f"Compression failed: {e}. Using original file.")
        
        if file_size > 20:
            print(f"Warning: File is very large ({file_size:.2f}MB). API may reject files larger than 20MB.")
    
    # Use original file if compression failed or wasn't needed
    with open(file_path, 'rb') as f:
        file_bytes = f.read()
    return base64.b64encode(file_bytes).decode('utf-8')

def validate_document(base64_string, doc_ext, doc_type, name, pass_key, file_path):
    """Send document to validation API and return result.

    The file_path is used only for logging and for inferring the
    name from the filename when a name is not explicitly provided.
    """
    # If name is not provided, try to extract it from filename
    if not name and file_path:
        file_name = os.path.basename(file_path)
        file_name_without_ext = os.path.splitext(file_name)[0]

        # Try to extract name from filename patterns like "NAME - DOCTYPE" or similar
        match = re.match(r"(.+?)(\s*-\s*.+)?$", file_name_without_ext)
        if match:
            name = match.group(1).strip()
        else:
            name = file_name_without_ext
    
    # Create the JSON payload
    payload = {
        "passkey": pass_key,
        "Doc_string": base64_string,
        "Doc_ext": doc_ext,
        "Doc_type": doc_type,
        "Name": name
    }
    
    if file_path:
        print(f"Validating document: {file_path}")
    else:
        print("Validating document (file path not provided)")
    print(f"Document type: {doc_type}, Name: {name}")
    
    try:
        # Send request to API
        response = requests.post(
            "https://asia-south1-tsl-generative-ai.cloudfunctions.net/TSUISL_Data_Validation",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=70
        )
        
        # Try to format the JSON response for better readability
        try:
            return json.dumps(response.json(), indent=2)
        except:
            # Return raw response if JSON parsing fails
            return response.text
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Validate a document using TSL Generative AI API")
    parser.add_argument("-f", "--file", dest="file_path", required=True, help="Path to the document file")
    parser.add_argument("-t", "--type", dest="doc_type", default="AADHAR", help="Document type (AADHAR, PASSBOOK, PF, ESI, WORKMAN)")
    parser.add_argument("-n", "--name", dest="name", default="", help="Name of the person")
    parser.add_argument("-p", "--passkey", dest="pass_key", default=os.environ.get("TSUISL_PASSKEY", ""), help="API passkey (or set TSUISL_PASSKEY env var)")
    
    args = parser.parse_args()
    file_path = args.file_path
    
    try:
        # Check if file exists
        if not os.path.isfile(file_path):
            print(f"Error: File not found: {file_path}")
            sys.exit(1)
        
        # Get file extension
        extension = get_file_extension(file_path)
        if extension not in ["pdf", "jpg", "jpeg", "png"]:
            print(f"Error: Unsupported file type: {extension}. Supported types are: pdf, jpg, jpeg, png")
            sys.exit(1)
        
        # Get filename for document type detection
        file_name = os.path.basename(file_path)
        file_name_without_ext = os.path.splitext(file_name)[0]
        
        # Detect document type if not explicitly provided
        detected_doc_type = detect_doc_type(file_name_without_ext, args.doc_type)
        
        # Convert file to base64
        print("Converting file to base64...")
        base64_string = convert_file_to_base64(file_path)
        
        # Validate document
        result = validate_document(
            base64_string,
            extension,
            detected_doc_type,
            args.name,
            args.pass_key,
            file_path,
        )
        
        # Output result
        print("\nValidation Result:")
        print(result)
        
        # Save result to a text file with the same name as the input file
        output_file = os.path.splitext(file_path)[0] + ".txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
        print(f"\nResult saved to: {output_file}")
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        sys.exit(1)
