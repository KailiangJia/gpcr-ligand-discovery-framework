# Data

## QSAR training set

Retrieved live from ChEMBL at run time by the HPLA notebook, across 16 Class A
GPCR targets: HCA1/GPR81, HCA2/GPR109A, HCA3/GPR109B, FFA1, FFA2, FFA3, FFA4,
GPR84, GPR91, GPR99, LPA1, S1P1, EP2, EP4, prostacyclin receptor, thromboxane
receptor.

Activities reported as IC50, Ki, EC50 or Kd in nM are used. Seven curated
reference activities are appended to anchor the training space. Canonical-SMILES
deduplication yields **12,441 unique compounds**, of which 11,846 (95.22%) carry
an active label.

**Because the data is pulled live, results depend on the ChEMBL release.** The
pull is now stamped automatically; `chembl_training_pull_meta.json` in the
deposit records the release, the timestamp, the per-target counts and whether
every target returned the expected number of rows.

For the deposited run:

| | |
|---|---|
| ChEMBL release | ChEMBL_37, verified against the API status endpoint |
| Pulled | 2 December 2026, 02:17 UTC |
| Raw activities retrieved | 18,434, matching the expected total exactly |
| Targets returning zero rows | none |
| Failed targets | none |
| Integrity checks passed | 6 of 6 |

The cache records the per-target row counts it was built from and refuses to
load if the file is short of them, so a pull truncated by a transient API
failure cannot be silently reused.

## What is deposited with the Zenodo record

Record, concept DOI: <https://doi.org/10.5281/zenodo.22087184>

The deposit matching this state of the repository is version v2.9,
<https://doi.org/10.5281/zenodo.24850870>.

- `chembl_training_pull.csv`, the derived training table: ChEMBL ID, canonical
  SMILES, binary activity label. This is a derived table, not a redistribution
  of ChEMBL.
- `chembl_training_pull_meta.json`, the provenance of that pull.
- The two pipeline Excel exports and the cross-pipeline consensus workbook.
- Docked poses for both branches, with their reproducibility stamps.
- The prepared receptor and `receptor_provenance.json`.
- Publication figures and the run report.

ChEMBL is distributed under CC BY-SA. Depositing a derived label table with
attribution is appropriate; redistributing a bulk copy would propagate
share-alike terms to this repository.

## Version caveat

`requirements.txt` records the environment of the deposited run, taken from the
run report: Python 3.13.18, RDKit 2026.09.3, numpy 2.4.6, scikit-learn 1.6.1,
pandas 2.2.3, Vina 1.2.7. Packages the run report does not record are marked as
unverified in that file.

Random seeds are fixed at 42 throughout and `vina_cpu` is pinned to 1, so
docking is deterministic and two consecutive passes agree to 0.0000 kcal/mol.
The machine-learning stages are seeded but not pinned against library changes,
so re-running under different scikit-learn versions is not guaranteed to
reproduce the published values to the last decimal.

## Not deposited

Trained RF and MLP model files, and the RDKit descriptor cache. Pickled objects
break across library versions and unpickling executes arbitrary code.
Regenerate the models from the notebook using the fixed seed of 42, and the
descriptor cache by running the descriptor stage with `USE_DESC_CACHE = False`.
