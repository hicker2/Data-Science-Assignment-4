import numpy as np
import pandas as pd
import h5py
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
import os
import hashlib
import zipfile

# Create directory structure for AIP
aip_name = "password_dataset_aip"
os.makedirs(aip_name, exist_ok=True)
os.makedirs(f"{aip_name}/data", exist_ok=True)
os.makedirs(f"{aip_name}/metadata", exist_ok=True)

# 1. CREATE HDF5 DATA FILE (minimal internal metadata)

# Read the CSV file
df = pd.read_csv('Data Science Assignment 2.csv')

# Clean column names
df.columns = df.columns.str.strip()

# Drop the empty 'Column 11' if it exists
if 'Column 11' in df.columns:
    df = df.drop('Column 11', axis=1)

# Create HDF5 file with hierarchical structure
hdf5_path = f"{aip_name}/data/password_dataset.h5"

with h5py.File(hdf5_path, 'w') as f:
    # Create main survey group
    survey_group = f.create_group('survey')

    # Add metadata
    survey_group.attrs['title'] = 'Password Security Survey'
    survey_group.attrs['n_responses'] = len(df)
    survey_group.attrs['n_questions'] = len(df.columns)

    # Create subgroups by school
    schools_group = survey_group.create_group('by_school')
    for school in df['What school do you belong to?'].unique():
        if pd.notna(school):
            school_data = df[df['What school do you belong to?'] == school]
            school_group = schools_group.create_group(school.replace(' ', '_'))

            # Store each column as a dataset
            for col in df.columns:
                data = school_data[col].fillna('').astype(str).values
                school_group.create_dataset(col, data=data, compression='gzip')

            school_group.attrs['n_responses'] = len(school_data)

    # Create subgroups by year
    years_group = survey_group.create_group('by_year')
    for year in df['What year are you?'].unique():
        if pd.notna(year):
            year_data = df[df['What year are you?'] == year]
            year_group = years_group.create_group(year.replace(' ', '_'))

            for col in df.columns:
                data = year_data[col].fillna('').astype(str).values
                year_group.create_dataset(col, data=data, compression='gzip')

            year_group.attrs['n_responses'] = len(year_data)

    # Create raw data group (all responses)
    raw_group = survey_group.create_group('raw_data')
    for col in df.columns:
        data = df[col].fillna('').astype(str).values
        raw_group.create_dataset(
            col.replace('/', '_').replace('?', ''),
            data=data,
            compression='gzip'
        )

# 2. CREATE DESCRIPTIVE METADATA (Dublin Core XML for OAI-PMH)


def create_dublin_core_metadata():
    oai_dc = ET.Element('oai_dc:dc', {
        'xmlns:oai_dc': 'http://www.openarchives.org/OAI/2.0/oai_dc/',
        'xmlns:dc': 'http://purl.org/dc/elements/1.1/',
        'xmlns:xsi': 'http://www.w3.org/2001/XMLSchema-instance',
        'xsi:schemaLocation': 'http://www.openarchives.org/OAI/2.0/oai_dc/ http://www.openarchives.org/OAI/2.0/oai_dc.xsd'
    })

    metadata = {
        'title': 'Data Science Assignment 2',
        'creator': ['Ryan Hickey', 'Alex Orr', 'Ngawang Ghongwatsang'],
        'subject': ['Password Security', 'Survey Data', 'Data Science'],
        'description': 'Results of a survey on password security practices among students.',
        'date': '2025-10-08',
        'type': 'Dataset',
        'format': 'application/x-hdf5',
        'source': 'Rensselaer Polytechnic Institute',
        'language': 'en',
        'rights': 'Public Domain'
    }

    for key, value in metadata.items():
        if isinstance(value, list):
            for v in value:
                elem = ET.SubElement(oai_dc, f'dc:{key}')
                elem.text = v
        else:
            elem = ET.SubElement(oai_dc, f'dc:{key}')
            elem.text = value

    return oai_dc


dc_metadata = create_dublin_core_metadata()
dc_xml_str = minidom.parseString(
    ET.tostring(dc_metadata)).toprettyxml(indent="  ")
with open(f"{aip_name}/metadata/dublin_core.xml", 'w') as f:
    f.write(dc_xml_str)


# 4. CREATE TECHNICAL METADATA (JSON)
technical_metadata = {
    "Collection_technology": "Google Forms",
    "data_structure": {
        "root_group": {
            "survey": {
                "attributes": {
                    "title": "Password Security Survey",
                    "n_responses": 1000,
                    "n_questions": 10
                },
                "subgroups": {
                    "by_school": {
                        "description": "Responses grouped by school"
                    },
                    "by_year": {
                        "description": "Responses grouped by year"
                    },
                    "raw_data": {
                        "description": "All survey responses"
                    }
                }
            }
        }
    },
}

with open(f"{aip_name}/metadata/technical_metadata.json", 'w') as f:
    json.dump(technical_metadata, f, indent=2)

# 5. CREATE PROVENANCE METADATA
provenance_metadata = {
    "data_source": "Data Science Assignment 2.csv",
    "data_collection_method": "Google Forms Survey",
    "data_processing": [
        "Data was collected by sending the Google Form in the repository to various students at Rensselear Polytechnic Institute.",
        "Responses were compiled into a CSV file.",
        "Data was cleaned and organized into an HDF5 file structure."
    ],
    "package_creation": {
        "created_by": "Wine Dataset AIP Creator Script",
        "creation_date": datetime.now().isoformat()
    }
}

with open(f"{aip_name}/metadata/provenance.json", 'w') as f:
    json.dump(provenance_metadata, f, indent=2)

# 6. CREATE METS (Metadata Encoding and Transmission Standard) - THE AIP MANIFEST
def create_mets():
    mets = ET.Element('mets', {
        'xmlns': 'http://www.loc.gov/METS/v2',
        'xmlns:xlink': 'http://www.w3.org/1999/xlink',
        'xmlns:xsi': 'http://www.w3.org/2001/XMLSchema-instance',
        'xsi:schemaLocation': 'http://www.loc.gov/METS/v2 http://www.loc.gov/standards/mets/mets2.xsd',
        'OBJID': 'password_dataset_aip_v1.0',
        'LABEL': 'Password Dataset AIP',
        'TYPE': 'dataset'
    })

    # METS Header
    mets_hdr = ET.SubElement(mets, 'metsHdr', {
        'CREATEDATE': datetime.now().isoformat()
    })
    agent = ET.SubElement(mets_hdr, 'agent', {
                          'ROLE': 'CREATOR', 'TYPE': 'ORGANIZATION'})
    ET.SubElement(agent, 'name').text = 'Password Dataset AIP Creator'

    # Unified Metadata Section (METS 2.0)
    md_sec = ET.SubElement(mets, 'mdSec', {'ID': 'MDSEC1'})

    # Descriptive metadata (Dublin Core)
    md_desc = ET.SubElement(
        md_sec, 'md', {'ID': 'MD_DESC1', 'USE': 'DESCRIPTIVE'})
    ET.SubElement(md_desc, 'mdRef', {
        'LOCREF': 'metadata/dublin_core.xml',
        'LOCTYPE': 'URL',
        'MDTYPE': 'DC'
    })

    # Technical metadata
    md_tech = ET.SubElement(
        md_sec, 'md', {'ID': 'MD_TECH1', 'USE': 'TECHNICAL'})
    ET.SubElement(md_tech, 'mdRef', {
        'LOCREF': 'metadata/technical_metadata.json',
        'LOCTYPE': 'URL',
        'MDTYPE': 'OTHER'
    })

    # Provenance metadata
    md_prov = ET.SubElement(md_sec, 'md', {'ID': 'MD_PROV1', 'USE': 'SOURCE'})
    ET.SubElement(md_prov, 'mdRef', {
        'LOCREF': 'metadata/provenance.json',
        'LOCTYPE': 'URL',
        'MDTYPE': 'OTHER'
    })

    # File Section
    file_sec = ET.SubElement(mets, 'fileSec')
    file_grp_data = ET.SubElement(
        file_sec, 'fileGrp', {'USE': 'DATA', 'ID': 'FG1'})

    with open(hdf5_path, 'rb') as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    file_elem = ET.SubElement(file_grp_data, 'file', {
        'ID': 'FILE1',
        'MIMETYPE': 'application/x-hdf5',
        'SIZE': str(os.path.getsize(hdf5_path)),
        'CHECKSUM': file_hash,
        'CHECKSUMTYPE': 'SHA-256',
        'MDID': 'MD_TECH1'
    })
    ET.SubElement(file_elem, 'FLocat', {
        'LOCREF': 'data/password_dataset.h5',
        'LOCTYPE': 'URL'
    })


    return mets


mets_xml = create_mets()
mets_xml_str = minidom.parseString(
    ET.tostring(mets_xml)).toprettyxml(indent="  ")
with open(f"{aip_name}/mets.xml", 'w') as f:
    f.write(mets_xml_str)

# 8. CREATE README
readme_content = """# Password Dataset Archival Information Package (AIP)

## Overview
This package contains the Password Dataset.

## Contents:
```
password_dataset_aip/
├── mets.xml                          # Master manifest (METS)
├── data/
│   └── password_dataset.h5          # HDF5 data file
├── metadata/
│   ├── dublin_core.xml              # Descriptive metadata
│   ├── technical_metadata.json      # Technical specifications
│   └── provenance.json              # Provenance information
```

## Metadata Standards Used
- **METS 2.0**: Package structure and manifest
- **Dublin Core**: Descriptive metadata
- **Custom JSON**: Technical and provenance metadata

## Data Access
The data is stored in HDF5 format at `data/password_dataset.h5`

## Package Creation
Created: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """
Creator: Password Dataset AIP Creator Script
"""

with open(f"{aip_name}/README.md", 'w', encoding='utf-8') as f:
    f.write(readme_content)

# 9. CREATE ZIP ARCHIVE (Optional - for distribution)


def create_zip_archive():
    zip_filename = f"{aip_name}.zip"
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(aip_name):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, os.path.dirname(aip_name))
                zipf.write(file_path, arcname)
    return zip_filename


zip_file = create_zip_archive()
