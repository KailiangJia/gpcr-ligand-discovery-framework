# A Computational Framework for GPCR Ligand Discovery

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22087185.svg)](https://doi.org/10.5281/zenodo.22087185)

Two complementary computational pipelines for prioritising analogs of known
GPCR ligands, and code for comparing their outputs.

This repository accompanies the manuscript *A Computational Framework for GPCR
Ligand Discovery* (Cabrera, Strickland, Vela and Jia), submitted to
*Scientific Reports*.

The framework is demonstrated on an orphan Class A GPCR of *Caenorhabditis
elegans*, starting from two of its known ligands. Each pipeline builds an analog
library from one parent scaffold and ranks it independently; neither reads the
other's results, and the comparison is performed afterwards.

| Directory | Notebook | Parent scaffold | Approach |
|---|---|---|---|
| `hpla_qsar_docking/` | `hpla_docking_qsar_pipeline_v2.2.ipynb` | 4-hydroxyphenyllactic acid | Homology-guided orthosteric docking + RF/MLP QSAR |
| `dhca_multipocket/` | `dhca_multipocket_pipeline_v1.0.1.ipynb` | 3,4-dihydroxyhydrocinnamic acid | P2Rank pocket detection + three-pocket docking |
| `consensus/` | `cross_pipeline_consensus.ipynb` | — | Strict and family-level comparison of the two rankings |

## Target structure

Both pipelines dock against the same AlphaFold model.

- UniProt **G5EDI0** (*dcar-1*, WormBase WBGene00007395, sequence C06H5.7, chromosome V)
- AlphaFold DB, model version 6 with fallback to 5, 4, 3

Both notebooks contain a hardcoded guard that rejects the structure if the
identity check fails. An earlier version of this work used the wrong accession;
the guard exists so that error cannot recur silently. Swapping in a different
receptor means changing the accession and the docking-box definition in the
`CONFIG` dictionary at the top of each notebook.

## Running

These notebooks were written for and run in Google Colab, and are deposited in
that form because that is the environment that produced the published results.
Each begins by setting a single working-folder variable that you can point
anywhere; outside Colab, skip the two `drive.mount` lines.

**See [RUNNING.md](RUNNING.md) before the first run.** The start-up sequence has
a step that is easy to loop on, because the cell labels in the comments are
offset from the cell positions.

Both notebooks were written for Google Colab and expect Google Drive to be
mounted.

```
!pip install rdkit biopython chembl_webresource_client py3Dmol meeko vina gemmi umap-learn
```

P2Rank 2.4 is downloaded by the DHCA notebook at run time from the upstream
GitHub release; it is not vendored here.

Every tunable parameter lives in a single `CONFIG` dictionary at the top of each
notebook. Random seeds are fixed at 42 throughout (docking, RF, MLP, K-means,
PCA, UMAP, and conformer embedding).

## What each pipeline produces

**HPLA branch** — an expanded analog library, canonical-SMILES deduplicated;
AutoDock Vina docking into a Class A homology-guided orthosteric box; a QSAR
training set pulled live from ChEMBL across 16 Class A GPCR targets; Random
Forest and MLP classifiers; a combined score averaging normalised docking and
QSAR consensus; PCA/UMAP/K-means chemical-space analysis; an orthosteric pocket
validation stage; and an Excel export.

**DHCA branch** — a catechol/propionic-acid analog library; P2Rank pocket
detection; independent docking into pockets 7, 18 and 25; cross-pocket consensus
ranking with a per-pocket top-quartile vote (STRONG 3/3, MODERATE 2/3, WEAK 1/3,
INACTIVE 0/3); an Excel export; and publication figures.

## Data

The QSAR training set is retrieved live from ChEMBL at run time, so results
depend on the ChEMBL release used. See `data/README.md`.

Trained model files are deliberately not deposited. Pickled scikit-learn models
break across library versions and unpickling executes arbitrary code; the models
are regenerated from the training script using the fixed seed.

## Reproducibility notes

- The two libraries use different naming conventions. The HPLA branch uses `-LA`
  and `-PLA` suffixes; the DHCA branch uses `-PA` and `-HCA`. A compound such as
  `4-CF3-PLA` and `4-CF3-HCA` shares a ring substituent but differs in the acid
  side chain, and they are **not** the same molecule.
- Thirteen compounds appear in both libraries with identical canonical SMILES.
  Most are reference comparators included in both as anchors.
- Docking scores are Vina scoring-function values and are not binding
  affinities. They are used for ranking only.

## Use of AI-assisted tools

Large language models (Anthropic Claude, Google Gemini) were used during
development of this code for debugging, code review, and figure formatting.
All code was reviewed and executed by the authors, and all scientific
interpretations, analyses, and conclusions are the authors' own.

## Citation

Archived at Zenodo: <https://doi.org/10.5281/zenodo.22087185>

See `CITATION.cff` for the full citation metadata.

## License

MIT. See `LICENSE`.
