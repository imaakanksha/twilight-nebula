import os
from google.cloud import bigquery
from google.api_core.exceptions import GoogleAPIError

def insert_metadata(metadata):
    """
    Streams the provided metadata into BigQuery.
    """
    project_id = os.getenv("PROJECT_ID")
    dataset_name = os.getenv("DATASET_NAME")
    table_name = os.getenv("TABLE_NAME")

    if not all([project_id, dataset_name, table_name]):
        print("[WARNING] Missing BigQuery environment variables. Skipping insertion.")
        print(f"[SIMULATION] Would insert: {metadata}")
        return

    try:
        client = bigquery.Client(project=project_id)
        table_id = f"{project_id}.{dataset_name}.{table_name}"

        errors = client.insert_rows_json(table_id, [metadata])

        if errors:
            print(f"Encountered errors while inserting rows: {errors}")
            raise GoogleAPIError(f"BigQuery insertion failed: {errors}")
        else:
            print(f"Successfully inserted metadata for {metadata.get('filename')} into {table_id}")

    except Exception as e:
        print(f"Error inserting into BigQuery: {e}")
        # For the purpose of this demo, we might not want to crash the whole request 
        # if BQ fails, but in production we might want to retry or dead-letter queue.
        # Re-raising ensures the Pub/Sub message is nacked and retried.
        raise e
