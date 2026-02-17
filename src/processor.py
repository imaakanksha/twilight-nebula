import random
from datetime import datetime

def process_document(bucket_name, file_name):
    """
    Simulates downloading a file from GCS and performing OCR.
    In a real scenario, this would use google-cloud-storage and google-cloud-vision.
    """
    print(f"[SIMULATION] Downloading {file_name} from {bucket_name}...")
    
    # Simulate processing delay
    # time.sleep(1) 

    # Simulated Extracted Metadata
    word_count = random.randint(50, 5000)
    
    # Generate random tags
    possible_tags = ["invoice", "receipt", "contract", "report", "memo", "urgent", "confidential"]
    tags = random.sample(possible_tags, k=random.randint(1, 3))
    
    metadata = {
        "filename": file_name,
        "date": datetime.utcnow().isoformat(),
        "tags": tags,
        "word_count": word_count
    }
    
    print(f"[SIMULATION] Extracted metadata: {metadata}")
    return metadata
