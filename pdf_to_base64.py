#!/usr/bin/env python3
"""
PDF to Base64 Converter

This script converts a PDF file to a base64 encoded string.
Usage: python pdf_to_base64.py path_to_pdf_file [output_file]
If output_file is not provided, the base64 string will be printed to console.

You can also run the script without arguments to open a file dialog
"""

import base64q
import sys
import os
import tkinter as tk
from tkinter import filedialog


def pdf_to_base64(pdf_path):
    """
    Convert a PDF file to a base64 encoded string.
    
    Args:
        pdf_path (str): Path to the PDF file
        
    Returns:
        str: Base64 encoded string of the PDF file
    """
    try:
        # Check if file exists
        if not os.path.isfile(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
        # Check if file is a PDF (basic check)
        if not pdf_path.lower().endswith('.pdf'):
            print("Warning: File does not have a .pdf extension. Proceeding anyway...")
        
        # Read binary data from the PDF file
        with open(pdf_path, 'rb') as pdf_file:
            pdf_data = pdf_file.read()
        
        # Encode the binary data to base64
        base64_encoded = base64.b64encode(pdf_data).decode('utf-8')
        
        return base64_encoded
    
    except Exception as e:
        print(f"Error converting PDF to base64: {e}")
        return None


def save_to_file(content, output_path):
    """
    Save content to a file.
    
    Args:
        content (str): Content to save
        output_path (str): Path to save the content to
    """
    try:
        with open(output_path, 'w') as f:
            f.write(content)
        print(f"Base64 string saved to {output_path}")
        return True
    except Exception as e:
        print(f"Error saving to file: {e}")
        return False


def select_file_dialog():
    """Open a file dialog to select a PDF file"""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    file_path = filedialog.askopenfilename(
        title="Select PDF file",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
    )
    root.destroy()
    return file_path if file_path else None


def select_save_file_dialog(default_filename=None):
    """Open a file dialog to select where to save the base64 string"""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    
    # If a default filename is provided, use it
    initial_file = default_filename if default_filename else "base64_output.txt"
    
    file_path = filedialog.asksaveasfilename(
        title="Save Base64 String As",
        defaultextension=".txt",
        initialfile=initial_file,
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    root.destroy()
    return file_path if file_path else None


def auto_save_to_file(base64_string, pdf_path):
    """Automatically save the base64 string to a file based on the PDF filename"""
    # Extract the base filename without extension
    base_filename = os.path.basename(pdf_path)
    base_name, _ = os.path.splitext(base_filename)
    
    # Create output filename
    output_filename = f"{base_name}_base64.txt"
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), output_filename)
    
    # Save to file
    return save_to_file(base64_string, output_path)


def main():
    # Check command line arguments
    if len(sys.argv) < 2:
        # No arguments provided, use GUI
        print("No arguments provided. Opening file selection dialog...")
        pdf_path = select_file_dialog()
        if not pdf_path:
            print("No file selected. Exiting.")
            sys.exit(1)
            
        # Ask if user wants to save to file
        print(f"Selected file: {pdf_path}")
        print("Do you want to save the base64 string to a file?")
        print("1: Yes - Auto save (fastest)")
        print("2: Yes - Choose location")
        print("3: No - Print to console")
        save_choice = input("Enter choice (1/2/3): ").strip()
        
        # Convert PDF to base64
        print("Converting PDF to base64...")
        base64_string = pdf_to_base64(pdf_path)
        
        if base64_string:
            if save_choice == '1':
                # Auto save
                success = auto_save_to_file(base64_string, pdf_path)
                if not success:
                    print("Failed to auto-save. Printing to console instead.")
                    print("Base64 encoded string:")
                    print(base64_string)
            elif save_choice == '2':
                # Get base filename for default save name
                base_filename = os.path.basename(pdf_path)
                base_name, _ = os.path.splitext(base_filename)
                default_filename = f"{base_name}_base64.txt"
                
                print("Opening save dialog...")
                output_path = select_save_file_dialog(default_filename)
                if output_path:
                    save_to_file(base64_string, output_path)
                else:
                    print("No save location selected. Printing to console.")
                    print("Base64 encoded string:")
                    print(base64_string)
            else:
                print("Base64 encoded string:")
                print(base64_string)
    else:
        # Arguments provided via command line
        pdf_path = sys.argv[1]
        
        # Convert PDF to base64
        base64_string = pdf_to_base64(pdf_path)
        
        if base64_string:
            # If output file is provided, save to file
            if len(sys.argv) > 2:
                output_path = sys.argv[2]
                save_to_file(base64_string, output_path)
            else:
                # Otherwise print to console
                print("Base64 encoded string:")
                print(base64_string)


if __name__ == "__main__":
    main()
