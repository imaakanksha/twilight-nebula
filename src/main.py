import os
import json
import base64
from flask import Flask, request
from processor import process_document
from storage import insert_metadata

app = Flask(__name__)

@app.route("/", methods=["POST"])
def index():
    envelope = request.get_json()
    if not envelope:
        msg = "no Pub/Sub message received"
        print(f"error: {msg}")
        return f"Bad Request: {msg}", 400

    if not isinstance(envelope, dict) or "message" not in envelope:
        msg = "invalid Pub/Sub message format"
        print(f"error: {msg}")
        return f"Bad Request: {msg}", 400

    pubsub_message = envelope["message"]

    if isinstance(pubsub_message, dict) and "data" in pubsub_message:
        try:
            data = base64.b64decode(pubsub_message["data"]).decode("utf-8").strip()
            # The data is the notification payload from GCS
            # Example: {"bucket": "my-bucket", "name": "path/to/file.txt", ...}
            event_data = json.loads(data)
            
            bucket_name = event_data.get("bucket")
            file_name = event_data.get("name")
            
            if not bucket_name or not file_name:
                print("Error: bucket or name missing in event data")
                return "Bad Request: missing bucket or name", 400

            print(f"Processing file: {file_name} from bucket: {bucket_name}")

            # Process the document
            metadata = process_document(bucket_name, file_name)
            
            # Streaming insert into BigQuery
            insert_metadata(metadata)

        except Exception as e:
            print(f"Error processing message: {e}")
            return f"Internal Server Error: {e}", 500

    return ("", 204)

if __name__ == "__main__":
    PORT = int(os.getenv("PORT")) if os.getenv("PORT") else 8080
    app.run(host="0.0.0.0", port=PORT, debug=True)
