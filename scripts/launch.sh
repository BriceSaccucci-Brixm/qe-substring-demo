#!/bin/bash

MONGOD_VERSION=$(mongod --version)

echo "Using mongod version: $MONGOD_VERSION"

nohup mongod --replSet rs0 --bind_ip localhost --port 27017 --dbpath "/Users/brice.saccucci/Documents/1. Dev/data/mongodb/db1" --logpath "/Users/brice.saccucci/Documents/1. Dev/data/mongodb/logs1/mongodb.log"  >/dev/null &
nohup mongod --replSet rs0 --bind_ip localhost --port 27018 --dbpath "/Users/brice.saccucci/Documents/1. Dev/data/mongodb/db2" --logpath "/Users/brice.saccucci/Documents/1. Dev/data/mongodb/logs2/mongodb.log" >/dev/null &
nohup mongod --replSet rs0 --bind_ip localhost --port 27019 --dbpath "/Users/brice.saccucci/Documents/1. Dev/data/mongodb/db3" --logpath "/Users/brice.saccucci/Documents/1. Dev/data/mongodb/logs3/mongodb.log" >/dev/null &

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

ps aux | grep -v grep | grep serve-demo | awk '{print $2}' | tail -1 | xargs kill -9
sleep 3

source .venv/bin/activate     
python3 serve-demo.py &
open http://localhost:3141
