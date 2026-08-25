# Cross-pipeline consensus

Compares the two pipeline rankings. Neither pipeline reads the other's output;
this comparison is performed afterwards from the two Excel exports.

Two matching rules are used.

**Strict** — identical canonical SMILES. Thirteen compounds match across the two
libraries. Most are reference comparators (caffeic acid, ferulic acid,
p-coumaric acid, nicotinic acid, 3,5-DHBA, hippuric acid, indole-3-lactic acid,
phenyllactic acid, HPLA, lactic, propionic and butyric acids) that were included
in both libraries as anchors.

**Family level** — shared ring chemotype. The two libraries are built on
different acid side chains, so a shared substituent does not imply the same
molecule. `4-CF3-PLA` (alpha-hydroxy chain) and `4-CF3-HCA` (propionic chain)
are different compounds with the same ring substitution.

## Notebook

`cross_pipeline_consensus.ipynb`

Set `HPLA_DIR` and `DHCA_DIR` at the top to the folders holding the two Excel
exports. The two pipelines write to separate folders, so this notebook takes two
paths rather than one. If a workbook is missing it lists what is in that folder
instead of failing with a bare error.

Reads the two pipeline Excel exports, canonicalises every SMILES with RDKit,
and applies both matching rules. Writes `cross_pipeline_consensus.xlsx` with a
sheet for each. Nothing is re-docked or retrained.

## How the chemotype is derived

The ring system and its substituents, with the acid side chain removed and
replaced by a dummy atom so that the attachment position is preserved. Without
the dummy, positional isomers such as 2-OH, 3-OH and 4-OH collapse to the same
string and match spuriously.

The parent chain is identified as the substituent branch carrying a carbonyl, so
esters, amides and nitriles are handled alongside the free acids. Compounds with
no ring system (lactic, propionic and butyric acid) have no chemotype and appear
only in the strict comparison.

## Output on the published data

    strict consensus   10 compounds
    family consensus   40 chemotypes

Of the ten exact matches, nine are reference comparators included in both
libraries as anchors. Only indole-3-lactic acid is a high-ranking compound in
both (HPLA rank 1, DHCA rank 7).

## Reading the ranks

Ranks are positions within each pipeline's own library and are not comparable
between branches. The HPLA branch ranks on a combined docking and QSAR score
with tiers from two model votes; the DHCA branch ranks on best-of-three-pockets
with tiers from three pocket votes. A shared chemotype means both pipelines
independently favoured the same ring substitution pattern from different
starting scaffolds, not that they scored the same molecule.
