
from flask import Flask, request, send_from_directory, redirect, url_for, jsonify
from pymongo import MongoClient
from datetime import datetime
from pymongo.encryption_options import AutoEncryptionOpts
from pymongo.encryption import ClientEncryption
from bson.codec_options import CodecOptions
from bson.binary import STANDARD
from faker import Faker
import random
import argparse
from pprint import pprint

import config
import encrypted_fields_map
import helper 

fake = Faker()

# Parse command line arguments
parser = argparse.ArgumentParser(description='MongoDB Queryable Encryption Demo Server')
parser.add_argument('--mongo-uri', type=str, help='MongoDB connection URI (default: from config.py)')
args = parser.parse_args()

# Use command line MONGO_URI if provided, otherwise use config
MONGO_URI = args.mongo_uri if args.mongo_uri else config.MONGO_URI

print(f"Using MongoDB URI: {MONGO_URI}")

#######################################################################################################################
# Bootstrap MongoDB Client with Auto Encryption
#######################################################################################################################
kms_creds = {
    'local': {
        'key': config.MASTER_KEY
    }
}

auto_encryption_opts = AutoEncryptionOpts(
    kms_providers=kms_creds,
    key_vault_namespace=config.KEY_VAULT_NAMESPACE,
)

encrypted_client = MongoClient(
        host=MONGO_URI, 
        auto_encryption_opts=auto_encryption_opts)

# Encapsulate ClientEncryption for explicit encryption
client_encryption = ClientEncryption(
    kms_providers=kms_creds,
    key_vault_namespace=config.KEY_VAULT_NAMESPACE,
    key_vault_client=encrypted_client,
    codec_options=CodecOptions(uuid_representation=STANDARD)
)

#######################################################################################################################
# API setup
#######################################################################################################################
app = Flask(__name__, static_folder='.', static_url_path='')

# Disable caching for all responses
def nocache(response):
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response
app.after_request(nocache)

#######################################################################################################################
# Route '/'
#######################################################################################################################
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

#######################################################################################################################
# Route '/destroy_db'
#######################################################################################################################
@app.route('/destroy-db', methods=['POST'])
def destroy_db():
    print('Dropping database...')
    encrypted_client.drop_database(config.DB_NAME)
    encrypted_client.drop_database(config.KEY_VAULT_DB_NAME)
    return 'Database dropped', 200


#######################################################################################################################
# Route '/load-sample'
#######################################################################################################################
@app.route('/load-sample', methods=['POST'])
def load_sample():
    print('Destroying database...')
    destroy_db()

    encrypted_fields=encrypted_fields_map.get()
    
    print('Creating collection...')
    client_encryption.create_encrypted_collection(
        database=encrypted_client[config.DB_NAME],
        name=config.COLLECTION_NAME,
        encrypted_fields=encrypted_fields,
        kms_provider='local'
    )
    
    print('Reading sample file...')
    docs = helper.load_sample_from_file(config.SAMPLE_FILE_PATH)

    print('Inserting sample data...')
    for d in docs:
        d['dateOfBirth'] = datetime.strptime(d['dateOfBirth'], '%Y-%m-%d')
        d['ssn'] = '000-00-0000'  # Not in the sample file
        d['notes'] = d['notes'][:60]
        d['status'] = {}
        d['status']['value'] = random.choice(['Stable', 'Critical', 'Under Observation', 'Discharged'])
        d['status']['timestamp'] = fake.date_time_between_dates(datetime_start='-30d', datetime_end='now')

    # Load data in batches
    BATCH_SIZE = 50
    inserted = 0
    while inserted < len(docs):
        encrypted_client[config.DB_NAME][config.COLLECTION_NAME].insert_many(
            docs[inserted : inserted + BATCH_SIZE])
        inserted += BATCH_SIZE
    
    return 'Sample data loaded', 200

#######################################################################################################################
# Route '/add-patient'
#######################################################################################################################
@app.route('/add-patient', methods=['POST'])
def add_patient():
    
    # Validate required fields
    if not all([
            request.form.get('firstName', ''), 
            request.form.get('lastName', ''), 
            request.form.get('dateOfBirth', ''), 
            request.form.get('zipCode', ''), 
            request.form.get('ssn', '')
            ]):
        return 'Missing required fields', 400
    
    print('Adding new patient...')
    encrypted_client[config.DB_NAME][config.COLLECTION_NAME].insert_one(
            document={
                'firstName': request.form.get('firstName', '').strip(),
                'lastName': request.form.get('lastName', '').strip(),
                'dateOfBirth': datetime.strptime(request.form.get('dateOfBirth', '').strip(), '%Y-%m-%d'),
                'zipCode': request.form.get('zipCode', '').strip(),
                'ssn': request.form.get('ssn', '').strip(),
                'notes': request.form.get('notes', '').strip(),
                'status': {
                    'value': 'Admitted',
                    'timestamp': datetime.now()
                }    
            })
    
    return redirect(url_for('index'))

#######################################################################################################################
# Route '/search'
#######################################################################################################################
@app.route('/search', methods=['GET'])
def search():
    #
    # Create a compound $expr for searching
    #
    print('Searching...\n')

    # Build search conditions using helper function
    firstName = request.args.get('firstName', '').strip()
    lastName = request.args.get('lastName', '').strip()
    zipCode = request.args.get('zipCode', '').strip()
    ssn = request.args.get('ssn', '').strip()
    notes = request.args.get('notes', '').strip()
    yearOfBirth = request.args.get('yearOfBirth', '').strip()
    
    # Build encrypted field conditions (without dateOfBirth and zipCode)
    and_block = helper.build_search_conditions(
        firstName=firstName if firstName else None,
        lastName=lastName if lastName else None,
        ssn=ssn if ssn else None,
        notes=notes if notes else None
    )
    
    pipeline = []
    
    # Build match conditions
    match_conditions = {}
    
    # Add dateOfBirth condition outside of $expr
    if yearOfBirth and yearOfBirth.isdigit() and len(yearOfBirth) == 4:
        start_date = datetime.strptime(f'{yearOfBirth}-01-01', '%Y-%m-%d')
        end_date = datetime.strptime(f'{int(yearOfBirth) + 1}-01-01', '%Y-%m-%d')
        match_conditions['dateOfBirth'] = {
            '$gte': start_date,
            '$lt': end_date
        }
    
    # Add zipCode condition outside of $expr (equality comparison)
    if zipCode and len(zipCode) == 5:
        match_conditions['zipCode'] = zipCode
    
    # Add encrypted field conditions inside $expr if any exist
    if len(and_block) > 0:
        match_conditions['$expr'] = {
            '$and': and_block
        }
    
    pipeline.append({'$match': match_conditions})
        
    pipeline.append({'$project': { '_id': 0, '__safeContent__': 0 }})

    pipeline.append({'$limit': 100})

    # Query MongoDB
    cursor = encrypted_client[config.DB_NAME][config.COLLECTION_NAME].aggregate(pipeline)
    
    # Process results
    docs = []
    for doc in cursor:
        # Reformat DOB
        doc['dateOfBirth'] = doc['dateOfBirth'].strftime('%Y-%m-%d')
        docs.append(doc)
    docs = list(docs)
    
    print('\n******************************* Query Pipeline *****************************************\n')
    pprint(pipeline)
    print('\n****************************************************************************************\n')
    print(f'\nQuery returned {len(docs)} documents.')
    print('\n****************************************************************************************\n')

    # Return the pipeline and the results
    return jsonify({
        'pipeline': pipeline,
        'results': docs,
        'count': len(docs)
    })


if __name__ == '__main__':
   app.run(host='0.0.0.0', port=config.PORT, debug=True)
