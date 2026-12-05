# A Computational Framework for GPCR Ligand Discovery

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22087184.svg)](https://doi.org/10.5281/zenodo.22087184)

Two complementary computational pipelines for prioritising analogs of known
GPCR ligands, and code for comparing their outputs.

This repository accompanies the manuscript *A Computational Framework for GPCR
Ligand Discovery* (Strickland, Cabrera, Vela and Jia), submitted to
*Scientific Reports*.

The framework is demonstrated on an orphan GPCR of *Caenorhabditis elegans*,
starting from two of its known ligands. Each pipeline builds an analog library
from one parent scaffold and ranks it independently; neither reads the other's
results, and the comparison is performed afterwards.

| Directory | Notebook | Parent scaffold | Approach |
|---|---|---|---|
| `hpla_qsar_docking/` | `DCAR1_Pipeline_v2_9_deposit.ipynb` | 4-hydroxyphenyllactic acid | Homology-guided orthosteric docking + RF/MLP QSAR |
| `dhca_multipocket/` | `dhca_multipocket_pipeline_v1.0.6_deposit.ipynb` | 3,4-dihydroxyhydrocinnamic acid | P2Rank pocket detection + two-site consensus docking |
| `consensus/` | `cross_pipeline_consensus_v2.ipynb` | — | Strict and family-level comparison of the two rankings |

## Target structure

Both pipelines dock against the same AlphaFold model.

- UniProt **G5EDI0** (*dcar-1*, WormBase WBGene00007395, sequence C06H5.7, chromosome V)
- AlphaFold DB, model version 6 with fallback to 5, 4, 3

Both notebooks contain a hardcoded guard that rejects the structure if the
identity check fails. An earlier version of this work used the wrong accession;
the guard exists so that error cannot recur silently. Swapping in a different
receptor means changing the accession and the docking-box definition in the
`CONFIG` dictionary at the top of each notebook.

## Receptor preparation

The receptor PDBQT is prepared with `mk_prepare_receptor.py` from meeko and
verified before use. The deposited receptor is MD5
`a19bb28666e644f6c31e3cdbbe16e544`: 3,970 atoms, 537 `OA` acceptor oxygens, 765
`HD` polar hydrogens, 3 `NA` acceptor nitrogens.

This matters more than it looks. AutoDock Vina scores on five terms, one of
which is hydrogen bonding, and that term identifies acceptors from the AutoDock
atom type in the PDBQT type column. A receptor carrying bare element symbols
there scores every ligand with that term inert. An earlier version of this work
docked against such a receptor, and every score it produced is superseded.
`receptor_provenance.json` in each deposit records the preparation tool and
version, the exact command, the source PDB and its MD5, and the atom type
counts.

## Running

These notebooks were written for and run in Google Colab, and are deposited in
that form because that is the environment that produced the published results.
Each begins by setting a single working-folder variable that you can point
anywhere; outside Colab, skip the two `drive.mount` lines.

**See [RUNNING.md](RUNNING.md) before the first run.** The start-up sequence has
a step that is easy to loop on, because the cell labels in the comments are
offset from the cell positions.

```
!pip install rdkit biopython chembl_webresource_client py3Dmol meeko vina gemmi umap-learn
```

P2Rank 2.4 is downloaded by the DHCA notebook at run time from the upstream
GitHub release; it is not vendored here.

Every tunable parameter lives in a single `CONFIG` dictionary at the top of each
notebook. Random seeds are fixed at 42 throughout (docking, RF, MLP, K-means,
PCA, UMAP, and conformer embedding), and `vina_cpu` is pinned to 1, because Vina
combines its parallel Monte Carlo runs in completion order and a fixed seed does
not give a fixed answer above one thread.

## What each pipeline produces

**HPLA branch** — an expanded analog library, canonical-SMILES deduplicated;
AutoDock Vina docking into a homology-guided orthosteric box; a QSAR training
set pulled live from ChEMBL across 16 Class A GPCR targets; Random Forest and
MLP classifiers; a combined score averaging normalised docking and QSAR
consensus; PCA/UMAP/K-means chemical-space analysis; a negative-control docking
stage; and an Excel export.

The two-classifier vote is reported as a **QSAR applicability domain**, `In
domain` or `Out of domain`, not as an activity tier. 61 of 67 compounds are
called by both classifiers, and the six that are not are exactly the six lacking
the phenyllactic acid scaffold. That is a scaffold gate, not a ranking. Rank
within the library by docking score.

**DHCA branch** — a catechol/propionic-acid analog library; P2Rank pocket
detection; independent docking into pockets 7, 18 and 25; and a consensus
ranking with a per-site top-quartile vote.

The vote is taken across **two** sites, not three. P7 and P25 are 11.34 Å apart,
their 20 Å boxes overlap substantially, their scores correlate at Pearson
r = 0.991, and their votes agreed on 68 of 71 compounds, so they are merged into
a single voting site. P18 is the only site whose ranking is not substantially a
molecular weight readout (r² = 0.028 against 0.669 and 0.664), and the only one
that excludes any compound. Tiers are Strong (2/2), Moderate (1/2) and Below
threshold (0/2).

## Data

The QSAR training set is retrieved live from ChEMBL at run time, so results
depend on the ChEMBL release used. See `data/README.md`.

Trained model files are deliberately not deposited. Pickled scikit-learn models
break across library versions and unpickling executes arbitrary code; the models
are regenerated from the training script using the fixed seed. The RDKit
descriptor cache is omitted from the archive for the same reason.

## Reproducibility notes

- The two libraries use different naming conventions. The HPLA branch uses `-LA`
and `-PLA` suffixes; the DHCA branch uses `-PA` and `-HCA`. A compound such as
`4-CF3-PLA` and `4-CF3-HCA` shares a ring substituent but differs in the acid
side chain, and they are **not** the same molecule. The same applies within a
single branch: `Indole-PA` and `Indole-3-lactic acid` differ by one hydroxyl.
- Ten compounds appear in both libraries with identical canonical SMILES. Nine
are reference comparators included in both as anchors; only indole-3-lactic
acid falls within the top 15 of both branches. See `consensus/`.
- Agreement between the two pipelines is reported with molecular size
controlled for, because both rank partly on size. Across the ten shared
compounds the rank correlation is 0.976, falling to a partial correlation of
0.690 once heavy-atom count is controlled; across 40 chemotype-matched pairs it
is 0.692, falling to 0.535. Both figures are reported in each case.
- Docking scores are Vina scoring-function values and are not binding
affinities. They are used for ranking only. Both branches report a heavy-atom
size correction alongside the raw ranking.
- All ligands are docked as neutral species. The carboxylic acid group has a
pKa near 3.5 and is predominantly ionised at assay pH, so the species docked is
not the species present in the assay.

## Use of AI-assisted tools

Large language models (Anthropic Claude, Google Gemini) were used during
development of this code for debugging, code review, and figure formatting.
All code was reviewed and executed by the authors, and all scientific
interpretations, analyses, and conclusions are the authors' own.

## Citation

Archived at Zenodo. The concept DOI below always resolves to the latest
version:

<https://doi.org/10.5281/zenodo.22087184>

The deposit matching this state of the repository is version v2.9,
<https://doi.org/10.5281/zenodo.24850870>.

See `CITATION.cff` for the full citation metadata.

## License

MIT. See `LICENSE`.
