"""
MongoDB Data Transformation
Transforms raw Apify data to clean BigQuery-ready format in MongoDB
"""

import os
import hashlib
from datetime import datetime
from mongodb_helper import get_mongodb_client

# Initialize MongoDB client
mongodb_client, MONGODB_DATABASE, connection_str = get_mongodb_client()
db = mongodb_client[MONGODB_DATABASE]

# Source ID mapping
SOURCE_MAP = {
    'BVIGovernment': 'bvigovernment',
    '284BVI': '284media',
    'bvinews': 'bvinews',
    'VINOLatest': 'vinewsonline',
    'jtv55': 'jtv55',
    'bvibeacon': 'bvibeacon',
    'TOLARADIOVI': 'tolaradio',
    'HonestlySpeakingBVI': 'honestlyspeaking',
    'virginislandsparty': 'vip',
    'NationalDemocraticParty': 'ndp',
    'progressivevirginislandsmovement': 'pvim',
    'myronwalwyn': 'myronwalwyn_ig',
    'bvinewsonline': 'bvinews_ig',
    '284bvi': '284media_ig'
}

DIASPORA_SOURCES = ['bviabroad']


def map_source_id(page_name, platform='facebook'):
    """Map page name to source_id"""
    if not page_name:
        return 'unknown'

    if page_name in SOURCE_MAP:
        return SOURCE_MAP[page_name]

    clean = page_name.lower().replace(' ', '_').replace('-', '_')
    if platform == 'instagram' and not clean.endswith('_ig'):
        clean += '_ig'
    return clean


def compute_text_hash(text):
    """Generate hash for deduplication"""
    if not text:
        return None
    normalized = text.lower().strip()
    return hashlib.md5(normalized.encode()).hexdigest()


def is_diaspora_source(page_name):
    """Check if source is diaspora-focused"""
    if not page_name:
        return False
    return page_name.lower() in DIASPORA_SOURCES or 'abroad' in page_name.lower()


def transform_facebook_post(doc):
    """Transform Facebook MongoDB document to clean format"""

    # Extract OCR text from media
    ocr_texts = []
    media_urls = []
    video_duration = None

    for media in doc.get('media', []):
        if ocr_text := media.get('ocrText'):
            ocr_texts.append(ocr_text)
        if url := media.get('url'):
            media_urls.append(url)
        if media.get('type') == 'Video' and media.get('duration'):
            video_duration = media.get('duration')

    ocr_combined = ' '.join(ocr_texts) if ocr_texts else None
    post_text = doc.get('text', '')
    combined_text = f"{post_text}\n{ocr_combined}".strip() if ocr_combined else post_text

    # Map source
    page_name = doc.get('pageName', '')
    source_id = map_source_id(page_name, 'facebook')
    is_diaspora = is_diaspora_source(page_name)

    # Parse timestamp
    time_str = doc.get('time')
    post_timestamp = None
    if time_str:
        try:
            post_timestamp = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
        except:
            post_timestamp = None

    return {
        'postId': doc.get('postId'),
        'platform': 'facebook',
        'sourceId': source_id,
        'url': doc.get('url'),
        'time': post_timestamp,
        'text': post_text or None,
        'ocrText': ocr_combined,
        'combinedText': combined_text or None,
        'textHash': compute_text_hash(combined_text),
        'likes': doc.get('likes', 0),
        'shares': doc.get('shares', 0),
        'comments': doc.get('comments', 0),
        'mediaUrls': media_urls if media_urls else None,
        'videoLength': video_duration,
        'isDiaspora': is_diaspora,
        'ingestionDate': datetime.now().date().isoformat(),
        'processingTimestamp': datetime.now()
    }


def transform_instagram_profile(doc):
    """Transform Instagram MongoDB document to clean format"""

    username = doc.get('username', '')
    source_id = map_source_id(username, 'instagram')

    bio_text = doc.get('biography', '') or doc.get('fullName', '')

    return {
        'postId': f"profile_{doc.get('id')}",
        'platform': 'instagram',
        'sourceId': source_id,
        'url': doc.get('url'),
        'time': datetime.now(),
        'text': bio_text or None,
        'ocrText': None,
        'combinedText': bio_text or None,
        'textHash': compute_text_hash(bio_text),
        'likes': 0,
        'shares': 0,
        'comments': 0,
        'mediaUrls': [doc.get('profilePicUrl')] if doc.get('profilePicUrl') else None,
        'videoLength': None,
        'isDiaspora': False,
        'ingestionDate': datetime.now().date().isoformat(),
        'processingTimestamp': datetime.now()
    }


def process_facebook_posts():
    """Transform Facebook posts and save to clean_posts collection"""
    print("\n" + "=" * 80)
    print("Transforming Facebook Posts")
    print("=" * 80)

    raw_collection = db['facebook_posts']
    clean_collection = db['clean_posts']

    docs = list(raw_collection.find())
    print(f"[INFO] Found {len(docs)} Facebook posts")

    if not docs:
        return 0

    # Transform all documents
    transformed = []
    for doc in docs:
        try:
            row = transform_facebook_post(doc)
            transformed.append(row)
        except Exception as e:
            print(f"[ERROR] Failed to transform {doc.get('postId')}: {e}")

    if transformed:
        # Insert into clean collection
        result = clean_collection.insert_many(transformed)
        print(f"[SUCCESS] Saved {len(result.inserted_ids)} transformed posts to clean_posts")
        return len(result.inserted_ids)

    return 0


def process_instagram_profiles():
    """Transform Instagram profiles and save to clean_posts collection"""
    print("\n" + "=" * 80)
    print("Transforming Instagram Profiles")
    print("=" * 80)

    raw_collection = db['instagram_posts']
    clean_collection = db['clean_posts']

    docs = list(raw_collection.find())
    print(f"[INFO] Found {len(docs)} Instagram profiles")

    if not docs:
        return 0

    # Transform all documents
    transformed = []
    for doc in docs:
        try:
            row = transform_instagram_profile(doc)
            transformed.append(row)
        except Exception as e:
            print(f"[ERROR] Failed to transform {doc.get('username')}: {e}")

    if transformed:
        # Insert into clean collection
        result = clean_collection.insert_many(transformed)
        print(f"[SUCCESS] Saved {len(result.inserted_ids)} transformed profiles to clean_posts")
        return len(result.inserted_ids)

    return 0


def main():
    """Main transformation execution"""
    print("=" * 80)
    print("MongoDB Data Transformation")
    print("=" * 80)
    print(f"Database: {connection_str}/{MONGODB_DATABASE}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # Clear existing clean_posts
    db['clean_posts'].delete_many({})
    print("[INFO] Cleared existing clean_posts collection")

    total = 0

    # Process Facebook
    fb_count = process_facebook_posts()
    total += fb_count

    # Process Instagram
    ig_count = process_instagram_profiles()
    total += ig_count

    # Summary
    print("\n" + "=" * 80)
    print("TRANSFORMATION SUMMARY")
    print("=" * 80)
    print(f"Facebook posts: {fb_count}")
    print(f"Instagram profiles: {ig_count}")
    print(f"Total transformed: {total}")
    print(f"\nData saved to: {MONGODB_DATABASE}.clean_posts")
    print("=" * 80)
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)


if __name__ == '__main__':
    main()
