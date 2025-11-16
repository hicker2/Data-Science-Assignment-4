# Wine Dataset Archival Information Package (AIP)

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
Created: 2025-11-16 13:52:54
Creator: Wine Dataset AIP Creator Script
