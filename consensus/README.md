# Cross-pipeline consensus

Compares the two pipeline rankings. Neither pipeline reads the other's output;
this comparison is performed afterwards from the two Excel exports.

**Notebook:** `cross_pipeline_consensus_v2.ipynb`

Two matching rules are used.

**Strict**, identical canonical SMILES. Ten compounds match across the two
libraries. Most are reference comparators (caffeic acid, ferulic acid,
p-coumaric acid, nicotinic acid, 3,5-DHBA, hippuric acid, indole-3-lactic acid,
phenyllactic acid, HPLA, lactic, propionic and butyric acids) that were included
in both as anchors.

**Family level**, shared ring chemotype. The two libraries are built on
different acid side chains, so a shared substituent does not imply the same
molecule. `4-CF3-PLA` (alpha-hydroxy chain) and `4-CF3-HCA` (propionic chain)
are different compounds with the same ring substitution. Forty pairs match this
way.

## What it reports

Rank agreement between the two pipelines, **with molecular size controlled
for**, because both rank partly on size and the shared compounds span a wide
heavy-atom range by construction.

| Set | n | Heavy atoms | Spearman rho | Partial rho, controlling heavy atoms |
|---|---|---|---|---|
| Strict, identical SMILES | 10 | 5 to 15 | 0.976 (p = 1.5e-06) | 0.690 (p = 0.027) |
| Family level, chemotype | 40 | 11 to 17 | 0.692 (p = 7.5e-07) | 0.535 (p = 3.8e-04) |

The family-level set is the stronger evidence: four times the n, a much
narrower size range, and a size-controlled correlation that holds at
p = 0.0004. A leave-one-out is reported for both, and neither rests on a single
pair.

Indole-3-lactic acid is the only compound in the top 15 of both rankings, at
6th of 67 in the HPLA branch and 8th of 71 in the DHCA branch. Six chemotypes
fall within the top 15% of both: 4-hydroxy-3-trifluoromethyl, hydroxynaphthyl,
trifluoromethyl, naphthyl, cyano and indole.

## What it does not report

No chance-overlap statistic. A hypergeometric or similar test assumes the
shared compounds were drawn at random from a common pool. They were not: they
are reference acids both libraries include by design. Such a test would return
a p-value describing that assumption rather than the data.

The two pipelines also share a receptor model, ligand preparation, docking
engine and conformer generation, so their agreement is partial corroboration,
quantified above, rather than independent validation.

## Running

Set `HPLA_DIR` and `DHCA_DIR` in the first code cell to the two pipeline
working folders. The notebook reads the two result workbooks and writes
`cross_pipeline_consensus.xlsx` with three sheets: strict consensus, family
consensus, and the agreement statistics.

Nothing here re-docks or retrains. It reads the two saved workbooks only.
