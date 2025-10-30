from datetime import datetime

def get():
    fields = {
        "fields": [
            {
                "path": "firstName",
                "bsonType": "string",
                "queries": [ {
                    "queryType": "prefixPreview",  # prefix queryable
                    "strMinQueryLength": 2,
                    "strMaxQueryLength": 8,
                    "caseSensitive": False,
                    "diacriticSensitive": False,
                } ]
            },
            {
                "path": "lastName",
                "bsonType": "string",
                "queries": [ {
                    "queryType": "prefixPreview",  # prefix queryable
                    "strMinQueryLength": 2,
                    "strMaxQueryLength": 8,
                    "caseSensitive": False,
                    "diacriticSensitive": False,
                } ]
            },
            {
                "path": "dateOfBirth",
                "bsonType": "date",
                "queries": [ {
                    "queryType": "range",  # range queryable
                    "min": datetime(1900, 1, 1),
                    "max": datetime(2099, 12, 31)
                } ]
            },
            {
                "path": "zipCode",
                "bsonType": "string",
                "queries": [ {"queryType": "equality"} ]  # equality queryable
            },
            {
                "path": "ssn",
                "bsonType": "string",
                "queries": [ {
                    "queryType": "suffixPreview",  # suffix queryable
                    "strMinQueryLength": 4,
                    "strMaxQueryLength": 4,
                    "caseSensitive": True,
                    "diacriticSensitive": True,
                } ]
            },
            {
                "path": "notes",
                "bsonType": "string",
                "queries": [ {
                    "queryType": "substringPreview",  # substring queryable
                    "strMinQueryLength": 2,
                    "strMaxQueryLength": 8,
                    "caseSensitive": False,
                    "diacriticSensitive": False,
                    "strMaxLength": 60
                } ]
            },
        ]
    }
    return fields