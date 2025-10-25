from datetime import datetime
from mongo_helper import get_database
from pymongo import WriteConcern
import time

def test_write_concern():
    db_primary = get_database("distributed_lab", primary=True)

    # w=1
    start = time.time()
    db_w1 = db_primary.with_options(write_concern=WriteConcern(w=1))
    db_w1.userprofiles.insert_one({
        "user_id": 20,
        "username": "alice",
        "email": "alice@example.com",
        "last_login_time": datetime.utcnow()
    })
    print("w=1 write done in {:.4f} seconds".format(time.time() - start))

    # w=majority
    start = time.time()
    db_majority = db_primary.with_options(write_concern=WriteConcern(w="majority"))
    db_majority.userprofiles.insert_one({
        "user_id": 21,
        "username": "bob",
        "email": "bob@example.com",
        "last_login_time": datetime.utcnow()
    })
    print("w=majority write done in {:.4f} seconds".format(time.time() - start))

    # w=all
    start = time.time()
    db_all = db_primary.with_options(write_concern=WriteConcern(w=len(db_primary.client.nodes)))
    db_all.userprofiles.insert_one({
        "user_id": 22,
        "username": "carol",
        "email": "carol@example.com",
        "last_login_time": datetime.utcnow()
    })
    print("w=all write done in {:.4f} seconds".format(time.time() - start))


def test_read_from_secondary():
    db_secondary = get_database("distributed_lab", primary=False)
    result = db_secondary.userprofiles.find_one({"user_id": 21})
    print("Read from secondary (user_id=21):", result)

if __name__ == "__main__":
    print("=== Testing Write Concerns ===")
    test_write_concern()

    print("\n=== Testing Read from Secondary ===")
    test_read_from_secondary()
