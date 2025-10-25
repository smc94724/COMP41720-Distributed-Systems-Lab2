from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

# MongoDB nodes and replica set
MONGO_NODES = [
    "mongo1:27017",
    "mongo2:27017",
    "mongo3:27017",
    "mongo4:27017",
    "mongo5:27017"
]
REPLICA_SET = "rs0"

def get_primary_client():
    """
    Returns a client connected to the primary node with majority write concern.
    """
    uri = "mongodb://" + ",".join(MONGO_NODES) + f"/?replicaSet={REPLICA_SET}"
    client = MongoClient(
        uri,
        w="majority",
        wtimeoutMS=5000,
        retryWrites=True
    )
    client.admin.command("ping")
    return client

def get_secondary_client():
    """
    Returns a client preferring secondary nodes with majority read concern.
    """
    uri = "mongodb://" + ",".join(MONGO_NODES) + f"/?replicaSet={REPLICA_SET}"
    client = MongoClient(
        uri,
        readPreference="secondaryPreferred",
        w="majority",
        wtimeoutMS=5000,
        retryWrites=True
    )
    client.admin.command("ping")
    return client

def get_database(name, primary=True):
    """
    Returns a database object with proper read/write concerns.
    """
    client = get_primary_client() if primary else get_secondary_client()
    return client.get_database(
        name,
        write_concern=WriteConcern("majority"),
        read_concern=ReadConcern("majority")
    )