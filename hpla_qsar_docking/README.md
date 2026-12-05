# DCAR-1 ligand discovery: HPLA branch

Virtual screening of a 4-hydroxyphenyllactic acid (HPLA) analogue library
against the *Caenorhabditis elegans* orphan GPCR DCAR-1, combining molecular
docking into a homology-guided orthosteric site with a two-model QSAR consensus
trained on ChEMBL bioactivity data.

- **Notebook:** `DCAR1_Pipeline_v2_9_deposit.ipynb`
- **Receptor:** DCAR-1, UniProt `G5EDI0`, AlphaFold predicted structure
- **Parent scaffold:** 4-hydroxyphenyllactic acid, `OC(Cc1ccc(O)cc1)C(=O)O`
- **Library:** 67 analogues after deduplication by canonical SMILES
- **QSAR training set:** ChEMBL_37, 16 verified receptors, 12,441 compounds

`VERSION` in `CONFIG` is `2.5` and names the result set, not the notebook
revision. The workbook is therefore `..._v2_5.xlsx` while the notebook is
v2.9. The bundle cell names the archive from the notebook inside it, so the
archive and its notebook always agree.

## Requirements

Developed and run in Google Colab with Google Drive mounted. Outside Colab,
remove the two `drive` lines in the first cell and set the working directory to
a local path.

Installed by the first cell: `rdkit`, `biopython`, `chembl_webresource_client`,
`py3Dmol`, `meeko`, `gemmi`, `vina`, `umap-learn`, `adjustText`, `seaborn`,
`openpyxl`. AutoDock Vina is compiled from source and requires `swig` and the
Boost development headers, which the same cell installs through `apt`. The
runtime must be restarted after the first cell completes.

## Caching

Several stages reuse earlier results rather than recomputing them. This is what
makes a re-run cheap, and it is also the thing most likely to produce a result
that does not correspond to the current parameters. Each cache and its override:

| What is cached | Where | How to force recomputation |
|---|---|---|
| Prepared receptor | `dcar1_receptor_prepared.pdbqt` with `receptor_provenance.json` | `FORCE_REBUILD = True` in Stage 1b |
| Docked poses, real site | `poses/` | `FORCE_REDOCK = True` in Stage 3 |
| Docked poses, control site | `poses_decoy/` | `FORCE_REDOCK = True` in Stage 22 |
| ChEMBL activity pull | `chembl_training_pull.csv` with its metadata JSON | `FORCE_REFRESH = True` in Stage 4a |
| Molecular descriptors | `descriptors_cache.pkl` | `USE_DESC_CACHE = False` in Stage 4b |

### How pose reuse is validated

A saved pose is reused only when it would be reproduced by re-docking. Each pose
directory carries a `_box.json` stamp recording the box centre and size,
receptor MD5, random seed, CPU count and exhaustiveness. On entry each docking
stage compares the current parameters against that stamp. Any difference moves
the directory to `<name>_stale_<timestamp>/` and re-docks, printing which field
changed.

Reuse is only valid because docking is deterministic here. Vina parallelises its
Monte Carlo search and combines results in completion order, so at more than one
thread a fixed seed does not give a fixed answer. `vina_cpu` is pinned to 1, and
two consecutive passes agree to 0.0000 kcal/mol.

The ChEMBL cache records the per-target record counts it was built from and
refuses to load if the file is short of them, so a pull truncated by a transient
API failure cannot be silently reused.

## Receptor preparation

The receptor PDBQT is prepared by `mk_prepare_receptor.py` from meeko. The
prepared file is verified before use: it must contain `OA` typed oxygens and
hydrogen bond donors, and must not have lost atoms relative to the source PDB.
Preparation fails loudly rather than falling back to any hand-written
alternative.

Atom typing is not cosmetic. AutoDock Vina scores on five terms, one of which is
hydrogen bonding, and that term depends on `OA` and `NA` typing to identify
acceptors. A receptor carrying bare element symbols in the type column scores
every ligand with that term inert.

`receptor_provenance.json` records the preparation tool and version, the exact
command, the source PDB and its MD5, the MD5 of the prepared file, and the atom
type counts. The pose stamps reference that MD5, so poses can always be traced
to the receptor they were docked against. The deposited receptor is MD5
`a19bb28666e644f6c31e3cdbbe16e544`, 3,970 atoms, 537 `OA`, 765 `HD`, 3 `NA`,
the same file the DHCA branch uses.

## Scoring

Each compound receives a docking score and two independent QSAR probabilities.

**Docking.** AutoDock Vina into a 24 Å cubic box at the homology-guided
orthosteric centre, seed 42, exhaustiveness 8, single-threaded.

**QSAR.** A random forest and a multilayer perceptron, each trained on 12,441
ChEMBL compounds across 16 receptors selected by HGNC gene symbol and UniProt
accession rather than by hardcoded ChEMBL identifier. Both are evaluated by
10-fold cross-validation grouped on Bemis-Murcko scaffold, so no scaffold
appears in both training and test folds.

Because 95.2 percent of the training compounds are active, accuracy, precision,
recall and F1 sit close to the base rate and carry little information.
Scaffold-grouped ROC-AUC is the primary metric, reported alongside balanced
accuracy and Matthews correlation coefficient, neither of which can be inflated
by the class imbalance.

**Consensus.** A compound receives one vote per model calling it active. The
combined score averages the two probabilities.

## The applicability label

The two-classifier vote is reported as a **QSAR applicability domain** label,
`In domain` or `Out of domain`, not as an activity tier. This is a change from
earlier versions and the reason matters.

61 of 67 compounds are called by both classifiers. That is not a ranking, it is
a scaffold gate. The two-classifier vote has three possible outcomes and
therefore a ceiling of log2(3) = 1.585 bits of information; the observed
61/6 split carries 0.435 bits, 27.4 percent of that ceiling, against the
log2(67) = 6.07 bits that ordering 67 compounds would require.

The six compounds outside the domain are exactly the six that do not carry the
scaffold: propionic acid, lactic acid, butyric acid, 3,5-dihydroxybenzoic acid,
4-hydroxyphenylglycine and dehydro-HPLA. The separation is complete
(Mann-Whitney p = 3.1 × 10⁻⁵, 0.000031). In all six the random forest declines
and the perceptron accepts, and the perceptron never drops below 0.53, which is
the expected behaviour of a model with a wide acceptance boundary.

Calling this an activity tier would claim the models discriminate within the
library, which they do not. Calling it an applicability domain states what it
actually measures: whether a compound resembles the training chemistry closely
enough for the models to speak to it. Rank within the library by docking score.

This label counts **classifiers**. The DHCA branch's tier label counts
**pockets**. They are different quantities with the same shape and must not be
compared as though they were the same measure.

## Controls

**Site specificity.** The full library is re-docked into a negative-control site
chosen as the alpha-carbon position maximally distant from all docked pocket
centres, subject to the search box enclosing at least 20 alpha carbons in a
region modelled at mean pLDDT above 70. The constraint matters: without it the
maximally distant position falls in the disordered tail, where docking into
empty space trivially produces no contacts.

**Determinism.** Two consecutive docking passes over the same compounds, to
confirm that the pinned thread count and seed give a reproducible result.

**Leakage.** Cross-validation is run both scaffold-grouped and on a random
split, and both are reported, so the difference between them is visible rather
than assumed.

**Size.** Docking score is regressed on heavy-atom count and the per-compound
residual is reported, so a compound that scores well for its size is
distinguishable from one that simply has more atoms. The correction is reported
rather than applied.

## Outputs

Written to the working folder:

| File | Contents |
|---|---|
| `DCAR1_Ligand_Optimization_Results_v2_5.xlsx` | Combined rankings, per-model scores, applicability label |
| `table2_cross_validation_v2_5.csv` | Cross-validation metrics, both splits |
| `residuals_hpla.csv` | Heavy-atom size correction, this branch only |
| `receptor_provenance.json` | Receptor preparation record |
| `poses/`, `poses_decoy/` | Best pose per compound, with box stamps |
| `figures/` | Diagnostic and publication figures |
| `figures/poses/` | One full-size pose figure per compound in the ranking figure |
| `figures/poses_named/` | One full-size pose figure per compound selected for testing |
| `DCAR1_run_report_<timestamp>.docx` | Parameters, results and verbatim cell output |
| `DCAR1_v<version>_bundle_<timestamp>.zip` | Everything above, for deposit |

### Pose figures

Two stages, deliberately separate. Stage 7 renders the top six by docking score.
Stage 7b renders the compounds selected for testing, at whatever they rank,
excluding any that Stage 7 already drew. The two answer different questions and
carry different captions, so they are different figures rather than one figure
with an extra panel.

Both stages delete their own previous figures before writing. The files are
numbered by position in the current selection, so without that a run drawing
fewer compounds than the last one leaves orphans behind that nothing overwrites
and nothing in the bundle marks as superseded.

### Branch separation

Nothing in this notebook reads the DHCA branch's files, and nothing writes into
its folders. Anything comparing the two branches lives in
`cross_pipeline_consensus_v2.ipynb`, which reads both workbooks directly and
owns every quantity that spans them. A cell here that opened the other branch's
workbook is how a DHCA output came to be sitting in an earlier HPLA deposit.

### Run report

The run report records the environment, every `CONFIG` parameter, the results
tables and the verbatim output of every cell. It reads the saved `.ipynb` rather
than the live session, so the notebook must be saved before the report is
generated or recent output will be missing from it.

### Deposit cleaner and bundle

The deposit cleaner writes a copy of the saved notebook with conversational
wording removed, and reports anything it could not account for. The bundle cell
then collects the receptor, provenance, results, figures, poses, cleaned
notebook and run report into a single archive with a manifest.

The archive is named from the notebook inside it, so the two cannot disagree. It
includes only the pose directories and results workbook named in `CONFIG`,
excludes any directory marked stale, and reports what it left out and why. If
the printed archive name and the printed notebook name disagree, the bundle
should not be deposited.

## Known limitations

Docking predicts binding affinity, not efficacy. Nothing here distinguishes an
agonist from an antagonist.

The negative control establishes that the site assignment is specific to the
site. It does not establish that the scoring function discriminates ligands from
non-ligands, which would require a property-matched decoy set and is not
available for a receptor with one experimentally confirmed ligand.

All ligands are docked as neutral species. The carboxylic acid group has a pKa
near 3.5 and is predominantly ionised at assay pH, so the species docked is not
the species present in the assay. A separate notebook addresses this.

The applicability label separates scaffold from non-scaffold compounds and does
nothing else. It is not evidence that the models rank within the library, and
it should not be reported as an activity call.
