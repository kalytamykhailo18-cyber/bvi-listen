"""
Topic Assignment Script
Categorizes posts by topic using keyword matching
Updates MongoDB clean_posts collection with topic tags
"""

import os
import re
from mongodb_helper import get_mongodb_client
from datetime import datetime

# Initialize MongoDB
mongodb_client, MONGODB_DATABASE, connection_str = get_mongodb_client()
db = mongodb_client[MONGODB_DATABASE]

# Load topic keywords from environment
TOPICS = {
    'governance': os.getenv('TOPIC_GOVERNANCE', '').split(','),
    'public_services': os.getenv('TOPIC_PUBLIC_SERVICES', '').split(','),
    'economy': os.getenv('TOPIC_ECONOMY', '').split(','),
    'community_youth': os.getenv('TOPIC_COMMUNITY_YOUTH', '').split(','),
    'diaspora': os.getenv('TOPIC_DIASPORA', '').split(',')
}

# Clean up keywords (remove empty strings and strip whitespace)
TOPICS = {
    topic: [kw.strip().lower() for kw in keywords if kw.strip()]
    for topic, keywords in TOPICS.items()
}


def assign_topics(text):
    """
    Assign topics to text based on keyword matching

    Args:
        text: Combined text to analyze

    Returns:
        List of matching topics
    """
    if not text:
        return []

    text_lower = text.lower()
    matched_topics = []

    for topic, keywords in TOPICS.items():
        for keyword in keywords:
            # Use word boundary matching for better accuracy
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text_lower):
                matched_topics.append(topic)
                break  # Only add topic once even if multiple keywords match

    return matched_topics


def process_topic_assignment():
    """Process all posts and assign topics"""
    print("=" * 80)
    print("Topic Assignment")
    print("=" * 80)
    print(f"Database: {connection_str}/{MONGODB_DATABASE}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # Show configured topics
    print("\nConfigured Topics:")
    for topic, keywords in TOPICS.items():
        print(f"  - {topic}: {len(keywords)} keywords")

    # Get posts without topics
    collection = db['clean_posts']
    posts = list(collection.find({'topics': {'$exists': False}}))

    print(f"\n[INFO] Found {len(posts)} posts to process")

    if not posts:
        print("[INFO] No posts need topic assignment")
        return

    # Process each post
    processed = 0
    topic_counts = {topic: 0 for topic in TOPICS.keys()}

    for i, post in enumerate(posts, 1):
        post_id = post.get('postId', 'unknown')
        combined_text = post.get('combinedText', '')

        if not combined_text:
            # Assign empty topics array if no text
            collection.update_one(
                {'_id': post['_id']},
                {
                    '$set': {
                        'topics': [],
                        'topicsAssignedAt': datetime.now()
                    }
                }
            )
            continue

        # Assign topics
        topics = assign_topics(combined_text)

        # Update post in MongoDB
        collection.update_one(
            {'_id': post['_id']},
            {
                '$set': {
                    'topics': topics,
                    'topicsAssignedAt': datetime.now()
                }
            }
        )

        # Update counts
        for topic in topics:
            topic_counts[topic] += 1

        processed += 1

        if i % 10 == 0:
            print(f"[PROGRESS] Processed {i}/{len(posts)} posts")

    # Summary
    print("\n" + "=" * 80)
    print("TOPIC ASSIGNMENT SUMMARY")
    print("=" * 80)
    print(f"Posts processed: {processed}")

    print(f"\nTopic Distribution:")
    for topic, count in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  - {topic}: {count} posts")

    # Show multi-topic posts
    multi_topic = collection.count_documents({'$expr': {'$gt': [{'$size': '$topics'}, 1]}})
    no_topic = collection.count_documents({'topics': []})

    print(f"\nMulti-topic posts: {multi_topic}")
    print(f"No topic posts: {no_topic}")

    print("=" * 80)
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)


if __name__ == '__main__':
    process_topic_assignment()
