#!/bin/bash
killall mongod
ps aux | grep -v grep | grep serve-demo | awk '{print $2}' | tail -1 | xargs kill -9
sleep 15
rm -f /tmp/mongodb-27017.sock
rm -f /tmp/mongodb-27018.sock
rm -f /tmp/mongodb-27019.sock  
