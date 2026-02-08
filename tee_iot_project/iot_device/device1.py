import json
import os
import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from common.crypto_utils import aes_encrypt, rsa_encrypt

# --------------------------------------------------
# Path handling
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))          # iot_device/
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))  # project root

DEVICE_PRIVATE_KEY_PATH = os.path.join(
    BASE_DIR,
    "device_private.pem"
)

TEE_PUBLIC_KEY_PATH = os.path.join(
    PROJECT_ROOT,
    "tee",
    "tee_public.pem"
)

# --------------------------------------------------
# Load device private key
# --------------------------------------------------
with open(DEVICE_PRIVATE_KEY_PATH, "rb") as f:
    private_key = serialization.load_pem_private_key(
        f.read(),
        password=None
    )

# --------------------------------------------------
# Sample sensor data
# --------------------------------------------------
sensor_data = {
    "device_id": "device_1",
    "temperature": 32,
    "humidity": 70
}

data_bytes = json.dumps(sensor_data).encode()

# --------------------------------------------------
# Hash + Sign
# --------------------------------------------------
signature = private_key.sign(
    data_bytes,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

# --------------------------------------------------
# Encrypt data + signature
# --------------------------------------------------
aes_key = os.urandom(32)
encrypted_data = aes_encrypt(data_bytes + b"||" + signature, aes_key)

# --------------------------------------------------
# Encrypt AES key with TEE public key
# --------------------------------------------------
with open(TEE_PUBLIC_KEY_PATH, "rb") as f:
    tee_public = serialization.load_pem_public_key(f.read())

encrypted_key = rsa_encrypt(aes_key, tee_public)

payload = {
    "encrypted_key": encrypted_key.hex(),
    "encrypted_data": encrypted_data.hex()
}

# --------------------------------------------------
# Send to TEE
# --------------------------------------------------
requests.post(
    "http://127.0.0.1:5001/verify",
    json=payload
)

print("📡 Data sent to TEE")
