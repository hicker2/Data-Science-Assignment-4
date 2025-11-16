# Password Dataset Archival Information Package (AIP)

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
Created: 2025-11-16 13:52:48
Creator: Password Dataset AIP Creator Script
