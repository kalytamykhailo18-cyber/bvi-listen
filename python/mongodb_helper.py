"""
MongoDB Connection Helper
Supports both local MongoDB and MongoDB Atlas
"""

import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


def get_mongodb_client():
    """
    Get MongoDB client - supports both local and Atlas

    Returns:
        tuple: (client, database_name, connection_string)
    """
    MONGODB_URI = os.getenv('MONGODB_URI')
    MONGODB_DATABASE = os.getenv('MONGODB_DATABASE', 'bvi')

    if MONGODB_URI:
        # MongoDB Atlas (cloud)
        client = MongoClient(MONGODB_URI)
        connection_str = "MongoDB Atlas (cloud)"
    else:
        # Local MongoDB
        MONGODB_HOST = os.getenv('MONGODB_HOST', 'localhost')
        MONGODB_PORT = int(os.getenv('MONGODB_PORT', '27017'))
        client = MongoClient(f'mongodb://{MONGODB_HOST}:{MONGODB_PORT}/')
        connection_str = f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}"

    return client, MONGODB_DATABASE, connection_str
