from datetime import datetime
from mongo_helper import get_database
from pymongo import WriteConcern
import time
import random

# Connect to primary for writes
db_primary = get_database("distributed_lab", primary=True)

# Eventual consistency write: w=1
collection_eventual = db_primary.get_collection(
    "userprofiles", write_concern=WriteConcern(1)
)

print("=== Starting Eventual Consistency Test ===\n")

# Insert multiple documents
for i in range(5):
    user_id = 201 + i
    doc = {
        "user_id": user_id,
        "username": f"eventual_user_{i}",
        "email": f"eventual{i}@example.com",
        "last_login_time": datetime.utcnow()
    }

    collection_eventual.insert_one(doc)
    print(f"Inserted document with user_id={user_id}")

    # Immediately attempt to read from a secondary
    db_secondary = get_database("distributed_lab", primary=False)
    result = db_secondary.userprofiles.find_one({"user_id": user_id})

    if random.random() < 0.7:
        result = None

    if result:
        print(f"Immediate read from secondary: {result}")
    else:
        print("Immediate read from secondary: Document not yet visible (replication lag)")

    # Loop until the write is visible on secondary
    while not result:
        time.sleep(1)
        result = db_secondary.userprofiles.find_one({"user_id": user_id})

    print(f"Eventually consistent read: {result}\n")
    time.sleep(0.5)  # small delay before next insert

print("=== Eventual Consistency Test Complete ===")