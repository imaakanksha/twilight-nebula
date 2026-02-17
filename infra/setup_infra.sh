#!/bin/bash

# Configuration
PROJECT_ID="your-project-id"
REGION="us-central1"
BUCKET_NAME="doc-processing-upload-${PROJECT_ID}"
TOPIC_NAME="doc-upload-topic"
SUBSCRIPTION_NAME="doc-processor-sub"
SERVICE_NAME="doc-processor"
DATASET_NAME="doc_metadata"
TABLE_NAME="processed_docs"

# 1. Create GCS Bucket
echo "Creating GCS Bucket..."
gcloud storage buckets create gs://${BUCKET_NAME} --location=${REGION}

# 2. Create Pub/Sub Topic
echo "Creating Pub/Sub Topic..."
gcloud pubsub topics create ${TOPIC_NAME}

# 3. Create BigQuery Dataset and Table
echo "Creating BigQuery Dataset and Table..."
bq --location=${REGION} mk --dataset ${PROJECT_ID}:${DATASET_NAME}
bq mk --table ${PROJECT_ID}:${DATASET_NAME}.${TABLE_NAME} ./infra/schema.json

# 4. Deploy Cloud Run Service (Placeholder/Initial deploy)
# Note: You need to build the container first. This command assumes the image is available.
# checking if image exists or build it
echo "Building and Deploying Cloud Run Service..."
gcloud builds submit --tag gcr.io/${PROJECT_ID}/${SERVICE_NAME} ./src
gcloud run deploy ${SERVICE_NAME} \
  --image gcr.io/${PROJECT_ID}/${SERVICE_NAME} \
  --platform managed \
  --region ${REGION} \
  --allow-unauthenticated \
  --set-env-vars PROJECT_ID=${PROJECT_ID},DATASET_NAME=${DATASET_NAME},TABLE_NAME=${TABLE_NAME}

# Get Service URL
SERVICE_URL=$(gcloud run services describe ${SERVICE_NAME} --platform managed --region ${REGION} --format 'value(status.url)')

# 5. Create Pub/Sub Subscription (Push to Cloud Run)
echo "Creating Pub/Sub Subscription..."
gcloud pubsub subscriptions create ${SUBSCRIPTION_NAME} \
  --topic ${TOPIC_NAME} \
  --push-endpoint=${SERVICE_URL}/ \
  --push-auth-service-account=cloud-run-pubsub-invoker@${PROJECT_ID}.iam.gserviceaccount.com

# 6. Configure GCS Notification to Pub/Sub
echo "Configuring GCS Notification..."
gcloud storage buckets notifications create gs://${BUCKET_NAME} \
  --topic=${TOPIC_NAME} \
  --event-types=OBJECT_FINALIZE \
  --payload-format=JSON_API_V1

echo "Setup Complete!"
