"""
Example Usage Script
Demonstrates how to use the encryption backend programmatically.
"""

import os
from encryption_backend import AESEncryption, RSAEncryption
from activity_logger import ActivityLogger


def example_aes_encryption():
    """Example: Encrypt and decrypt a file using AES."""
    print("\n=== AES Encryption Example ===")

    # Create a test file
    test_file = "test_document.txt"
    with open(test_file, 'w') as f:
        f.write("This is a confidential document!\nIt contains sensitive information.")

    print(f"Created test file: {test_file}")

    # Encrypt the file
    password = "MySecurePassword123!"
    encryptor = AESEncryption(password)

    encrypted_file = "test_document.txt.encrypted"
    success = encryptor.encrypt_file(test_file, encrypted_file)

    if success:
        print(f"✓ File encrypted successfully: {encrypted_file}")
    else:
        print("✗ Encryption failed")
        return

    # Decrypt the file
    decrypted_file = "test_document_decrypted.txt"
    decryptor = AESEncryption(password)
    success = decryptor.decrypt_file(encrypted_file, decrypted_file)

    if success:
        print(f"✓ File decrypted successfully: {decrypted_file}")

        # Verify content
        with open(decrypted_file, 'r') as f:
            content = f.read()
            print(f"Decrypted content: {content}")
    else:
        print("✗ Decryption failed")

    # Clean up
    for file in [test_file, encrypted_file, decrypted_file]:
        if os.path.exists(file):
            os.remove(file)

    print("✓ Test files cleaned up")


def example_rsa_encryption():
    """Example: Encrypt and decrypt a file using RSA."""
    print("\n=== RSA Encryption Example ===")

    # Create a test file
    test_file = "test_confidential.txt"
    with open(test_file, 'w') as f:
        f.write("Highly confidential information!\nProtected by RSA encryption.")

    print(f"Created test file: {test_file}")

    # Generate RSA keys
    rsa_encryptor = RSAEncryption()
    rsa_encryptor.generate_keys()
    print("✓ RSA keys generated")

    # Save keys
    private_key_file = "temp_private_key.pem"
    public_key_file = "temp_public_key.pem"
    key_password = "KeyPassword123!"

    rsa_encryptor.save_keys(private_key_file, public_key_file, key_password)
    print(f"✓ Keys saved: {private_key_file}, {public_key_file}")

    # Encrypt with public key
    encrypted_file = "test_confidential.txt.encrypted"
    success = rsa_encryptor.encrypt_file(test_file, encrypted_file)

    if success:
        print(f"✓ File encrypted successfully: {encrypted_file}")
    else:
        print("✗ Encryption failed")
        return

    # Decrypt with private key
    rsa_decryptor = RSAEncryption()
    rsa_decryptor.load_keys(private_key_file, key_password)
    print("✓ Private key loaded")

    decrypted_file = "test_confidential_decrypted.txt"
    success = rsa_decryptor.decrypt_file(encrypted_file, decrypted_file)

    if success:
        print(f"✓ File decrypted successfully: {decrypted_file}")

        # Verify content
        with open(decrypted_file, 'r') as f:
            content = f.read()
            print(f"Decrypted content: {content}")
    else:
        print("✗ Decryption failed")

    # Clean up
    for file in [test_file, encrypted_file, decrypted_file, private_key_file, public_key_file]:
        if os.path.exists(file):
            os.remove(file)

    print("✓ Test files and keys cleaned up")


def example_activity_logging():
    """Example: Using the activity logger."""
    print("\n=== Activity Logging Example ===")

    # Create logger
    logger = ActivityLogger("example_activity.log")

    # Log some activities
    logger.log_activity("encrypt", "/path/to/file1.txt", "AES", "success", "File encrypted successfully")
    logger.log_activity("encrypt", "/path/to/file2.pdf", "RSA", "success", "File encrypted with RSA")
    logger.log_activity("decrypt", "/path/to/file1.txt.encrypted", "AES", "success", "File decrypted")
    logger.log_activity("decrypt", "/path/to/file3.doc", "AES", "failed", "Wrong password")

    print("✓ Activities logged")

    # Get statistics
    stats = logger.get_statistics()
    print("\nActivity Statistics:")
    print(f"  Total operations: {stats['total_operations']}")
    print(f"  Encryptions: {stats['encryptions']}")
    print(f"  Decryptions: {stats['decryptions']}")
    print(f"  Successful: {stats['successful']}")
    print(f"  Failed: {stats['failed']}")
    print(f"  AES operations: {stats['aes_operations']}")
    print(f"  RSA operations: {stats['rsa_operations']}")

    # Get recent logs
    recent_logs = logger.get_recent_logs(3)
    print("\nRecent Activities:")
    for log in recent_logs:
        print(f"  [{log['timestamp']}] {log['operation'].upper()} - {log['file']} ({log['algorithm']}) - {log['status']}")

    # Clean up
    if os.path.exists("example_activity.log"):
        os.remove("example_activity.log")

    print("\n✓ Example log cleaned up")


def main():
    """Run all examples."""
    print("=" * 60)
    print("File Locker - Example Usage")
    print("=" * 60)

    try:
        example_aes_encryption()
        example_rsa_encryption()
        example_activity_logging()

        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
