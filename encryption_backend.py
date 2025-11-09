"""
Encryption Backend Module
Provides AES and RSA encryption/decryption functionality for file protection.
"""

import os
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization


class AESEncryption:
    """Handles AES encryption and decryption operations."""

    def __init__(self, password: str):
        """
        Initialize AES encryption with a password.

        Args:
            password: User-provided password for encryption/decryption
        """
        self.password = password.encode()

    def _derive_key(self, salt: bytes) -> bytes:
        """
        Derive a cryptographic key from the password using PBKDF2.

        Args:
            salt: Random salt for key derivation

        Returns:
            Derived 32-byte key for AES-256
        """
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        return kdf.derive(self.password)

    def encrypt_file(self, input_file: str, output_file: str) -> bool:
        """
        Encrypt a file using AES-256 encryption.

        Args:
            input_file: Path to the file to encrypt
            output_file: Path where encrypted file will be saved

        Returns:
            True if encryption successful, False otherwise
        """
        try:
            # Generate random salt and IV
            salt = os.urandom(16)
            iv = os.urandom(16)

            # Derive encryption key
            key = self._derive_key(salt)

            # Read the original file
            with open(input_file, 'rb') as f:
                plaintext = f.read()

            # Create cipher and encrypt
            cipher = Cipher(
                algorithms.AES(key),
                modes.CBC(iv),
                backend=default_backend()
            )
            encryptor = cipher.encryptor()

            # Add PKCS7 padding
            padding_length = 16 - (len(plaintext) % 16)
            plaintext += bytes([padding_length]) * padding_length

            # Encrypt the data
            ciphertext = encryptor.update(plaintext) + encryptor.finalize()

            # Write salt + IV + ciphertext to output file
            with open(output_file, 'wb') as f:
                f.write(salt + iv + ciphertext)

            return True

        except Exception as e:
            print(f"Encryption error: {e}")
            return False

    def decrypt_file(self, input_file: str, output_file: str) -> bool:
        """
        Decrypt an AES-encrypted file.

        Args:
            input_file: Path to the encrypted file
            output_file: Path where decrypted file will be saved

        Returns:
            True if decryption successful, False otherwise
        """
        try:
            # Read encrypted file
            with open(input_file, 'rb') as f:
                data = f.read()

            # Extract salt, IV, and ciphertext
            salt = data[:16]
            iv = data[16:32]
            ciphertext = data[32:]

            # Derive decryption key
            key = self._derive_key(salt)

            # Create cipher and decrypt
            cipher = Cipher(
                algorithms.AES(key),
                modes.CBC(iv),
                backend=default_backend()
            )
            decryptor = cipher.decryptor()

            # Decrypt the data
            plaintext = decryptor.update(ciphertext) + decryptor.finalize()

            # Remove PKCS7 padding
            padding_length = plaintext[-1]
            plaintext = plaintext[:-padding_length]

            # Write decrypted data to output file
            with open(output_file, 'wb') as f:
                f.write(plaintext)

            return True

        except Exception as e:
            print(f"Decryption error: {e}")
            return False


class RSAEncryption:
    """Handles RSA encryption and decryption operations."""

    def __init__(self):
        """Initialize RSA encryption."""
        self.private_key = None
        self.public_key = None

    def generate_keys(self, password: str = None):
        """
        Generate RSA key pair.

        Args:
            password: Optional password to encrypt the private key
        """
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()

    def save_keys(self, private_key_path: str, public_key_path: str, password: str = None):
        """
        Save RSA keys to files.

        Args:
            private_key_path: Path to save private key
            public_key_path: Path to save public key
            password: Optional password to encrypt private key
        """
        # Determine encryption for private key
        encryption_algorithm = serialization.NoEncryption()
        if password:
            encryption_algorithm = serialization.BestAvailableEncryption(password.encode())

        # Save private key
        private_pem = self.private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=encryption_algorithm
        )
        with open(private_key_path, 'wb') as f:
            f.write(private_pem)

        # Save public key
        public_pem = self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        with open(public_key_path, 'wb') as f:
            f.write(public_pem)

    def load_keys(self, private_key_path: str, password: str = None):
        """
        Load RSA private key from file.

        Args:
            private_key_path: Path to private key file
            password: Password if private key is encrypted
        """
        with open(private_key_path, 'rb') as f:
            private_pem = f.read()

        password_bytes = password.encode() if password else None
        self.private_key = serialization.load_pem_private_key(
            private_pem,
            password=password_bytes,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()

    def load_public_key(self, public_key_path: str):
        """
        Load RSA public key from file.

        Args:
            public_key_path: Path to public key file
        """
        with open(public_key_path, 'rb') as f:
            public_pem = f.read()

        self.public_key = serialization.load_pem_public_key(
            public_pem,
            backend=default_backend()
        )

    def encrypt_file(self, input_file: str, output_file: str) -> bool:
        """
        Encrypt a file using hybrid encryption (RSA + AES).
        Uses AES for file encryption and RSA to encrypt the AES key.

        Args:
            input_file: Path to the file to encrypt
            output_file: Path where encrypted file will be saved

        Returns:
            True if encryption successful, False otherwise
        """
        try:
            if not self.public_key:
                raise ValueError("Public key not loaded")

            # Generate random AES key and IV
            aes_key = os.urandom(32)
            iv = os.urandom(16)

            # Read the original file
            with open(input_file, 'rb') as f:
                plaintext = f.read()

            # Encrypt file content with AES
            cipher = Cipher(
                algorithms.AES(aes_key),
                modes.CBC(iv),
                backend=default_backend()
            )
            encryptor = cipher.encryptor()

            # Add PKCS7 padding
            padding_length = 16 - (len(plaintext) % 16)
            plaintext += bytes([padding_length]) * padding_length

            # Encrypt the data
            ciphertext = encryptor.update(plaintext) + encryptor.finalize()

            # Encrypt AES key with RSA
            encrypted_key = self.public_key.encrypt(
                aes_key,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )

            # Write encrypted key length + encrypted key + IV + ciphertext
            with open(output_file, 'wb') as f:
                key_length = len(encrypted_key)
                f.write(key_length.to_bytes(4, byteorder='big'))
                f.write(encrypted_key)
                f.write(iv)
                f.write(ciphertext)

            return True

        except Exception as e:
            print(f"RSA Encryption error: {e}")
            return False

    def decrypt_file(self, input_file: str, output_file: str) -> bool:
        """
        Decrypt an RSA-encrypted file.

        Args:
            input_file: Path to the encrypted file
            output_file: Path where decrypted file will be saved

        Returns:
            True if decryption successful, False otherwise
        """
        try:
            if not self.private_key:
                raise ValueError("Private key not loaded")

            # Read encrypted file
            with open(input_file, 'rb') as f:
                data = f.read()

            # Extract encrypted AES key
            key_length = int.from_bytes(data[:4], byteorder='big')
            encrypted_key = data[4:4+key_length]
            iv = data[4+key_length:4+key_length+16]
            ciphertext = data[4+key_length+16:]

            # Decrypt AES key with RSA
            aes_key = self.private_key.decrypt(
                encrypted_key,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )

            # Decrypt file content with AES
            cipher = Cipher(
                algorithms.AES(aes_key),
                modes.CBC(iv),
                backend=default_backend()
            )
            decryptor = cipher.decryptor()

            # Decrypt the data
            plaintext = decryptor.update(ciphertext) + decryptor.finalize()

            # Remove PKCS7 padding
            padding_length = plaintext[-1]
            plaintext = plaintext[:-padding_length]

            # Write decrypted data to output file
            with open(output_file, 'wb') as f:
                f.write(plaintext)

            return True

        except Exception as e:
            print(f"RSA Decryption error: {e}")
            return False
