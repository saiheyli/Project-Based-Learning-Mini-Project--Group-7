from flask import Flask, request
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from common.crypto_utils import aes_decrypt, rsa_decrypt, aes_encrypt
import requests, os

app = Flask(__name__)

# --------------------------------------------------
# PATH SETUP (matches your folder structure)
# --------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))          # tee/
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))  # TEE_IOT_PROJECT/

TEE_PRIVATE_KEY_PATH = os.path.join(BASE_DIR, "tee_private.pem")
TEE_PUBLIC_KEY_PATH  = os.path.join(BASE_DIR, "tee_public.pem")

DEVICE_PUBLIC_KEY_PATH = os.path.join(
    PROJECT_ROOT,
    "iot_device",
    "device_public.pem"
)

# --------------------------------------------------
# Generate TEE keys (only once)
# --------------------------------------------------
if not os.path.exists(TEE_PRIVATE_KEY_PATH):
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    public_key = private_key.public_key()

    with open(TEE_PRIVATE_KEY_PATH, "wb") as f:
        f.write(private_key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption()
        ))

    with open(TEE_PUBLIC_KEY_PATH, "wb") as f:
        f.write(public_key.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo
        ))

# --------------------------------------------------
# Load keys
# --------------------------------------------------
with open(TEE_PRIVATE_KEY_PATH, "rb") as f:
    tee_private = serialization.load_pem_private_key(
        f.read(),
        password=None
    )

with open(DEVICE_PUBLIC_KEY_PATH, "rb") as f:
    device_public = serialization.load_pem_public_key(f.read())

# --------------------------------------------------
# TEE Verification API
# --------------------------------------------------
@app.route("/verify", methods=["POST"])
def verify():
    content = request.json

    encrypted_key  = bytes.fromhex(content["encrypted_key"])
    encrypted_data = bytes.fromhex(content["encrypted_data"])

    # Decrypt AES key inside TEE
    aes_key = rsa_decrypt(encrypted_key, tee_private)

    # Decrypt data + signature
    decrypted = aes_decrypt(encrypted_data, aes_key)
    data, signature = decrypted.split(b"||")

    try:
        # Verify signature inside TEE
        device_public.verify(
            signature,
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        print("✅ Signature verified inside TEE")

        # Re-encrypt verified data for cloud
        cloud_key = os.urandom(32)
        encrypted_for_cloud = aes_encrypt(data, cloud_key)

        requests.post(
            "http://127.0.0.1:5002/store",
            json={"data": encrypted_for_cloud.hex()}
        )

        return {"status": "verified"}

    except Exception as e:
        print("❌ Verification failed:", e)
        return {"status": "rejected"}

# --------------------------------------------------
# Run service
# --------------------------------------------------
if __name__ == "__main__":
    app.run(port=5001)
