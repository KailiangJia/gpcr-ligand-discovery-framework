# Data

## QSAR training set

Retrieved live from ChEMBL at run time by cell 12 of the HPLA notebook, across
16 Class A GPCR targets: HCA1/GPR81, HCA2/GPR109A, HCA3/GPR109B, FFA1, FFA2,
FFA3, FFA4, GPR84, GPR91, GPR99, LPA1, S1P1, EP2, EP4, prostacyclin receptor,
thromboxane receptor.

Activities reported as IC50, Ki, EC50 or Kd in nM are used. Seven curated
reference activities are appended to anchor the training space. Canonical-SMILES
deduplication yields approximately 14,000 unique compounds.

**Because the data is pulled live, results depend on the ChEMBL release.**

    ChEMBL release used for the published results: ChEMBL 37 (released 2026-05-01)

The v2.3 run that produced the published tables was executed on 3 May 2026, two
days after the ChEMBL 37 release, so that is the version the QSAR models were
trained against.

The notebook does not record the release automatically. To stamp it on future
runs, add this immediately before the data pull in Stage 4a:

```python
import requests
_st = requests.get('https://www.ebi.ac.uk/chembl/api/data/status',
                   headers={'Accept': 'application/json'}, timeout=20).json()
print(f"ChEMBL release: {_st['chembl_db_version']} ({_st['chembl_release_date']})")
```

## What to deposit with the Zenodo record

Record: <https://doi.org/10.5281/zenodo.22087185>

- `qsar_training_set.csv` — ChEMBL ID, canonical SMILES, binary activity label.
  This is a derived table, not a redistribution of ChEMBL.
- The two pipeline Excel exports.
- Docked poses.

ChEMBL is distributed under CC BY-SA. Depositing a derived label table with
attribution is appropriate; redistributing a bulk copy would propagate
share-alike terms to this repository.

## Version caveat

`requirements.txt` records the environment captured on 24 August 2026
(Python 3.13.15, numpy 2.1.3, scikit-learn 1.6.1). The published run was
executed on 3 May 2026 on an earlier Colab image, so package versions will have
differed. Random seeds are fixed at 42 throughout, but re-running with these
pins is not guaranteed to reproduce the published values to the last decimal.

## Not deposited

Trained RF and MLP model files. They break across scikit-learn versions and
unpickling executes arbitrary code. Regenerate them from the notebook using the
fixed seed of 42.
