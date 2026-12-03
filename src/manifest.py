import json
from pathlib import Path
import logging

CONTACT_ATTRIBUTES = {
    'contactid': ('string', 'Unique primary key for the contact'),
    'firstname': ('string', 'First name of the contact'),
    'lastname': ('string', 'Last name of the contact'),
    'emailaddress1': ('string', 'Primary email address'),
    'createdon': ('dateTime', 'ISO 8601 creation timestamp'),
    'statecode': ('int64', 'Status code: 0 for Active, 1 for Inactive'),
}

SALES_ORDER_ATTRIBUTES = {
    'salesorderid': ('string', 'Unique order identifier'),
    'customerid': ('string', 'Foreign key reference to Contact'),
    'totalamount': ('decimal', 'Total order amount in USD'),
    'createdon': ('dateTime', 'ISO 8601 transaction timestamp'),
}


def generate_attributes(attributes_map: dict) -> list[dict]:
    attributes = []

    for name, (data_type, description) in attributes_map.items():
        attribute = {'name': name, 'dataType': data_type, 'description': description}

        attributes.append(attribute)

    return attributes


def generate_entity(name: str, description: str, attributes_map: dict) -> dict:
    entity = {
        '$type': 'LocalEntity',
        'name': name,
        'description': description,
        'attributes': generate_attributes(attributes_map),
        'partitions': [
            {
                'name': f'{name}Partitions',
                'location': f'{name}/{name}.csv',
                'fileFormatSettings': {
                    '$type': 'CsvFormatSettings',
                    'columnHeaders': True,
                    'delimiter': ',',
                },
            },
        ],
    }

    return entity


def generate_manifest() -> dict:
    manifest = {
        'name': 'EnterpriseDataLake',
        'description': 'CDM Manifest for Ingested Customer and Sales Data',
        'version': '1.0',
        'entities': [
            generate_entity(
                'Contact',
                'Standard CDM Contact entity for individual customers',
                CONTACT_ATTRIBUTES,
            ),
            generate_entity(
                'SalesOrder',
                'Standard CDM SalesOrder entity for transactions',
                SALES_ORDER_ATTRIBUTES,
            ),
        ],
        'relationships': [
            {
                '$type': 'SingleKeyRelationship',
                'name': 'Contact_SalesOrder_Relationship',
                'fromAttribute': {
                    'entityName': 'SalesOrder',
                    'attributeName': 'customerid',
                },
                'toAttribute': {'entityName': 'Contact', 'attributeName': 'contactid'},
            }
        ],
    }

    return manifest


def save_manifest(file_path: Path) -> None:
    with open(file=file_path, mode='w', encoding='utf-8') as file:
        json.dump(generate_manifest(), file, indent=2)

    logging.info('Successfuly created model.json')
