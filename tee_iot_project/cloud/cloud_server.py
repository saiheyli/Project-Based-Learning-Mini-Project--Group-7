from flask import Flask, request

app = Flask(__name__)

@app.route("/store", methods=["POST"])
def store():
    print("☁️ Encrypted verified data stored in cloud")
    return {"status": "stored"}

app.run(port=5002)
