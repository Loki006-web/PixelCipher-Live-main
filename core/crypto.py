import hashlib
import base64
from cryptography.fernet import Fernet

def generate_key_from_image(image_bytes):
    """
    Unique Feature: Image ke raw data (pixels) ka hash nikal kar
    usko 32-byte ki URL-safe base64 key me convert karta hai.
    Matlab: Photo hi Password hai.
    """
    # Image bytes ka SHA256 hash nikalo
    hasher = hashlib.sha256()
    hasher.update(image_bytes)
    digest = hasher.digest()
    
    # Hash ko Fernet key format (base64 encoded 32 bytes) me badlo
    return base64.urlsafe_b64encode(digest)

def encrypt_data(key, data):
    """
    Data ko AES (Fernet) se lock karta hai.
    """
    f = Fernet(key)
    # Data string hai to bytes me convert karo
    if isinstance(data, str):
        data = data.encode()
    
    encrypted_data = f.encrypt(data)
    return encrypted_data.decode() # String wapas karo storage ke liye

def decrypt_data(key, encrypted_data):
    """
    Data ko unlock karta hai.
    """
    f = Fernet(key)
    if isinstance(encrypted_data, str):
        encrypted_data = encrypted_data.encode()
        
    try:
        decrypted_data = f.decrypt(encrypted_data)
        return decrypted_data.decode()
    except Exception as e:
        return None # Agar key galat hui (galat photo) to None return karega