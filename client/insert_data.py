from datetime import datetime
from mongo_helper import get_database

if __name__ == "__main__":
    db = get_database("distributed_lab", primary=True)
    collection = db["userprofiles"]

    # Insert sample data
    users = [
        {"user_id": 1, "username": "john", "email": "john@example.com", "last_login_time": datetime.utcnow()},
        {"user_id": 2, "username": "tom", "email": "tom@example.com", "last_login_time": datetime.utcnow()},
        {"user_id": 3, "username": "charlie", "email": "charlie@example.com", "last_login_time": datetime.utcnow()}
    ]

    collection.insert_many(users)
    print("Sample data inserted successfully.")
