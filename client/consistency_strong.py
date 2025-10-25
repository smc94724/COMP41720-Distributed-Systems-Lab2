from datetime import datetime
from mongo_helper import get_database
from pymongo.write_concern import WriteConcern
from pymongo.read_concern import ReadConcern

# Connect to primary for writes
db_primary = get_database("distributed_lab", primary=True)

# Strongly consistent write: majority write concern
collection_strong = db_primary.get_collection(
    "userprofiles", write_concern=WriteConcern("majority")
)

# Insert a strongly consistent document
collection_strong.insert_one({
    "user_id": 101,
    "username": "strong_user",
    "email": "strong@example.com",
"last_login_time": datetime.utcnow()
})
print("Strongly consistent write done.")

# Read from another node with majority read concern
db_secondary = get_database("distributed_lab", primary=False)
collection_read = db_secondary.get_collection(
    "userprofiles", read_concern=ReadConcern("majority")
)

result = collection_read.find_one({"user_id": 101})
print("Read result from secondary:", result)
