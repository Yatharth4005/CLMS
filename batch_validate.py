#!/usr/bin/env python3
import os
import sys
import argparse
import re
import subprocess
import glob
from datetime import datetime

def detect_doc_type(file_name):
    """Detect document type from filename."""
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

def extract_name_from_filename(file_name):
    """Try to extract name from filename."""
    # Try to extract name from filename patterns like "NAME - DOCTYPE" or similar
    match = re.match(r"(.+?)(\s*-\s*.+)?$", file_name)
    if match:
        return match.group(1).strip()
    return file_name

def process_file(file_path, pass_key):
    """Process a single file using validate_document.py script."""
    # Get filename for document type detection
    file_name = os.path.basename(file_path)
    file_name_without_ext = os.path.splitext(file_name)[0]
    
    # Detect document type
    doc_type = detect_doc_type(file_name_without_ext)
    
    # Extract name from filename
    name = extract_name_from_filename(file_name_without_ext)
    
    # Create timestamp for output file
    timestamp = datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
    
    # Create output filename with timestamp
    output_dir = os.path.dirname(file_path)
    output_filename = f"{timestamp}_{file_name_without_ext}.txt"
    output_path = os.path.join(output_dir, output_filename)
    
    # Get the path to validate_document.py (in the same directory as this script)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    validate_script = os.path.join(script_dir, "validate_document.py")
    
    # Run validate_document.py with appropriate parameters
    try:
        print(f"\nProcessing: {file_name}")
        print(f"Document type: {doc_type}, Name: {name}")
        
        # Build command
        cmd = [
            sys.executable,  # Use the current Python interpreter
            validate_script,
            "--file", file_path,
            "--type", doc_type,
            "--name", name,
            "--passkey", pass_key
        ]
        
        # Run the command
        subprocess.run(cmd, check=True)
        
        return True
    except subprocess.SubprocessError as e:
        print(f"Error processing file {file_path}: {str(e)}")
        return False

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Batch validate documents using TSL Generative AI API")
    parser.add_argument("-f", "--folder", dest="folder_path", default="", 
                        help="Path to the folder containing documents (uses current directory if not provided)")
    parser.add_argument("-p", "--passkey", dest="pass_key", default=os.environ.get("TSUISL_PASSKEY", ""), 
                        help="API passkey (or set TSUISL_PASSKEY env var)")
    
    args = parser.parse_args()
    folder_path = args.folder_path
    
    # If no folder path is provided, use the current directory
    if not folder_path:
        folder_path = os.getcwd()
    
    # Check if folder exists
    if not os.path.isdir(folder_path):
        print(f"Error: Folder not found: {folder_path}")
        sys.exit(1)
    
    # Find all PDF, JPG, JPEG, and PNG files in the folder
    file_patterns = [
        os.path.join(folder_path, "*.pdf"),
        os.path.join(folder_path, "*.jpg"),
        os.path.join(folder_path, "*.jpeg"),
        os.path.join(folder_path, "*.png")
    ]
    
    files = []
    for pattern in file_patterns:
        files.extend(glob.glob(pattern))
    
    # Sort files by name
    files.sort()
    
    if not files:
        print(f"No document files found in {folder_path}")
        sys.exit(0)
    
    print(f"Found {len(files)} document files in {folder_path}")
    
    # Process each file
    success_count = 0
    for i, file_path in enumerate(files):
        print(f"\nProcessing file {i+1} of {len(files)}")
        if process_file(file_path, args.pass_key):
            success_count += 1
    
    print(f"\nBatch processing complete. Processed {len(files)} files with {success_count} successes.")

if __name__ == "__main__":
    main()
