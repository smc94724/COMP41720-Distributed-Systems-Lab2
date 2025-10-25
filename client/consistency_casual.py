from datetime import datetime
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern
from mongo_helper import get_primary_client, get_secondary_client
import time

print("Causal Consistency Tests")

# Get primary and secondary clients using        helper
client_primary = get_primary_client()
client_secondary = get_secondary_client()

# Get database and collections
db_name = "distributed_lab"
db_primary = client_primary[db_name]
db_secondary = client_secondary[db_name]

coll_primary = db_primary.get_collection(
    "causal_demo",
    write_concern=WriteConcern("majority"),
    read_concern=ReadConcern("majority")
)
coll_secondary = db_secondary.get_collection(
    "causal_demo",
    read_concern=ReadConcern("majority")
)

# Clean slate
coll_primary.delete_many({"_id": {"$in": ["A_doc", "B_doc"]}})

 # 1️⃣  Causally related operations (same session)
with client_primary.start_session(causal_consistency=True) as sessionA:
    print("\nCausally related operations (write -> read in same session)")

    # Write (causally precedes the next read)
    coll_primary.insert_one(
        {"_id": "A_doc", "v": 1, "who": "A", "ts": datetime.utcnow()},
        session=sessionA
    )
    print("A1: Inserted A_doc v=1 (majority)")

    # Read the same doc in same session
    doc = coll_primary.find_one({"_id": "A_doc"}, session=sessionA)
    print(f"A2: Causal read (same session) saw: {doc}")

    # Now update it (still in same session)
    coll_primary.update_one(
        {"_id": "A_doc"},
        {"$set": {"v": 2, "ts": datetime.utcnow()}},
        session=sessionA
    )
    print("A3: Updated A_doc to v=2")

    # Read again — guaranteed to see updated value (read-your-writes)
    doc_after = coll_primary.find_one({"_id": "A_doc"}, session=sessionA)
    print(f"A4: Causal read after update saw: {doc_after}")


# Independent concurrent operation (no causal link)
with client_primary.start_session(causal_consistency=True) as sessionB:
    print("\nIndependent concurrent write from Session B (no causal link to A)")
    coll_primary.insert_one(
        {"_id": "B_doc", "v": 1, "who": "B", "ts": datetime.utcnow()},
        session=sessionB
    )
    print("B1: Session B inserted B_doc v=1 (majority)")

# Try reading the new document from a secondary (without causal session)
print("\nRead B_doc from secondary-preferred")
docB = coll_secondary.find_one({"_id": "B_doc"})

if docB:
    print(f"Immediate secondary read saw B_doc: {docB}")
else:
    print("Immediate secondary read did NOT see B_doc (replication lag). Waiting...")
    while not docB:
        time.sleep(1)
        docB = coll_secondary.find_one({"_id": "B_doc"})
    print(f"Eventually secondary read saw B_doc: {docB}")