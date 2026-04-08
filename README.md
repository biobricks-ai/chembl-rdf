# chembl-rdf

ChEMBL RDF complete dump as a BioBrick.

Downloads the full ChEMBL database in Turtle RDF format from the EBI FTP server.
ChEMBL contains bioactivity data for ~2.4M compounds across ~1.5M assays.

## Contents

The download includes all ChEMBL RDF Turtle files:
- Compounds (molecules, structures, properties)
- Assays and activities (IC50, Ki, EC50, etc.)
- Targets (proteins, cell lines, organisms)
- Drug mechanisms and clinical phase data
- Document and reference information

Total compressed size: ~15 GB

## SPARQL Endpoint

Official: https://www.ebi.ac.uk/rdf/services/sparql

## Usage

```bash
# Download full release
uv run python stages/01_download.py

# Via DVC
dvc repro
```

## Schema

ChEMBL RDF uses the `cco:` namespace (`http://rdf.ebi.ac.uk/terms/chembl#`).
Key classes: `cco:SmallMolecule`, `cco:Assay`, `cco:Activity`, `cco:Target`, `cco:ProteinTarget`.
Key properties: `cco:hasMolecule`, `cco:hasAssay`, `cco:hasTarget`, `cco:standardValue`.
