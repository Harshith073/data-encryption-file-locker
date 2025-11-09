# File Locker - Secure File Encryption Tool

A local file protection tool designed to encrypt and lock confidential files using AES or RSA algorithms. This application provides a simple graphical interface built with tkinter and a robust encryption backend using the cryptography library, emphasizing data security and privacy without cloud dependency.

## Features

- **Multiple Encryption Algorithms**
  - AES-256 encryption with password protection
  - RSA hybrid encryption (RSA + AES for large files)

- **User-Friendly GUI**
  - Simple and intuitive tkinter interface
  - Drag-and-drop file selection (single or multiple files)
  - Folder batch processing
  - Custom output directory selection

- **Robust Security**
  - PBKDF2 key derivation with SHA-256
  - 100,000 iterations for password-based encryption
  - Secure random salt and IV generation
  - PKCS7 padding for AES
  - OAEP padding for RSA

- **Activity Logging**
  - Comprehensive activity tracking
  - JSON-based log storage
  - Statistics and filtering capabilities
  - Export functionality

- **Privacy-Focused**
  - 100% local processing
  - No cloud dependency
  - No data transmission
  - Secure file storage

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Manual Installation

```bash
pip install cryptography
```

## Usage

### Starting the Application

```bash
python file_locker.py
```

### Encrypting Files with AES

1. Click **"Add Files"** or **"Add Folder"** to select files
2. Select **"AES"** from the Algorithm dropdown
3. Enter a strong password
4. Choose an output directory
5. Click **"Encrypt Files"**
6. Your encrypted files will be saved with `.encrypted` extension

### Decrypting Files with AES

1. Select the encrypted files (`.encrypted` extension)
2. Select **"AES"** algorithm
3. Enter the same password used for encryption
4. Choose an output directory
5. Click **"Decrypt Files"**
6. Original files will be restored

### Encrypting Files with RSA

1. **Generate or Load RSA Keys:**
   - Select **"RSA"** algorithm (RSA options will appear)
   - Click **"Generate RSA Keys"** and save both private and public keys
   - OR click **"Load Public Key"** if you have existing keys

2. **Encrypt Files:**
   - Add files to encrypt
   - Click **"Encrypt Files"**
   - Files will be encrypted with hybrid RSA+AES encryption

### Decrypting Files with RSA

1. Select **"RSA"** algorithm
2. Click **"Load Private Key"** and select your private key file
3. Enter the password protecting your private key
4. Add encrypted files
5. Click **"Decrypt Files"**

## Security Best Practices

1. **Password Strength:**
   - Use passwords with at least 12 characters
   - Include uppercase, lowercase, numbers, and symbols
   - Never reuse passwords

2. **Key Management:**
   - Store RSA private keys in a secure location
   - Never share private keys
   - Back up keys securely
   - Use strong passwords to protect private keys

3. **File Safety:**
   - Always verify encryption was successful before deleting original files
   - Keep backups of important files
   - Store encrypted files in secure locations

4. **Activity Logs:**
   - Review activity logs regularly
   - Export and archive logs for audit purposes
   - Clear logs if they contain sensitive information

## Project Structure

```
data-encryption-file-locker/
├── file_locker.py          # Main GUI application
├── encryption_backend.py   # AES and RSA encryption implementation
├── activity_logger.py      # Activity logging system
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── encryption_activity.log # Activity log (generated at runtime)
```

## Technical Details

### AES Encryption

- **Algorithm:** AES-256-CBC
- **Key Derivation:** PBKDF2 with SHA-256
- **Iterations:** 100,000
- **Salt:** 16 bytes (random)
- **IV:** 16 bytes (random)
- **Padding:** PKCS7

### RSA Encryption

- **Key Size:** 2048 bits
- **Algorithm:** Hybrid RSA + AES
- **RSA Padding:** OAEP with SHA-256
- **AES Component:** AES-256-CBC
- **Note:** File content is encrypted with AES, AES key is encrypted with RSA

### File Format

**AES Encrypted File:**
```
[16 bytes: salt][16 bytes: IV][N bytes: ciphertext]
```

**RSA Encrypted File:**
```
[4 bytes: key_length][key_length bytes: encrypted_key][16 bytes: IV][N bytes: ciphertext]
```

## Activity Log Format

Activity logs are stored in JSON format:

```json
[
  {
    "timestamp": "2025-11-09T10:30:45.123456",
    "operation": "encrypt",
    "file": "document.pdf",
    "full_path": "/path/to/document.pdf",
    "algorithm": "AES",
    "status": "success",
    "details": "Encrypted to /output/document.pdf.encrypted"
  }
]
```

## Features in Detail

### Multi-File Processing
- Select multiple files at once
- Process entire folders recursively
- Batch encryption/decryption operations

### Activity Logging
- Real-time activity tracking
- Success/failure status
- Timestamp recording
- File path tracking
- Algorithm identification
- Detailed error messages

### GUI Features
- Clean, modern interface
- Real-time status updates
- Progress indication
- Error handling with user-friendly messages
- Activity log viewer
- Statistics dashboard

## Troubleshooting

### "Decryption failed - wrong password or corrupted file"
- Verify you're using the correct password
- Ensure the file hasn't been modified
- Check that you're using the correct algorithm (AES/RSA)

### "Failed to load private key"
- Verify the key file is a valid PEM format
- Check the password is correct
- Ensure the key file isn't corrupted

### "Output directory does not exist"
- Create the directory first or select an existing one
- Check write permissions for the directory

### GUI doesn't respond during encryption
- This is normal for large files
- The application uses threading to prevent freezing
- Wait for the completion message

## Security Considerations

- **Password Storage:** This application does NOT store passwords. You must remember your encryption passwords.
- **Key Security:** RSA private keys are protected with password encryption.
- **Local Only:** All operations are performed locally. No data is sent to any server.
- **Log Privacy:** Activity logs contain file paths. Secure or delete logs if needed.

## Limitations

- **File Size:** RSA encryption has practical limits (~190 bytes per chunk). The hybrid approach solves this.
- **Performance:** Large files may take time to encrypt/decrypt.
- **Memory:** Very large files are loaded into memory during processing.

## Contributing

This is an educational project demonstrating secure file encryption. Feel free to:
- Report bugs
- Suggest features
- Submit improvements
- Fork and modify

## License

This project is provided as-is for educational and personal use.

## Disclaimer

This tool is designed for legitimate file protection purposes. Users are responsible for:
- Remembering their passwords (passwords cannot be recovered)
- Backing up important files before encryption
- Complying with applicable laws regarding encryption
- Secure key management

**Important:** Always keep backups of important files. Lost passwords or corrupted encrypted files cannot be recovered.

## Contact

For issues, questions, or suggestions, please open an issue in the project repository.

---

**Remember:** Security is only as strong as your password. Choose strong, unique passwords and keep them safe!
