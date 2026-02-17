import sys
import os
import json
import base64
import unittest
from unittest.mock import patch, MagicMock

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from main import app

class TestProcessorService(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
        
        # Mocks
        self.env_patcher = patch.dict(os.environ, {
            "PROJECT_ID": "test-project",
            "DATASET_NAME": "test-dataset",
            "TABLE_NAME": "test-table"
        })
        self.env_patcher.start()

    def tearDown(self):
        self.env_patcher.stop()

    @patch('storage.bigquery.Client')
    def test_process_valid_event(self, MockBQClient):
        # Mock BigQuery Client
        mock_client_instance = MockBQClient.return_value
        mock_client_instance.insert_rows_json.return_value = [] # No errors

        # Create simulated Pub/Sub message
        gcs_event = {
            "bucket": "test-bucket",
            "name": "documents/invoice_123.pdf"
        }
        gcs_event_json = json.dumps(gcs_event)
        data_encoded = base64.b64encode(gcs_event_json.encode('utf-8')).decode('utf-8')
        
        pubsub_envelope = {
            "message": {
                "data": data_encoded,
                "messageId": "12345",
                "publishTime": "2023-10-27T12:00:00.000Z"
            }
        }

        # Send request
        response = self.app.post('/', json=pubsub_envelope)
        
        # Verify response
        self.assertEqual(response.status_code, 204)
        
        # Verify BigQuery insertion
        mock_client_instance.insert_rows_json.assert_called_once()
        args, _ = mock_client_instance.insert_rows_json.call_args
        table_id, rows = args
        
        self.assertEqual(table_id, "test-project.test-dataset.test-table")
        self.assertEqual(len(rows), 1)
        metadata = rows[0]
        self.assertEqual(metadata['filename'], "documents/invoice_123.pdf")
        self.assertTrue('word_count' in metadata)
        self.assertTrue('tags' in metadata)
        print(f"\n[TEST] Verified insertion into BigQuery: {metadata}")

    def test_missing_env_vars(self):
        # Unset env vars
        with patch.dict(os.environ, {}, clear=True):
             # Create simulated Pub/Sub message
            gcs_event = {
                "bucket": "test-bucket",
                "name": "documents/invoice_123.pdf"
            }
            gcs_event_json = json.dumps(gcs_event)
            data_encoded = base64.b64encode(gcs_event_json.encode('utf-8')).decode('utf-8')
            
            pubsub_envelope = {
                "message": {
                    "data": data_encoded
                }
            }

            # Send request - should not crash, but skip insertion
            response = self.app.post('/', json=pubsub_envelope)
            self.assertEqual(response.status_code, 204)

if __name__ == '__main__':
    unittest.main()
