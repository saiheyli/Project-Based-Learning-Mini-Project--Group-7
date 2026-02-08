# Privacy-Preserving Verifiable Federated Aggregation TEE-Based Verifier with Secret-Key Algebraic Signatures

This project implements a **Privacy-Preserving Verifiable Federated Aggregation TEE-Based Verifier with Secret-Key Algebraic Signatures** for IoT data.
Multiple IoT devices generate sensor data, digitally sign it, encrypt it, and send it to a TEE verifier.
The TEE verifies the signature and forwards only **authenticated data** to the cloud.

The project is implemented as a **CLI-based distributed system** to clearly demonstrate security logic and experimental validation.

---

## 📌 Key Features

- Multiple IoT devices (scalable, tested with 10 devices)
- Digital signature generation and verification
- End-to-end encryption (IoT → TEE → Cloud)
- TEE-based verification (simulated enclave logic)
- Detection and rejection of tampered data
- Concurrent execution of IoT devices
- CLI-based execution (no GUI dependency)

---

## 🧱 Project Structure

```
tee_iot_project/
├── cloud/
│   └── cloud_server.py
├── common/
│   └── crypto_utils.py
├── iot_device/
│   ├── device.py
│   ├── device_private.pem
│   ├── device_public.pem
│   └── generate_keys.py
├── tee/
│   ├── tee_verifier.py
│   ├── tee_private.pem
│   └── tee_public.pem
├── run_all_devices.py
└── requirements.txt
```

---

## ⚙️ Requirements

- Python **3.9 or above**
- OS: Windows / Linux
- Libraries:
  - Flask
  - cryptography
  - requests

---

## 📦 Installation

### 1️⃣ Clone the Repository
```bash
git clone <your-github-repo-url>
cd tee_iot_project
```

### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🔐 Key Generation (Run Once)

Generate IoT device key pair:

```bash
python -m iot_device.generate_keys
```

This will create:
- `device_private.pem`
- `device_public.pem`

---

## ▶️ How to Execute the Project (IMPORTANT ORDER)

You must run the components in **three separate terminals**.

---

### 🟢 Terminal 1 – Start Cloud Server
```bash
python -m cloud.cloud_server
```

Expected output:
```
☁️ Cloud server running on port 5002
```

---

### 🔐 Terminal 2 – Start TEE Verifier
```bash
python -m tee.tee_verifier
```

Expected output:
```
* Running on http://127.0.0.1:5001
```

This module represents the **Trusted Execution Environment (TEE)**.

---

### 📡 Terminal 3 – Run All IoT Devices Concurrently
```bash
python run_all_devices.py
```

This launches **10 IoT devices simultaneously**.

---

## ✅ Expected Output

### IoT Devices
```
📡 device_1 sent data
📡 device_2 sent data
⚠️ device_3: Data tampered after signing
📡 device_3 sent data
...
⚠️ device_7: Data tampered after signing
📡 device_7 sent data
```

### TEE Verifier
```
✅ Signature verified inside TEE
❌ Verification failed
✅ Signature verified inside TEE
❌ Verification failed
```

- 8 devices → verified
- 2 devices → rejected due to signature mismatch

### Cloud Server
```
☁️ Encrypted verified data stored in cloud
```

Only **verified device data** reaches the cloud.

---

## 🧪 Attack Simulation

Two devices (`device_3` and `device_7`) intentionally **tamper data after signing**.
The TEE detects this and rejects the data, demonstrating:

- Integrity protection
- Authenticity verification
- Effectiveness of TEE-based enforcement

---

## 🎓 Academic Note

- The TEE is **simulated at the software level** for experimental validation.
- The architecture is fully compatible with **hardware-backed TEE platforms** such as:
  - Intel SGX
  - AWS Nitro Enclaves
- The CLI-based design ensures **reproducibility and clarity** of security experiments.

---

## 🚀 Future Enhancements

- Hardware-backed TEE deployment (AWS Nitro Enclaves)
- Per-device key management
- Device revocation and trust registry
- Performance and latency evaluation
- GUI-based dashboard (optional)


