#!/bin/bash

# Load environment variables from .env file
if [ -f .env ]; then
    # Use a more robust method to load .env that handles quoted values
    set -a  # automatically export all variables
    source .env
    set +a  # stop automatically exporting
fi

# Check for required environment variables
if [ -z "$MONGODB_DATA_PATH" ]; then
    echo "❌ ERROR: MONGODB_DATA_PATH environment variable is not set!"
    echo "Please create a .env file with the following variables:"
    echo "  MONGODB_DATA_PATH=/path/to/your/mongodb/data"
    echo "  MONGO_URI=mongodb://localhost:27017,localhost:27018,localhost:27019/?replicaSet=rs0"
    echo ""
    echo "You can copy .env.example to .env and customize it:"
    echo "  cp .env.example .env"
    exit 1
fi

if [ -z "$MONGO_URI" ]; then
    echo "❌ ERROR: MONGO_URI environment variable is not set!"
    echo "Please create a .env file with the following variables:"
    echo "  MONGODB_DATA_PATH=/path/to/your/mongodb/data"
    echo "  MONGO_URI=mongodb://localhost:27017,localhost:27018,localhost:27019/?replicaSet=rs0"
    echo ""
    echo "You can copy .env.example to .env and customize it:"
    echo "  cp .env.example .env"
    exit 1
fi

echo "Installing Python dependencies..."
pip install -r requirements.txt

MONGOD_VERSION=$(mongod --version)
echo "Using mongod version: $(mongod --version)"
echo "Using MongoDB data path: $MONGODB_DATA_PATH"

nohup mongod --replSet rs0 --bind_ip localhost --port 27017 --dbpath "$MONGODB_DATA_PATH/db1" --logpath "$MONGODB_DATA_PATH/logs1/mongodb.log" >/dev/null &
nohup mongod --replSet rs0 --bind_ip localhost --port 27018 --dbpath "$MONGODB_DATA_PATH/db2" --logpath "$MONGODB_DATA_PATH/logs2/mongodb.log" >/dev/null &
nohup mongod --replSet rs0 --bind_ip localhost --port 27019 --dbpath "$MONGODB_DATA_PATH/db3" --logpath "$MONGODB_DATA_PATH/logs3/mongodb.log" >/dev/null &

until mongosh mongodb://localhost:27017 --eval 'db.hello' 2>&1 >/dev/null; do
	sleep 1
done
until mongosh mongodb://localhost:27018 --eval 'db.hello' 2>&1 >/dev/null; do
	sleep 1
done
until mongosh mongodb://localhost:27019 --eval 'db.hello' 2>&1 >/dev/null; do
	sleep 1
done

echo All mongod instances are up.

mongosh mongodb://localhost:27017 \
		--eval 'rs.initiate( {
        _id: "rs0",
        members: [
            {
            _id: 0,
            host: "localhost:27017"
            },
            {
            _id: 1,
            host: "localhost:27018"
            },
            {
            _id: 2,
            host: "localhost:27019"
            }
        ]
        })'

echo Replica set initiated.


TIMEOUT_SEC=60
POLL_INTERVAL=2
START_TIME=$(date +%s)
NB_INSTANCES=${#RET_INSTANCE_PUBLIC_DNS[@]}
NB_INSTANCES_OK=0
ELAPSED_TIME=0
until ((${NB_INSTANCES_OK} == ${NB_INSTANCES})); do
    CURRENT_TIME=$(date +%s)
    ELAPSED_TIME=$((${CURRENT_TIME} - ${START_TIME}))
    if ((${ELAPSED_TIME} > ${TIMEOUT_SEC})); then
        echo "--- TIME OUT!!! Exiting."
        exit 1
    fi

    echo "--- Waiting for ${NB_INSTANCES} node(s) to be available - ${NB_INSTANCES_OK} / ${NB_INSTANCES} - ${ELAPSED_TIME} s elapsed"
    sleep ${POLL_INTERVAL}
    NB_INSTANCES_OK=$(mongosh mongodb://localhost:27017 --eval 'rs.status()' | grep -E "PRIMARY|SECONDARY" | wc -l)
done

echo Replica set is fully operational.

ps aux | grep -v grep | grep serve-demo | awk '{print $2}' | head -1 | xargs kill -9
sleep 3

source .venv/bin/activate     
if [ -n "$MONGO_URI" ]; then
    python3 serve-demo.py --mongo-uri "$MONGO_URI" &
else
    python3 serve-demo.py &
fi
open http://localhost:3141
