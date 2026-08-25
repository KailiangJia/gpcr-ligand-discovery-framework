# HPLA branch (v2.2)

Homology-guided orthosteric docking combined with RF/MLP QSAR.

Notebook: `hpla_docking_qsar_pipeline_v2.2.ipynb`

P2Rank is not used in this branch. Docking uses a Class A homology-guided
orthosteric search box; pocket detection belongs to the DHCA branch.

Parent scaffold: 4-hydroxyphenyllactic acid, `OC(Cc1ccc(O)cc1)C(=O)O`.
Naming convention: `-LA` and `-PLA` suffixes.

## Stages

| Stage | Cell | Does |
|---|---|---|
| 1 | 6 | Fetch and verify the receptor AlphaFold structure |
| 2 | 8 | Build the analog library, deduplicate by canonical SMILES |
| 3 | 10 | AutoDock Vina docking into the orthosteric box |
| 4a-c | 12-14 | Pull ChEMBL training data, compute descriptors, train RF + MLP |
| 5 | 16 | Score the library, compute the combined ranking |
| 6 | 18-19 | PCA, UMAP, K-means chemical-space analysis |
| 7 | 21 | Excel export |
| 10 | 23 | Orthosteric pocket validation, 6 A cutoff |
| 11 | 25 | Sequence alignment to reference Class A GPCRs |
| 12 | 27 | Package and download outputs |

## Key parameters

All in the `CONFIG` dictionary, cell 4.

- Search box: 24 A cube centred on `[-2.66, -2.27, -7.64]`
- Vina: exhaustiveness 8, 5 poses, seed 42
- Morgan fingerprints: radius 2, 1024 bits
- Random Forest: 200 trees, `class_weight='balanced'` when the active fraction
  falls outside [0.2, 0.8]
- MLP: hidden layers (256, 128), max 500 iterations, early stopping, StandardScaler
- Cross-validation: 10-fold stratified
- Pocket validation: 6 A contact cutoff, PASS at >= 50% of contacts in TM3/5/6/7

## Scoring

```
dock_norm      = 1 - (score - min) / (max - min)
combined_score = (consensus_score + dock_norm) / 2
```

`consensus_score` is the mean of the RF and MLP predicted probabilities.
Because the docking term is min-max normalised across the library, combined
scores are relative to the library and are not comparable across runs with
different library composition.## Activity labelling

Compounds are labelled active when the reported ChEMBL activity is below
10 uM (`standard_value < 10000` with units in nM). An unused `pact_threshold`
key that implied a 1 uM cutoff was removed; it was never read by any cell.
