import json
import os
import sys
import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from common.crypto_utils import aes_encrypt, rsa_encrypt

# ----------------------------
# DEVICE ID FROM COMMAND LINE
# ----------------------------
if len(sys.argv) != 2:
    print("Usage: python -m iot_device.device <device_id>")
    sys.exit(1)

DEVICE_ID = sys.argv[1]

# These 2 devices will FAIL
FAILING_DEVICES = ["device_3", "device_7"]

# ----------------------------
# PATHS
# ----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))

DEVICE_PRIVATE_KEY = os.path.join(BASE_DIR, "device_private.pem")
TEE_PUBLIC_KEY = os.path.join(PROJECT_ROOT, "tee", "tee_public.pem")

# ----------------------------
# LOAD PRIVATE KEY
# ----------------------------
with open(DEVICE_PRIVATE_KEY, "rb") as f:
    private_key = serialization.load_pem_private_key(f.read(), None)

# ----------------------------
# SENSOR DATA
# ----------------------------
sensor_data = {
    "device_id": DEVICE_ID,
    "temperature": 30,
    "humidity": 60
}

data_bytes = json.dumps(sensor_data).encode()

# ----------------------------
# SIGN DATA
# ----------------------------
signature = private_key.sign(
    data_bytes,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

# ----------------------------
# ❌ ATTACK SIMULATION
# Modify data AFTER signing
# ----------------------------
if DEVICE_ID in FAILING_DEVICES:
    print(f"⚠️ {DEVICE_ID}: Data tampered after signing")
    sensor_data["temperature"] = 99
    data_bytes = json.dumps(sensor_data).encode()

# ----------------------------
# ENCRYPT DATA + SIGNATURE
# ----------------------------
aes_key = os.urandom(32)
encrypted_data = aes_encrypt(data_bytes + b"||" + signature, aes_key)

# ----------------------------
# ENCRYPT AES KEY
# ----------------------------
with open(TEE_PUBLIC_KEY, "rb") as f:
    tee_public = serialization.load_pem_public_key(f.read())

encrypted_key = rsa_encrypt(aes_key, tee_public)

payload = {
    "encrypted_key": encrypted_key.hex(),
    "encrypted_data": encrypted_data.hex()
}

# ----------------------------
# SEND TO TEE
# ----------------------------
requests.post("http://127.0.0.1:5001/verify", json=payload)

print(f"📡 {DEVICE_ID} sent data")
