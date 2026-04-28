import os
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.exceptions import InvalidTag

class DecryptionError(Exception):
    pass

def generate_key_from_password(password: str, salt: bytes, length: int = 32) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=length,
        salt=salt,
        iterations=480000,
    )
    return kdf.derive(password.encode())

def encrypt_data(data: bytes, password: str, algorithm: str = 'AES-GCM') -> bytes:
    salt = os.urandom(16)
    key = generate_key_from_password(password, salt)
    
    if algorithm == 'AES-GCM':
        aead = AESGCM(key)
        nonce = os.urandom(12)  # 96 bits for AES-GCM
    elif algorithm == 'ChaCha20':
        aead = ChaCha20Poly1305(key)
        nonce = os.urandom(12)  # 96 bits for ChaCha20-Poly1305
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")
        
    encrypted_data = aead.encrypt(nonce, data, None)
    
    # Store: algorithm(1 byte), salt(16 bytes), nonce(12 bytes), encrypted_data
    algo_byte = b'\x01' if algorithm == 'AES-GCM' else b'\x02'
    return algo_byte + salt + nonce + encrypted_data

def decrypt_data(encrypted_blob: bytes, password: str) -> bytes:
    if len(encrypted_blob) < 30:
        raise ValueError("Invalid encrypted data format.")
    algo_byte = encrypted_blob[0:1]
    salt = encrypted_blob[1:17]
    nonce = encrypted_blob[17:29]
    encrypted_data = encrypted_blob[29:]
    
    algorithm = 'AES-GCM' if algo_byte == b'\x01' else 'ChaCha20'
    key = generate_key_from_password(password, salt)
    
    try:
        if algorithm == 'AES-GCM':
            aead = AESGCM(key)
            data = aead.decrypt(nonce, encrypted_data, None)
        else:
            aead = ChaCha20Poly1305(key)
            data = aead.decrypt(nonce, encrypted_data, None)
    except InvalidTag:
        raise DecryptionError("Incorrect password or tampered data! Integrity check failed.")
    return data
