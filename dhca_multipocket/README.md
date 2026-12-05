# DCAR-1 ligand discovery: DHCA branch

Virtual screening of a 3,4-dihydroxyhydrocinnamic acid (DHCA) analogue library
against the *Caenorhabditis elegans* orphan GPCR DCAR-1, by molecular docking
into three predicted binding pockets with a consensus ranking across two
independent sites.

- **Notebook:** `dhca_multipocket_pipeline_v1.0.6_deposit.ipynb`
- **Receptor:** DCAR-1, UniProt `G5EDI0`, AlphaFold predicted structure
- **Parent scaffold:** 3,4-dihydroxyhydrocinnamic acid, `OC(=O)CCc1ccc(O)c(O)c1`
- **Library:** 71 analogues. Suffix `-PA` denotes propionic acid derivatives and
  `-HCA` hydrocinnamic acid derivatives; amino-acid derivatives are DOPA-based.
  The two suffixes are scaffolds, not spellings: `Indole-PA` and
  `Indole-3-lactic acid` are different compounds that differ by one hydroxyl.

## Requirements

Developed and run in Google Colab with Google Drive mounted. Outside Colab,
remove the two `drive` lines in the first cell and set `PROJECT` to a local
directory.

Installed by the first cell: `rdkit`, `biopython`, `chembl_webresource_client`,
`py3Dmol`, `meeko`, `gemmi`, `vina`, `seaborn`, `openpyxl`. AutoDock Vina is
compiled from source and requires `swig` and the Boost development headers,
which the same cell installs through `apt`. The runtime must be restarted after
the first cell completes.

## Running

Set the working folder in the first cell:

```python
PROJECT = '/content/drive/MyDrive/DCAR1_pipeline_DHCA'
```

Everything else resolves from it. Then run the cells in order. A complete run
from a cold start takes approximately two hours, dominated by docking.

## Caching

Several stages reuse earlier results rather than recomputing them. This is what
makes a re-run cheap, and it is also the thing most likely to produce a result
that does not correspond to the current parameters. Each cache and its override:

| What is cached | Where | How to force recomputation |
|---|---|---|
| Prepared receptor | `dcar1_receptor_prepared.pdbqt` with `receptor_provenance.json` | Set `FORCE_REBUILD = True` in Stage 1b |
| Docked poses | `poses_dhca_v1_0_2/P7/`, `/P18/`, `/P25/` | Set `FORCE_REDOCK = True` in the Stage 3 helper |
| Stage 4 consensus state | `DCAR1_DHCA_Optimization_Results_v1_0_2.xlsx` | Re-run Stage 4 instead of the restore cell before Stage 6 |

### How pose reuse is validated

A saved pose is reused only when it would be reproduced by re-docking. Each pose
directory carries a `_box.json` stamp recording the pocket centre, box size,
receptor MD5, random seed, CPU count and exhaustiveness. On entry the Stage 3
helper compares the current parameters against that stamp. Any difference moves
the whole directory to `poses_dhca_<version>_stale_<timestamp>/` and re-docks
from scratch, printing which field changed.

Reuse is only valid because docking is deterministic here. Vina parallelises its
Monte Carlo search and combines results in completion order, so at more than one
thread a fixed seed does not give a fixed answer. `vina_cpu` is therefore pinned
to 1. Two consecutive passes over the same compounds agree to 0.0000 kcal/mol.

A pose directory with no `_box.json` was produced before stamping was
introduced. Its provenance cannot be established and it should not be reused or
deposited.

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
`a19bb28666e644f6c31e3cdbbe16e544`, 3,970 atoms, 537 `OA`, 765 `HD`, 3 `NA`.

OpenBabel is not used. On this structure it types 69 nitrogens as hydrogen bond
acceptors, including 36 arginine NE, 18 lysine NZ and 9 tryptophan NE1, all of
which are N-H donors. meeko types 3, all histidine ND1, which is correct for the
3 histidines present.

## Pocket coordinates

The three pocket centres are hardcoded in `CONFIG`:

| Pocket | Centre (x, y, z) | Box |
|---|---|---|
| P7 | 8.89, 0.50, −15.65 | 20 Å cubic |
| P18 | 3.02, −11.86, −8.32 | 20 Å cubic |
| P25 | 9.65, −10.81, −15.70 | 20 Å cubic |

They originate from a single prior P2Rank run and this notebook does not invoke
P2Rank. The install cell downloads P2Rank 2.4 because earlier versions referred
to it, but nothing reads it.

P7 has since been reproduced: running P2Rank 2.4 on the same AlphaFold model
under all ten configurations distributed with the program returns it as the
top-ranked pocket every time, 1.95 to 3.87 Å from the centre above, with a score
of 21.11 against 9.47 for the next-best pocket. P18 and P25 are not recovered by
any configuration, and no configuration returns more than fourteen pockets for
this receptor. They are reported as used rather than as reproducible.

## Consensus ranking

Each compound is docked independently into each pocket. P7 and P25 are then
**merged into a single voting site**, and the vote is taken across two sites
rather than three.

| Votes | Tier | n |
|---|---|---|
| 2/2 | Strong | 11 |
| 1/2 | Moderate | 14 |
| 0/2 | Below threshold | 46 |

### Why P7 and P25 are one site, not two

P7 and P25 are not independent. Their centres are 11.34 Å apart, their 20 Å
boxes overlap by 41.7 percent of their volume, their scores correlate at
r = 0.9967, and their votes agree on 68 of 71 compounds. Counting both meant
that a compound clearing two of three thresholds had, almost always, cleared the
same surface window twice.

P18 is the only site that behaves differently. It is the only one whose ranking
is not essentially a molecular weight readout (r² = 0.028, p = 0.16, against
0.700 and 0.694 for P7 and P25), and the only one that excludes anything: 18 of
71 compounds score more than 2 kcal/mol worse in P18 than in their best pocket,
the worst by 3.40. P7 and P25 exclude nothing.

Merging changes the tier of one compound and leaves the published top ten
intact. The three-site vote and the two-site vote were both computed before the
change, and the comparison is printed by Stage 4 on every run.

### What the vote is and is not

The vote is a per-site quartile, not an absolute score threshold, so tier
assignments depend on library composition and are not comparable across runs
with different libraries. The label is a coarse grouping, not a ranking: within
a tier, order by score.

The tier label here counts **pockets**. The HPLA branch's label counts
**classifiers**. They are different quantities with the same shape and must not
be compared as though they were the same measure.

## Outputs

Written to the working folder:

| File | Contents |
|---|---|
| `DCAR1_DHCA_Optimization_Results_v1_0_2.xlsx` | Cross-pocket rankings, per-pocket rankings, top candidates |
| `receptor_provenance.json` | Receptor preparation record |
| `poses_dhca_v1_0_2/P*/` | Best pose per compound per pocket, plus the box stamp |
| `figures_dhca/` | Publication figures, PNG at 300 dpi with vector PDF where applicable |
| `figures_dhca/classifier_call_rate_dhca_v1_0_2.csv` | Per-site call rate and label information content |
| `figures_dhca/pocket_independence_dhca_v1_0_2.csv` | Size dependence, pocket correlation and exclusion, per site |
| `figures_dhca/size_correction_table.csv` | Heavy-atom regression and per-compound residual |
| `DCAR1_run_report_<timestamp>.docx` | Parameters, results and verbatim cell output for the run |
| `DCAR1_bundle_v<version>_<timestamp>.zip` | Everything above, for deposit |

### Figures

| Figure | Contents |
|---|---|
| `figure_1_tier_breakdown` | Compounds per tier |
| `figure_2_above_parent` | Compounds scoring better than the parent |
| `figure_2a/2b/2c` | Per-pocket rankings, P7, P18, P25 |
| `figure_3_lipinski` | Lipinski compliance |
| `figure_4_p7_vs_p25` | P7 against P25, annotated with r, median absolute difference and box overlap |
| `figure_4a/4b` | PCA by score and by cluster |
| `figure_5_pca_clusters`, `5a`, `5b`, `5c` | Cluster structure and heatmap |
| `figure_6_size_correction` | Score against heavy-atom count |
| `figure_7_size_corrected_residual` | Per-compound residual against the size fit |
| `figure_poses` | Top six by score, in the pocket each scored best in |
| `figure_poses_named` | The compounds selected for testing, excluding any already in `figure_poses` |
| `poses/pose_NN_<compound>` | One full-size figure per compound in `figure_poses` |
| `poses_named/named_NN_<compound>` | One full-size figure per compound in `figure_poses_named` |

Both pose stages delete their own previous figures before writing. The files are
numbered by position in the current selection, so without that a run drawing
fewer compounds than the last one leaves orphans behind that nothing overwrites
and nothing in the bundle marks as superseded.

`figure_poses_named` exists because the compounds going to the bench are not the
same set as the top six by score. Keeping them in separate figures keeps one
question per figure: what scored best, and what is being tested.

### Run report

The run report records the environment, every `CONFIG` parameter, the results
tables and the verbatim output of every cell. It reads the saved `.ipynb` rather
than the live session, so the notebook must be saved before the report is
generated or recent output will be missing from it.

### Deposit cleaner and bundle

The deposit cleaner writes a copy of the saved notebook with conversational
wording removed, and reports anything it could not account for. The bundle cell
then collects the receptor, provenance, results, figures, poses, cleaned
notebook and run report into a single archive.

The archive is named from the notebook inside it, so the two cannot disagree.
It includes only the pose directory named in `CONFIG['poses_dir']`, excludes any
directory marked stale, and reports what it left out and why.

## Known limitations

Docking predicts binding affinity, not efficacy. Nothing here distinguishes an
agonist from an antagonist.

Figure 2 of the published manuscript was produced by an earlier version of this
notebook, before the parent SMILES was corrected to a catechol, and cannot be
regenerated by re-running this code.

All ligands are docked as neutral species. The carboxylic acid group has a pKa
near 3.5 and is predominantly ionised at assay pH, so the species docked is not
the species present in the assay. A separate notebook addresses this.

Ranking in this branch is strongly size dependent in two of the three pockets.
The size correction is reported rather than applied, so a reader can see both
the raw ranking and what remains of it once heavy-atom count is controlled for.

The cross-pocket vote has two voters. A two-voter vote has three possible
outcomes and therefore a ceiling of log2(3) = 1.585 bits, against the
log2(71) = 6.15 bits that ordering 71 compounds would require. The tier label is
a coarse grouping and is not a substitute for the score.
