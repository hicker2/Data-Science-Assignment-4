import numpy as np
import h5py
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
import os
import hashlib
import zipfile

# Create directory structure for AIP
aip_name = "wine_dataset_aip"
os.makedirs(aip_name, exist_ok=True)
os.makedirs(f"{aip_name}/data", exist_ok=True)
os.makedirs(f"{aip_name}/metadata", exist_ok=True)
os.makedirs(f"{aip_name}/documentation", exist_ok=True)

# Read the wine.data file
data = np.loadtxt('wine.data', delimiter=',')

# Separate features and labels
labels = data[:, 0].astype(int)
features = data[:, 1:]

feature_names = [
    'Alcohol', 'Malic acid', 'Ash', 'Alcalinity of ash', 'Magnesium',
    'Total phenols', 'Flavanoids', 'Nonflavanoid phenols', 'Proanthocyanins',
    'Color intensity', 'Hue', 'OD280/OD315 of diluted wines', 'Proline'
]

# 1. CREATE HDF5 DATA FILE (minimal internal metadata)
hdf5_path = f"{aip_name}/data/wine_dataset.h5"
with h5py.File(hdf5_path, 'w') as hf:
    hf.create_dataset('features', data=features, compression='gzip')
    hf.create_dataset('labels', data=labels, compression='gzip')
    hf['features'].attrs['feature_names'] = feature_names
    hf.attrs['creation_date'] = datetime.now().isoformat()

# 2. CREATE DESCRIPTIVE METADATA (Dublin Core XML for OAI-PMH)


def create_dublin_core_metadata():
    oai_dc = ET.Element('oai_dc:dc', {
        'xmlns:oai_dc': 'http://www.openarchives.org/OAI/2.0/oai_dc/',
        'xmlns:dc': 'http://purl.org/dc/elements/1.1/',
        'xmlns:xsi': 'http://www.w3.org/2001/XMLSchema-instance',
        'xsi:schemaLocation': 'http://www.openarchives.org/OAI/2.0/oai_dc/ http://www.openarchives.org/OAI/2.0/oai_dc.xsd'
    })

    metadata = {
        'title': 'Wine Recognition Dataset',
        'creator': ['Forina, M.', 'Stefan Aeberhard'],
        'subject': ['Wine', 'Chemical Analysis', 'Classification', 'Machine Learning'],
        'description': 'Results of a chemical analysis of wines grown in the same region in Italy but derived from three different cultivars. The analysis determined the quantities of 13 constituents found in each of the three types of wines.',
        'publisher': 'Institute of Pharmaceutical and Food Analysis and Technologies',
        'contributor': 'Riccardo Leardi',
        'date': '1991-07',
        'type': 'Dataset',
        'format': 'application/x-hdf5',
        'identifier': 'wine_dataset_v1.0',
        'source': 'Via Brigata Salerno, 16147 Genoa, Italy',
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
    "dataset_info": {
        "n_samples": int(features.shape[0]),
        "n_features": int(features.shape[1]),
        "n_classes": 3,
        "class_distribution": {
            "class_1": 59,
            "class_2": 71,
            "class_3": 48
        },
        "features": feature_names,
        "data_types": "All attributes are continuous",
        "missing_values": "None"
    },
    "collection_info": {
        "original_variables": 30,
        "included_variables": 13,
        "note": "Initial data set had around 30 variables, this version contains 13 dimensional subset"
    },
    "usage_recommendations": {
        "preprocessing": "Suggest to standardise variables for certain uses (e.g. for use with classifiers which are NOT scale invariant)",
        "suitability": "Well posed problem with well behaved class structures. Good for first testing of a new classifier, but not very challenging"
    },
    "benchmark_results": {
        "method": "leave-one-out technique on z-transformed data",
        "RDA": "100%",
        "QDA": "99.4%",
        "LDA": "98.9%",
        "1NN": "96.1%"
    }
}

with open(f"{aip_name}/metadata/technical_metadata.json", 'w') as f:
    json.dump(technical_metadata, f, indent=2)

# 5. CREATE PROVENANCE METADATA
provenance_metadata = {
    "sources": [
        {
            "author": "Forina, M. et al",
            "title": "PARVUS - An Extendible Package for Data Exploration, Classification and Correlation",
            "institution": "Institute of Pharmaceutical and Food Analysis and Technologies",
            "location": "Via Brigata Salerno, 16147 Genoa, Italy"
        }
    ],
    "contributors": [
        {
            "name": "Stefan Aeberhard",
            "email": "stefan@coral.cs.jcu.edu.au",
            "role": "Data provider",
            "date": "July 1991"
        },
        {
            "name": "Riccardo Leardi",
            "email": "riclea@anchem.unige.it",
            "role": "Attribute donor"
        },
        {
            "name": "C.Blake",
            "role": "Database updater",
            "date": "September 21, 1998"
        }
    ],
    "references": [
        {
            "citation": "S. Aeberhard, D. Coomans and O. de Vel, Comparison of Classifiers in High Dimensional Settings, Tech. Rep. no. 92-02, (1992), Dept. of Computer Science and Dept. of Mathematics and Statistics, James Cook University of North Queensland",
            "submitted_to": "Technometrics"
        },
        {
            "citation": "S. Aeberhard, D. Coomans and O. de Vel, THE CLASSIFICATION PERFORMANCE OF RDA, Tech. Rep. no. 92-01, (1992), Dept. of Computer Science and Dept. of Mathematics and Statistics, James Cook University of North Queensland",
            "submitted_to": "Journal of Chemometrics"
        }
    ]
}

with open(f"{aip_name}/metadata/provenance.json", 'w') as f:
    json.dump(provenance_metadata, f, indent=2)

# 6. COPY ORIGINAL DOCUMENTATION
with open(f"{aip_name}/documentation/wine.names", 'w') as f:
    with open('wine.names', 'r') as orig:
        f.write(orig.read())

# 7. CREATE METS (Metadata Encoding and Transmission Standard) - THE AIP MANIFEST


def create_mets():
    mets = ET.Element('mets', {
        'xmlns': 'http://www.loc.gov/METS/v2',
        'xmlns:xlink': 'http://www.w3.org/1999/xlink',
        'xmlns:xsi': 'http://www.w3.org/2001/XMLSchema-instance',
        'xsi:schemaLocation': 'http://www.loc.gov/METS/v2 http://www.loc.gov/standards/mets/mets2.xsd',
        'OBJID': 'wine_dataset_aip_v1.0',
        'LABEL': 'Wine Recognition Dataset AIP',
        'TYPE': 'dataset'
    })

    # METS Header
    mets_hdr = ET.SubElement(mets, 'metsHdr', {
        'CREATEDATE': datetime.now().isoformat()
    })
    agent = ET.SubElement(mets_hdr, 'agent', {
                          'ROLE': 'CREATOR', 'TYPE': 'ORGANIZATION'})
    ET.SubElement(agent, 'name').text = 'Wine Dataset AIP Creator'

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
        'LOCREF': 'data/wine_dataset.h5',
        'LOCTYPE': 'URL'
    })

    # Documentation file group
    file_grp_doc = ET.SubElement(
        file_sec, 'fileGrp', {'USE': 'DOCUMENTATION', 'ID': 'FG2'})
    file_doc = ET.SubElement(file_grp_doc, 'file', {
        'ID': 'DOC1',
        'MIMETYPE': 'text/plain'
    })
    ET.SubElement(file_doc, 'FLocat', {
        'LOCREF': 'documentation/wine.names',
        'LOCTYPE': 'URL'
    })

    # Structural Section (METS 2.0)
    struct_sec = ET.SubElement(mets, 'structSec')
    struct_map = ET.SubElement(struct_sec, 'structMap', {
        'TYPE': 'physical',
        'LABEL': 'Wine Dataset AIP Structure'
    })

    div_root = ET.SubElement(struct_map, 'div', {
        'TYPE': 'Archival Information Package',
        'LABEL': 'Wine Dataset AIP',
        'MDID': 'MD_DESC1'
    })

    div_data = ET.SubElement(div_root, 'div', {
        'TYPE': 'data',
        'LABEL': 'Dataset Files'
    })
    ET.SubElement(div_data, 'fptr', {'FILEID': 'FILE1'})

    div_doc = ET.SubElement(div_root, 'div', {
        'TYPE': 'documentation',
        'LABEL': 'Documentation'
    })
    ET.SubElement(div_doc, 'fptr', {'FILEID': 'DOC1'})

    return mets


mets_xml = create_mets()
mets_xml_str = minidom.parseString(
    ET.tostring(mets_xml)).toprettyxml(indent="  ")
with open(f"{aip_name}/mets.xml", 'w') as f:
    f.write(mets_xml_str)

# 8. CREATE README
readme_content = """# Wine Dataset Archival Information Package (AIP)

## Overview
This package contains the Wine Recognition Dataset.

## Contents:
```
wine_dataset_aip/
├── mets.xml                          # Master manifest (METS)
├── data/
│   └── wine_dataset.h5              # HDF5 data file
├── metadata/
│   ├── dublin_core.xml              # Descriptive metadata
│   ├── technical_metadata.json      # Technical specifications
│   └── provenance.json              # Provenance information
└── documentation/
    └── wine.names                   # Original documentation

```

## Metadata Standards Used
- **METS 2.0**: Package structure and manifest
- **Dublin Core**: Descriptive metadata
- **Custom JSON**: Technical and provenance metadata

## Data Access
The data is stored in HDF5 format at `data/wine_dataset.h5`:
- Dataset 'features': 178 × 13 array of wine chemical properties
- Dataset 'labels': 178 × 1 array of wine class labels (1-3)

## Citation
If using this dataset, please cite:
S. Aeberhard, D. Coomans and O. de Vel, Comparison of Classifiers in High 
Dimensional Settings, Tech. Rep. no. 92-02, (1992), Dept. of Computer Science 
and Dept. of Mathematics and Statistics, James Cook University of North Queensland.

## Package Creation
Created: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """
Creator: Wine Dataset AIP Creator Script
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