import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

PORT = 3141
SAMPLE_FILE_PATH = './sample-data.json'

# Load MONGO_URI from environment variable, with fallback
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017,localhost:27018,localhost:27019/?replicaSet=rs0')

DB_NAME = 'substringHospital'
COLLECTION_NAME = 'patients'

KEY_VAULT_DB_NAME = "keyVault"
KEY_VAULT_COLL_NAME = "__keyVault"
KEY_VAULT_NAMESPACE = f"{KEY_VAULT_DB_NAME}.{KEY_VAULT_COLL_NAME}"

#
# MongoDB Setup
#
# 96 random hardcoded bytes, because it's only an example
MASTER_KEY = "V2hlbiB0aGUgY2F0J3MgYXdheSwgdGhlIG1pY2Ugd2lsbCBwbGF5LCBidXQgd2hlbiB0aGUgZG9nIGlzIGFyb3VuZCwgdGhlIGNhdCBiZWNvbWVzIGEgbmluamEuLi4u"

os.environ["MONGOCRYPT_SHARED_LIB_PATH"] =  "~/Documents/1. Dev/software/mongodb/shared_lib/mongo_crypt_shared_v1-macos-arm64-enterprise-8.2.1/lib/mongo_crypt_v1.dylib"