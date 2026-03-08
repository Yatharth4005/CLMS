# Document Validation System

This system allows you to validate documents through the TSL Generative AI API. It automatically converts documents to base64 and sends them to the validation service, returning structured data extracted from the documents.

## Features

- **Automatic Document Type Detection**: Automatically detects document types from filenames
- **Multiple Document Types Support**: AADHAR, PASSBOOK, PF, ESI, WORKMAN
- **Batch Processing**: Process hundreds of documents in a single command
- **Text File Output**: Results are saved as text files with the same name as the input files
- **Cross-Platform Support**: Works on Windows, macOS, and Linux

## Requirements

- Python 3.6 or higher
- Required Python packages: `requests`
- Document files in PDF, JPG, JPEG, or PNG format
- Optional: ImageMagick for file compression

## Scripts

This system consists of two main Python scripts:

1. `validate_document.py` - For processing a single document
2. `batch_validate.py` - For processing multiple documents in a folder

## Usage

### API key (required)

The API passkey is **not** stored in the repo. Set it in one of these ways:

1. **Environment variable** (recommended):  
   Set `TSUISL_PASSKEY` to your passkey before running any script.
   - Windows (PowerShell): `$env:TSUISL_PASSKEY = "your_passkey"`
   - Windows (CMD): `set TSUISL_PASSKEY=your_passkey`
   - Linux/macOS: `export TSUISL_PASSKEY=your_passkey`
2. **Command line**: Use `-p` or `--passkey` with `validate_document.py` or `batch_validate.py`.
3. **GUI**: Enter the passkey in the Settings tab of the Document Validator GUI.

Optional: copy `.env.example` to `.env`, add `TSUISL_PASSKEY=your_passkey`, and use a library like `python-dotenv` to load it (`.env` is gitignored).

### Installation

Before using the scripts, install the required package:

```bash
pip install requests
```

### Single Document Processing

To validate a single document:

```bash
python validate_document.py --file "path/to/your/document.pdf"
```

#### Parameters:

- `--file` or `-f`: Path to the document (required)
- `--type` or `-t`: Type of document (optional, will be auto-detected if not provided)
- `--name` or `-n`: Name of the person (optional, will try to extract from filename if not provided)
- `--passkey` or `-p`: API passkey (optional; or set the `TSUISL_PASSKEY` environment variable)

#### Example:

```bash
python validate_document.py --file "C:\Documents\RAJU-AADHAR.pdf"
```

### Batch Processing

To validate multiple documents in a folder:

```bash
python batch_validate.py --folder "path/to/your/documents/folder"
```

#### Parameters:

- `--folder` or `-f`: Path to the folder containing documents (optional, uses current directory if not provided)
- `--passkey` or `-p`: API passkey (optional; or set the `TSUISL_PASSKEY` environment variable)

#### Example:

```bash
python batch_validate.py --folder "F:\CLMS Sample 1 20-05-2025\Ashoka Enterprises"
```

## Document Type Detection

The system automatically detects document types based on the filename:

1. First, it looks for exact matches of document types: AADHAR, PASSBOOK, PF, ESI, WORKMAN
2. If no exact match is found, it looks for common patterns:
   - AADHAR: adhar, aadhar, aadhaar, uid
   - PASSBOOK: pass, bank, account
   - PF: pf, provident, fund
   - ESI: esi, insurance
   - WORKMAN: work, labor, labour, employee
3. If no pattern is matched, it defaults to AADHAR

## Output

For each processed document, the system:

1. Displays the validation result in the console
2. Saves the result as a text file with the same name as the input file but with a .txt extension

## File Size Handling

The API has a size limit for document uploads. The scripts include automatic file size checking and compression:

- Files smaller than 5MB are sent as-is
- Files larger than 5MB will attempt to be compressed using ImageMagick (if installed)
- Files larger than 20MB may be rejected by the API with a "413 Request Entity Too Large" error

### Installing ImageMagick (Optional)

To enable automatic compression of large files, install ImageMagick:

1. Download from [ImageMagick's official website](https://imagemagick.org/script/download.php)
2. During installation, ensure you check the option to add ImageMagick to your system PATH
3. Restart your terminal session after installation

## Benefits

This implementation offers several advantages:

1. **Cross-platform compatibility**: Works on Windows, macOS, and Linux
2. **Robust error handling**: Comprehensive try-except blocks for reliable operation
3. **Clean code organization**: Well-commented code with logical function organization
4. **Easy maintenance**: Python's extensive libraries make future enhancements easier
5. **Minimal dependencies**: Only requires Python and the requests library

## Troubleshooting

- If you get a "File not found" error, check that the file path is correct
- If you get a "413 Request Entity Too Large" error, the file is too large for the API. Try:
  - Installing ImageMagick for automatic compression
  - Manually reducing the file size before processing
  - Splitting large documents into smaller parts
- If document type detection is not working correctly, try explicitly specifying the document type using the `-DocType` parameter
