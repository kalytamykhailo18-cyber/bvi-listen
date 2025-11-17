"""
Sentiment Analysis Script
Analyzes sentiment of social media posts using Hugging Face transformers
Updates MongoDB clean_posts collection with sentiment scores
"""

import os
import re
from mongodb_helper import get_mongodb_client
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from datetime import datetime

# Configuration
MODEL_NAME = os.getenv('SENTIMENT_MODEL', 'cardiffnlp/twitter-xlm-roberta-base-sentiment')
BATCH_SIZE = int(os.getenv('SENTIMENT_BATCH_SIZE', 32))

# Initialize MongoDB
mongodb_client, MONGODB_DATABASE, connection_str = get_mongodb_client()
db = mongodb_client[MONGODB_DATABASE]

# BVI/Caribbean slang normalization
BVI_SLANG = {
    r'\bvex\b': 'angry',
    r'\bvexed\b': 'angry',
    r'\btief\b': 'corrupt',
    r'\bthief\b': 'corrupt',
    r'\bsmall island\b': 'BVI',
    r'\bhome\b': 'BVI',
    r'\babroad\b': 'overseas',
    r'\bya\b': 'you',
    r'\bdem\b': 'them',
    r'\bdis\b': 'this',
}


def normalize_text(text):
    """Normalize Caribbean/BVI dialect"""
    if not text:
        return ""

    for pattern, replacement in BVI_SLANG.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    return text


def analyze_sentiment(text, tokenizer, model):
    """Analyze sentiment of text"""
    if not text or len(text.strip()) == 0:
        return None, None, None

    # Normalize
    normalized = normalize_text(text)

    # Truncate if too long
    if len(normalized) > 500:
        normalized = normalized[:500]

    try:
        # Tokenize
        inputs = tokenizer(normalized, return_tensors="pt", truncation=True, max_length=512)

        # Predict
        with torch.no_grad():
            outputs = model(**inputs)
            scores = torch.nn.functional.softmax(outputs.logits, dim=1)

        # Get sentiment
        sentiment_labels = ['negative', 'neutral', 'positive']
        sentiment_id = torch.argmax(scores).item()
        sentiment = sentiment_labels[sentiment_id]
        confidence = scores[0][sentiment_id].item()

        # Get individual scores
        negative_score = scores[0][0].item()
        neutral_score = scores[0][1].item()
        positive_score = scores[0][2].item()

        return sentiment, confidence, {
            'negative': round(negative_score, 4),
            'neutral': round(neutral_score, 4),
            'positive': round(positive_score, 4)
        }

    except Exception as e:
        print(f"[ERROR] Sentiment analysis failed: {e}")
        return None, None, None


def process_sentiment_analysis():
    """Process all posts in clean_posts collection"""
    print("=" * 80)
    print("Sentiment Analysis")
    print("=" * 80)
    print(f"Model: {MODEL_NAME}")
    print(f"Database: {connection_str}/{MONGODB_DATABASE}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # Load model
    print(f"\n[INFO] Loading sentiment model: {MODEL_NAME}")
    print("[INFO] This may take a few moments on first run...")

    try:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
        print("[SUCCESS] Model loaded successfully")
    except Exception as e:
        print(f"[ERROR] Failed to load model: {e}")
        return

    # Get posts without sentiment
    collection = db['clean_posts']
    posts = list(collection.find({'sentiment': {'$exists': False}}))

    print(f"\n[INFO] Found {len(posts)} posts to analyze")

    if not posts:
        print("[INFO] No posts need sentiment analysis")
        return

    # Process each post
    processed = 0
    errors = 0

    for i, post in enumerate(posts, 1):
        post_id = post.get('postId', 'unknown')
        combined_text = post.get('combinedText', '')

        if not combined_text:
            print(f"[WARN] Post {post_id}: No text to analyze")
            errors += 1
            continue

        # Analyze sentiment
        sentiment, confidence, scores = analyze_sentiment(combined_text, tokenizer, model)

        if sentiment:
            # Update post in MongoDB
            collection.update_one(
                {'_id': post['_id']},
                {
                    '$set': {
                        'sentiment': sentiment,
                        'sentimentConfidence': round(confidence, 4),
                        'sentimentScores': scores,
                        'sentimentAnalyzedAt': datetime.now()
                    }
                }
            )

            processed += 1

            if i % 10 == 0:
                print(f"[PROGRESS] Analyzed {i}/{len(posts)} posts")
        else:
            errors += 1

    # Summary
    print("\n" + "=" * 80)
    print("SENTIMENT ANALYSIS SUMMARY")
    print("=" * 80)
    print(f"Posts analyzed: {processed}")
    print(f"Errors: {errors}")
    print(f"Total: {len(posts)}")

    # Show sentiment distribution
    sentiment_counts = {}
    for sentiment in ['negative', 'neutral', 'positive']:
        count = collection.count_documents({'sentiment': sentiment})
        sentiment_counts[sentiment] = count

    print(f"\nSentiment Distribution:")
    print(f"  - Positive: {sentiment_counts.get('positive', 0)}")
    print(f"  - Neutral: {sentiment_counts.get('neutral', 0)}")
    print(f"  - Negative: {sentiment_counts.get('negative', 0)}")

    print("=" * 80)
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)


if __name__ == '__main__':
    process_sentiment_analysis()
