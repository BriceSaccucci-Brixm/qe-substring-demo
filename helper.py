import json
from datetime import datetime

def load_sample_from_file(file_path):
    try:
        with open(file_path, 'r') as f:
            docs = json.load(f)
        if not isinstance(docs, list):
            raise ValueError('Sample data must be a JSON array')
    except Exception as e:
        return f'Error reading sample file: {e}', 500
    return docs

def build_search_conditions(firstName=None, lastName=None, zipCode=None, ssn=None, notes=None, yearOfBirth=None):
    """
    Build search conditions for encrypted fields based on the provided parameters.
    
    Args:
        firstName (str): First name to search (minimum 3 characters)
        lastName (str): Last name to search (minimum 3 characters)  
        zipCode (str): Zip code to search (exactly 5 characters)
        ssn (str): Last 4 digits of SSN to search (exactly 4 characters)
        notes (str): Notes substring to search (minimum 3 characters)
        yearOfBirth (str): Year of birth to search (4 digits)
    
    Returns:
        list: List of search conditions for use in MongoDB $and expression
    """
    AND = []

    if firstName and len(firstName) >= 2:
        AND.append(
            {
                '$encStrStartsWith': {
                    'input': '$firstName',
                    'prefix': firstName
                }
            }
        )

    if lastName and len(lastName) >= 2:
        AND.append(
            {
                '$encStrStartsWith': {
                    'input': '$lastName',
                    'prefix': lastName
                }
            }
        )

    if zipCode and len(zipCode) == 5:
        AND.append(
            {
                '$eq': [
                    '$zipCode',
                    zipCode
                ]
            }
        )

    if ssn and len(ssn) == 4:
        AND.append(
            {
                '$encStrEndsWith': {
                    'input': '$ssn',
                    'suffix': ssn
                }
            }
        )

    if notes and len(notes) >= 2:
        AND.append(
            {
                '$encStrContains': {
                    'input': '$notes',
                    'substring': notes
                }
            }
        )

    # Add dateOfBirth conditions if yearOfBirth is provided
    if yearOfBirth and yearOfBirth.isdigit() and len(yearOfBirth) == 4:
        start_date = datetime.strptime(f'{yearOfBirth}-01-01', '%Y-%m-%d')
        end_date = datetime.strptime(f'{int(yearOfBirth) + 1}-01-01', '%Y-%m-%d')
        
        AND.extend([
            {
                '$gte': [
                    '$dateOfBirth',
                    start_date
                ]
            },
            {
                '$lt': [
                    '$dateOfBirth',
                    end_date
                ]
            }
        ])

    return AND

