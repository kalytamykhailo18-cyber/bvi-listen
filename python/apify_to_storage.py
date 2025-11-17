"""
Apify to Storage ETL Script
Downloads datasets from Apify and saves to MongoDB or GCS

Storage modes:
- mongodb: Save to local MongoDB
- gcs: Save to Google Cloud Storage
- both: Save to both MongoDB and GCS
"""

import os
import json
from datetime import datetime
from apify_client import ApifyClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
APIFY_TOKEN = os.getenv('APIFY_API_TOKEN')
STORAGE_MODE = os.getenv('STORAGE_MODE', 'mongodb')

# MongoDB configuration
MONGODB_URI = os.getenv('MONGODB_URI')
MONGODB_DATABASE = os.getenv('MONGODB_DATABASE', 'bvi')
MONGODB_AUTH = os.getenv('MONGODB_AUTHENTICATION', 'none')

# GCS configuration
GCS_BUCKET = os.getenv('GCS_BUCKET_NAME')
GCS_PREFIX = 'raw/'

# Task IDs
FACEBOOK_TASK_ID = os.getenv('APIFY_FACEBOOK_TASK_ID')
INSTAGRAM_TASK_ID = os.getenv('APIFY_INSTAGRAM_TASK_ID')

def get_mongodb_client():
    """Get MongoDB client based on authentication type"""
    if MONGODB_AUTH == 'atlas':
        from pymongo import MongoClient
        return MongoClient(MONGODB_URI)
    else:
        from pymongo import MongoClient
        return MongoClient(f'mongodb://{os.getenv("MONGODB_HOST", "localhost")}:{os.getenv("MONGODB_PORT", "27017")}/')

def save_to_mongodb(collection_name, data):
    """Save data to MongoDB"""
    client = get_mongodb_client()
    db = client[MONGODB_DATABASE]
    collection = db[collection_name]

    if data:
        collection.delete_many({})
        collection.insert_many(data)
        print(f"✅ Saved {len(data)} items to MongoDB: {collection_name}")

    client.close()

def save_to_gcs(filename, data):
    """Save data to Google Cloud Storage"""
    from google.cloud import storage
    client = storage.Client()
    bucket = client.bucket(GCS_BUCKET)
    blob = bucket.blob(f'{GCS_PREFIX}{filename}')
    blob.upload_from_string(json.dumps(data, indent=2))
    print(f"✅ Saved to GCS: gs://{GCS_BUCKET}/{GCS_PREFIX}{filename}")

def download_task_data(task_id, platform):
    """Download data from Apify task"""
    client = ApifyClient(APIFY_TOKEN)

    print(f"🔄 Running {platform} task: {task_id}")
    run = client.task(task_id).call()

    print(f"✅ Task completed: {run['id']}")
    dataset_id = run['defaultDatasetId']
    items = list(client.dataset(dataset_id).iterate_items())

    print(f"📊 Downloaded {len(items)} {platform} items")
    return items

def main():
    print("🚀 Starting Apify ETL Pipeline")
    print(f"Storage Mode: {STORAGE_MODE}")

    # Facebook posts
    if FACEBOOK_TASK_ID:
        fb_data = download_task_data(FACEBOOK_TASK_ID, 'Facebook')

        if STORAGE_MODE in ['mongodb', 'both']:
            save_to_mongodb('facebook_posts', fb_data)

        if STORAGE_MODE in ['gcs', 'both']:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            save_to_gcs(f'facebook_posts_{timestamp}.json', fb_data)

    # Instagram posts
    if INSTAGRAM_TASK_ID:
        ig_data = download_task_data(INSTAGRAM_TASK_ID, 'Instagram')

        if STORAGE_MODE in ['mongodb', 'both']:
            save_to_mongodb('instagram_posts', ig_data)

        if STORAGE_MODE in ['gcs', 'both']:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            save_to_gcs(f'instagram_posts_{timestamp}.json', ig_data)

    print("✅ ETL Pipeline Complete")

if __name__ == '__main__':
    main()
