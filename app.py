from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
load_dotenv()
## Add required imports
from azure.storage.blob import BlobServiceClient
import os
from werkzeug.utils import secure_filename
import io, datetime

CONNECT_STR = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
CONTAINER_NAME = os.getenv("AZURE_CONTAINER_NAME", "lanternfly-images-1xypnk3g")
bsc = BlobServiceClient.from_connection_string(CONNECT_STR) ## Create Blob Service Client
cc  = bsc.get_container_client(CONTAINER_NAME) # Replace with Container name cc.url will get you the url path to the container.  

app = Flask(__name__)
@app.post("/api/v1/upload")
def upload():
    f = request.files["file"]
    # Complete this section so
    if not f:
        return jsonify(ok=False, error="No file uploaded"), 400
    
    orig_name = f.filename or "unnamed"

    safe_name = secure_filename(orig_name)
    ts = datetime.datetime.utcnow().strftime("%Y%m%d%H%M%S")
    blob_name = f"{ts}-{safe_name}"

    blob_client = cc.get_blob_client(blob_name)
    blob_client.upload_blob(io.BytesIO(f.read()), overwrite=True)


    return jsonify(ok=True, url=f"{cc.url}/{blob_name}")

## Add other API end points. (/api/v1/gallery)  and (/api/v1/health)
@app.get("/gallery")
def gallery():
    blobs = [blob.name for blob in cc.list_blobs()]
    urls = [f"{cc.url}/{blob}" for blob in blobs]
    return jsonify(files=urls)

@app.get("/api/v1/health")
def health():
    return jsonify(status="ok")

@app.get("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)