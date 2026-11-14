# Multi-target evaluation — new and revised manuscript text

Drafted against `CycPepMCP_v6.docx` (paragraph numbers in brackets refer to that
file) and `CycPepMCP-SI-v4.docx`. Figures referenced:

| Manuscript label | File |
|---|---|
| Figure 5 | `results/figures/figure5_benchmark-01.png` |
| Extended Data Fig. 5 | `results/figures/afcycdesign_benchmark_summary.pdf` |
| Extended Data Fig. 6 | `results/figures/rfpeptides_benchmark_figure.pdf` |
| Extended Data Fig. 7 | `results/figures/helmgpt_benchmark_figure.pdf` |

All values below were recomputed from the campaign records on 2026-11-09 and
agree with the rendered panels. Predicted K_d is reported in nM: the HELM-GPT
affinity models emit log₁₀(K_d/nM), as the paper's own reward transform states
(score 0 ≡ 1 nM, score 2 ≡ 100 nM) and as the recipe reproducing its artifact
trains. The workflow's 10 µM gate is therefore a cut at 10,000 on that scale,
which is what the campaign applied.

---

## 1. Results — new section

Insert as a new Heading 2 after [158] (end of the HELM-GPT case study) and
before the Discussion [159].

### Multi-target evaluation across targets and workflows

The three case studies above each establish that a workflow runs end to end, but
a single target cannot distinguish a protocol that generalizes from one that
happened to suit its example. We therefore executed each workflow over a panel of
independent targets under fixed settings, scoring every design on independently
re-predicted structural metrics rather than on the quantities the optimizers
themselves minimize (Figure 5). In total, 2,000 RFpeptides designs (four targets
× 500), 4,000 AfCycDesign designs (four targets × two binder lengths × 500) and
approximately 32,700 HELM-GPT macrocycles (three targets, of which the top 20 per
target advanced to structural evaluation) were generated and scored, requiring no
user intervention beyond the initial natural-language instruction for each arm.

The dominant source of variance was the target, not the protocol. Within the
AfCycDesign campaign alone, run under identical settings, the fraction of designs
reaching the *Acceptable* tier (re-predicted pLDDT > 0.70 and iPAE < 0.30) ranged
from 81.0% for RbtA to 0% for PCSK9 (Figure 5A, Extended Data Fig. 5a,b). The
RFpeptides campaign spanned a similar range on its own panel, from 15.0% for MDM2
to 0% for PD-L1 (Figure 5B, Extended Data Fig. 6d,e). PCSK9 yielded no acceptable
design in 1,000 attempts, with a best-case iPAE of 0.329; we report this as a
negative result rather than a run failure, since the pipeline completed normally
and the same code produced the campaign's best arm on a different target. The
practical consequence is that a workflow's reported performance is inseparable
from the targets it was demonstrated on, which is the motivation for reporting a
panel rather than an exemplar.

Scoring on re-predicted rather than design-time values proved essential. Every
AfCycDesign arm was overstated by its own optimizer: design-time pLDDT exceeded
the independently re-predicted value by 0.07 to 0.36, and design-time iPAE
understated it by 0.13 to 0.39 (Supplementary Table 6.2). Once that optimism was
removed, no arm in the campaign reached the *Good* (pLDDT > 0.85, iPAE < 0.15) or
*Excellent* (pLDDT > 0.90, iPAE < 0.11) tier, although individual designs did —
the best Bcl-xL design reached pLDDT 0.95 at iPAE 0.20 (Extended Data Fig. 5d).
Because the optimizer selects on precisely the quantities that are inflated, a
ranking computed on design-time metrics is not a reliable guide to re-predicted
quality, and the two generations of metric should not be pooled.

Two further controls bound these values. A positive control against MDM2 reached
pLDDT 0.927, iPAE 0.101 and iPTM 0.878 under the same re-prediction protocol,
confirming that the pipeline resolves a confident peptide–target complex when one
exists; no production design in the campaign reached that tier. Conversely, two
of the four AfCycDesign targets were presented in cropped form — PCSK9 reduced
from 496 to 107 residues and RbtA from 441 to 166 — and re-predicting identical
peptides against both forms shows the effect to be large: median interface PAE
rises by 0.51–0.52 for RbtA and by 0.15–0.17 for PCSK9 when the intact protein is
restored (Extended Data Fig. 5c). The apparent advantage of these two arms in
Figure 5A is therefore substantially an artifact of target size. As run, the four
targets are of comparable extent (89–175 residues), so comparison between arms
remains internally consistent, but the absolute confidence values for PCSK9 and
RbtA should not be read as transferable to the intact proteins.

For RFpeptides, the deep-learning and physics-based filters behaved as close to
independent criteria. Recomputed interface energy correlated with contact
molecular surface as expected (within-target *r* = −0.25 to −0.77) but only
marginally with AlphaFold interface confidence (*r* = +0.05 to +0.09), so burying
substantial surface did not imply a confident predicted complex (Extended Data
Fig. 6a,c,d). PD-L1 illustrates the point directly: it produced more
physics-passing designs than any other target (130 of 500) while yielding none
that also satisfied the structural thresholds. Across the entire 2,000-design
panel four designs satisfied both sets of criteria, three against MDM2 and one
against GABARAP, and every one of the four is marginal on at least one
criterion: three clear the interface-energy threshold by less than two of their
own replicate standard deviations, and the fourth, which clears it by a wide
margin (−35.24 ± 0.18 REU), clears contact molecular surface by 1.4 Å² and
aggregation propensity by 1.1, each less than one replicate standard deviation.
Of the two structural criteria, only pLDDT binds at these thresholds: the
highest interface PAE among the 83 designs with pLDDT > 0.70 is 0.282, so the
iPAE < 0.30 criterion excludes none of them, and the structural pass is decided
by predicted confidence alone. Interface
energetics were computed in three independent replicates (6,000 evaluations) for
this reason; replicate spread is modest for aggregation propensity and contact
surface but non-negligible for interface energy (median SD 0.53–0.94 REU, with
individual designs exceeding 6 REU), and single-replicate values should not be
compared at finer resolution than a few REU.

Where no design clears a gate, the measured tail still constrains how much
sampling would be required to reach one. For RFpeptides the informative axis is
pLDDT, since interface PAE excludes no design at its own threshold; sweeping
pLDDT against the fixed physics criteria, the two arms that reach the gate imply
approximately 1,700 attempts for MDM2 and 5,000 for GABARAP per 10 jointly
passing designs, while extrapolating the measured tails of the two that do not
gives of order 3.7 × 10^4 for PD-L1 and 7.4 × 10^4 for MCL1 (Extended Data
Fig. 6g). On the same construction, 10 AfCycDesign designs
below iPAE 0.20 would require approximately 1,000 attempts for Bcl-xL and RbtA
against 2.3 × 10^5 for PCSK9 (Extended Data Fig. 5, sampling-yield panel). These
projections assume the measured log-linear tail continues to the gate and should
be read as order-of-magnitude guidance for allocating compute, not as predictions
for individual targets.

The HELM-GPT campaign occupies a different metric space and is not comparable on
structural confidence. Its three targets differed chiefly in predicted affinity:
median predicted K_d over the 20 advanced candidates was 4.59 nM for KRAS-G12D
and 4.35 nM for MDM2/p53, but 45.73 nM for PD-1/PD-L1 (Figure 5C, Extended Data
Fig. 7a), a tenfold spread that nonetheless leaves every arm an order of
magnitude inside the workflow's 10 µM gate. That gate consequently did not bind:
reinforcement learning drove the whole population below it, and the joint
Phase-1 filter retains 6,698, 9,381 and 9,980 macrocycles respectively, limited
throughout by permeability rather than by affinity. What the affinity axis
measures here is therefore how far each reward model was driven, not a
selection pressure that was exercised. Notably, PD-1/PD-L1 nonetheless presented the
highest median structural confidence of the three arms (Boltz-2 ligand iPTM 0.85;
Figure 5C), and its reward model showed top-decile enrichment of only 0.33, so
its structural agreement should not be read as independent confirmation of
binding. All four orthogonal criteria concurred on every one of the 20
candidates for MDM2/p53 and for PD-1/PD-L1, but for only 7 of 20 for KRAS-G12D,
which is held back by AlphaFold3 interface confidence (8 of 20 above 0.60
against 20 of 20 for the other two arms). MDM2/p53 achieved the best docking
score of the campaign (−9.61 kcal mol⁻¹), against −8.55 for KRAS-G12D and −6.71
for PD-1/PD-L1.

Two limitations bound the interpretation of this benchmark and are stated here
rather than in the Discussion because they constrain what Figure 5 can be used
for. First, the three workflows were not run on a shared target panel — only MDM2
appears in more than one arm, and in different roles — so Figure 5 compares
workflow–target arms and does not license a ranking of one protocol against
another. The three rows also report different quantities: the composite scores in
the right-hand column are three distinct formulas over three distinct metric
sets, and are commensurable only within a row. Second, the interface energetics
reported here supersede an earlier set of Stage-4 values produced by a silent
fallback to a synthetic metric generator after PyRosetta failed to load on the
compute nodes; because that stage returned a success code, the substitution was
not surfaced at run time. The affected values influenced only Stage-4 filtering
and the downstream composite ranking, all designs have since been recomputed, and
Stages 1–3 were unaffected. The episode is reported in full in Supplementary
Note 6 because it bears directly on how an agentic framework should treat
tool-level success codes, and it motivated three corrections to the
interface-metrics tool: the fallback now aborts rather than emitting synthetic
data, the contact-surface filter follows the declared peptide chain rather than
assuming the peptide is the first chain in the file, and the random seed is fixed
with replicate variance reported.

Taken together, the panel supports a narrower and more useful claim than the
single-target case studies alone: CycPepMCP executes each of the three protocols
reproducibly and without intervention across multiple targets, and the resulting
data are informative enough to show where each protocol fails. It does not
support a claim that any of the three protocols succeeds generally, and the
benchmark's main practical finding is that target difficulty, measured as the
sampling depth required to clear a workflow's own acceptance gates, varies by
more than two orders of magnitude across targets that are superficially similar.

---

## 2. Figure 5 caption

> **Figure 5 | Multi-target evaluation of the three CycPepMCP workflows.**
> Each row is one workflow run over its own target panel under fixed settings;
> rows are not comparable to one another, because the panels share no target and
> the composite scores in the right-hand column are three distinct formulas over
> three distinct metric sets (Methods). In every panel the violin shows the
> kernel density, the dark bar the interquartile range, the open circle and
> printed value the median, and each point one design.
> **A**, AfCycDesign, four targets at 500 designs per binder length pooled over
> lengths 14 and 16 (*n* = 1,000 per target; 4,000 total). Left, re-predicted
> interface PAE; middle, re-predicted pLDDT; right, composite score
> 0.50·pLDDT + 0.50·(1 − iPAE). All values are from an independent AF-multimer
> re-prediction, not from the optimizer's own objective. RbtA and PCSK9 were run
> against cropped targets and are not on the same footing as XIAP and Bcl-xL
> (Extended Data Fig. 5c).
> **B**, RFpeptides, four targets at 500 designs each (*n* = 2,000). Left,
> re-predicted interface PAE; middle, re-predicted pLDDT; right, the five-term
> Stage-5 composite score on recomputed interface energetics.
> **C**, HELM-GPT, three targets with the top 20 candidates per target advanced
> to structural evaluation (*n* = 60). Left, predicted membrane permeability;
> middle, Boltz-2 ligand iPTM; right, the Phase-3 composite score. These 20 per
> target were already selected on the Phase-1 reward, so each distribution is a
> truncated one.
> No acceptance line is drawn in any panel: the usable threshold is
> target-dependent, and a single shared gate would misrepresent the comparison.
> Per-target gate performance, attrition and the best design of each arm are
> given in Extended Data Figs. 5–7 and Supplementary Note 6.

---

## 3. Methods — revised subsection

Replace [191]–[192] ("Workflow benchmarking and visualization") with the
following two Heading 2 subsections.

### Workflow benchmarking and visualization

The three case studies were chosen to exercise distinct dimensions of the agentic
action space: AfCycDesign exercises single-MCP rapid optimization on a
well-defined pocket (MDM2); RFpeptides exercises multi-MCP heterogeneous
orchestration with deep-learning and physics-based filtering for canonical-AA
design (MCL1); and HELM-GPT exercises RL-driven multi-objective optimization with
ncAA chemistry and intracellular-target permeability (KRAS-G12D). Each skill
ships a standalone visualization pipeline that renders publication-quality,
colorblind-palette figures. All benchmark figures were generated with synthetic
smoke-test records excluded (`--skip-mock`).

### Multi-target benchmark

To characterize workflow behavior beyond the single-target case studies, each
protocol was executed over a panel of independent targets using the parameters
specified in the corresponding protocol sections above, with no per-target
tuning.

**Panels and sample sizes.** The RFpeptides protocol was run against MDM2, MCL1,
PD-L1 and GABARAP at 500 designs per target (2,000 total). The AfCycDesign
protocol was run against Bcl-xL, PCSK9, RbtA and XIAP at two binder lengths (14
and 16 residues) and 500 designs per arm (4,000 total). The HELM-GPT protocol was
run against KRAS-G12D, MDM2/p53 and PD-1/PD-L1, each sampling approximately
11,000 unique parseable macrocycles, from which the top 20 by Phase-1 composite
reward entered structural evaluation (60 total). Targets were selected to span
pocket geometries rather than to be shared across workflows; only MDM2 appears in
more than one panel, and in different roles (as a protein target for RFpeptides,
and as the MDM2/p53 interface for HELM-GPT). The benchmark consequently compares
workflow–target arms and does not license a direct ranking of protocols.

**Scoring basis.** Structural confidence is the common basis of comparison between
the two peptide-backbone workflows. For RFpeptides, designs were scored by
AfCycDesign re-prediction and counted as passing the structural criteria at
iPAE < 0.30 and pLDDT > 0.70, the same pair applied to AfCycDesign, so that the
two backbone workflows are held to one structural standard. The saved
RFpeptides production runs selected at iPAE < 0.20; that historical setting is
recorded in each run's `pipeline_config.json` and is unchanged, and the
threshold revision is a reanalysis of the saved designs rather than a re-run
(Supplementary Note 6.8). For AfCycDesign, designs were classified on Step-6
re-predicted values only; the design-time metrics are the optimizer's own
objective and are correspondingly optimistic, and the *Acceptable* tier
corresponds to pLDDT > 0.70 and iPAE < 0.30. Design-time and re-predicted metrics
are reported separately and were never pooled. For HELM-GPT, which operates in a
distinct metric space, no structural comparison to the other two workflows is
drawn; its arms are compared on predicted affinity, predicted permeability,
Boltz-2 ligand iPTM and Gnina CNN affinity.

**Interface energetics.** Rosetta interface metrics for all 2,000 RFpeptides
designs were recomputed in three independent replicates with a fixed seed (6,000
evaluations) using PyRosetta 2026.3 with the `beta_nov16` score function
(`beta_nov16_cart` for minimization), the protocol in
`configs/rosetta_interface_metrics.xml`, and `PeptideCyclizeMover` applied before
and after interface minimization. Values are reported as the replicate mean with
standard deviation. The ddG filter used `jump=1`, `repeats=5`, `repack=1`,
`relax_mover=min` and `extreme_value_removal=1`. Interface energies are reported
in Rosetta Energy Units (REU) and are not calibrated free energies.

**Sampling-yield projection.** For arms in which few or no designs clear the
acceptance gate, the required sampling depth was estimated by sweeping the
interface PAE cut-off from 0.70 to the gate while holding the remaining criteria
fixed, fitting a log-linear model to the measured tail, and extrapolating to the
gate. Measured and extrapolated regions are drawn as solid and dashed lines
respectively. These projections assume the measured tail continues to the gate
and are intended as order-of-magnitude guidance for compute allocation.

**Chain and target conventions.** RFpeptides Stage-2 complexes assign the peptide
to chain A and the target to chain B; AfCycDesign re-predictions reverse this.
Two RFpeptides arms (MCL1 and PD-L1) were scored by Rosetta and by AlphaFold
against targets of different extent (119 against 145 residues, and 59 against 117
residues, respectively), so their energetic and confidence metrics do not describe
the same complex; these arms are marked wherever a joint criterion is applied. Two
AfCycDesign targets were cropped for the campaign (PCSK9, 496 → 107 residues;
RbtA, 441 → 166), and every design in those arms was additionally re-predicted
against the intact protein to quantify the effect.

Also revise, in the existing Methods text:

- **[182]**, RFpeptides Stage-3 criteria: delete the `Cα-RMSD < 1.5 Å` clause (no
  per-candidate RMSD was ever computed; the only RMSD produced is pairwise
  between designs for Stage-5 clustering) and write the confidence threshold on
  the 0–1 scale used everywhere else: "deep-learning validation via AfCycDesign
  (iPAE < 0.30, pLDDT > 0.70)".
- **[185]**: "predicted ddG −40.8 kcal mol⁻¹" → "a Rosetta InterfaceAnalyzer
  interface energy of −40.8 REU". Never express REU as kcal mol⁻¹ without a
  calibration against measured affinities.
- **[180]**: "pLDDT > 70" → "pLDDT > 0.70", for consistency with [178] and all
  plotted axes.

---

## 4. Supplementary Information — new note

Append to `CycPepMCP-SI-v4.docx`, which currently ends at Note 5.

### Supplementary Note 6 | Multi-target benchmark

#### 6.1 Campaign definition

Each workflow was executed over an independent target panel with no per-target
tuning. Settings are those of the corresponding Methods protocol sections.
Per-design records, per-replicate interface energetics and the top-design
structure exports are distributed with the code.

**Supplementary Table 6.1 | Multi-target benchmark of the RFpeptides and
AfCycDesign workflows.** Medians over 500 designs per arm, best single design in
parentheses. Passing denotes the structural criteria only, iPAE < 0.30 and
pLDDT > 0.70 for both workflows (the AfCycDesign *Acceptable* tier).

| Workflow | Target (length) | pLDDT median (max) | iPAE median (min) | Passing designs |
|---|---|---|---|---|
| RFpeptides | MDM2 | 0.550 (0.918) | 0.353 (0.099) | 75/500 (15.0%) |
| | MCL1 | 0.469 (0.845) | 0.463 (0.169) | 3/500 (0.6%) |
| | PD-L1 | 0.383 (0.649) | 0.578 (0.336) | 0/500 (0%) |
| | GABARAP | 0.403 (0.872) | 0.536 (0.164) | 5/500 (1.0%) |
| AfCycDesign | RbtA (14) | 0.848 (0.911) | 0.261 (0.204) | 405/500 (81.0%) |
| | RbtA (16) | 0.834 (0.923) | 0.270 (0.195) | 375/500 (75.0%) |
| | Bcl-xL (14) | 0.514 (0.951) | 0.503 (0.200) | 60/500 (12.0%) |
| | Bcl-xL (16) | 0.476 (0.874) | 0.535 (0.266) | 6/500 (1.2%) |
| | XIAP (14) | 0.517 (0.880) | 0.473 (0.223) | 21/500 (4.2%) |
| | XIAP (16) | 0.511 (0.862) | 0.490 (0.228) | 6/500 (1.2%) |
| | PCSK9 (14) | 0.588 (0.713) | 0.474 (0.383) | 0/500 (0%) |
| | PCSK9 (16) | 0.634 (0.749) | 0.432 (0.329) | 0/500 (0%) |

No AfCycDesign arm reached the *Good* (pLDDT > 0.85, iPAE < 0.15) or *Excellent*
(pLDDT > 0.90, iPAE < 0.11) tier on re-predicted values. The 14-residue binder
outperformed the 16-residue binder on every AfCycDesign target that produced any
acceptable design, by factors of 3.5 to 10; with three such targets this is
suggestive rather than established, and length was not varied in the other two
workflows.

#### 6.2 Design-time optimism in AfCycDesign

Every AfCycDesign arm carries both the optimizer's own metrics and an independent
AF-multimer re-prediction of the same designs, which permits the optimism to be
quantified directly.

**Supplementary Table 6.2 | AfCycDesign design-time versus re-predicted
confidence.** Medians over 500 designs per arm. Runtime is median wall-clock per
design on one GPU, over the subset of records carrying timing (*n* = 258).

| Arm | Design pLDDT | Re-predicted pLDDT | Design iPAE | Re-predicted iPAE | Runtime (min) |
|---|---|---|---|---|---|
| Bcl-xL (14) | 0.783 | 0.514 | 0.176 | 0.503 | 7.0 |
| Bcl-xL (16) | 0.840 | 0.476 | 0.147 | 0.535 | 7.0 |
| PCSK9 (14) | 0.880 | 0.588 | 0.173 | 0.474 | 3.9 |
| PCSK9 (16) | 0.920 | 0.634 | 0.152 | 0.432 | 4.0 |
| RbtA (14) | 0.907 | 0.848 | 0.129 | 0.261 | 6.1 |
| RbtA (16) | 0.916 | 0.834 | 0.119 | 0.270 | 6.7 |
| XIAP (14) | 0.807 | 0.517 | 0.156 | 0.473 | 3.5 |
| XIAP (16) | 0.785 | 0.511 | 0.163 | 0.490 | 3.6 |

Re-predicted pLDDT and interface PAE are near-collinear within every target
(*r* = −0.92 to −0.99), so they constitute approximately one axis of information
rather than two independent criteria, and the two-term composite in Figure 5A
should be read accordingly.

#### 6.3 Target cropping control

Bcl-xL (175 residues) and XIAP (89 residues) were used intact. PCSK9 was cropped
from 496 to 107 residues and RbtA from 441 to 166. Re-predicting identical
peptides against both forms gives, for RbtA, pLDDT 0.558 → 0.379 and iPAE
0.477 → 0.744; and for PCSK9, pLDDT 0.585 → 0.319 and iPAE 0.469 → 0.762. Median
interface PAE over each full arm rises by 0.51–0.52 (RbtA) and 0.15–0.17 (PCSK9).
A hotspot ablation was also performed on PCSK9 and XIAP but with only two designs
per condition; it is reported as exploratory and no conclusion is drawn from it.

#### 6.4 RFpeptides interface energetics

**Supplementary Table 6.3 | Rosetta interface metrics for the RFpeptides panel.**
Medians over 500 designs per target. Physics criteria are ddG < −30 REU,
SAP < 35 and CMS > 300 Å².

| Target | ddG median (best) | Median ddG SD | SAP median | CMS median | Passing physics | Passing physics and structure |
|---|---|---|---|---|---|---|
| MDM2 | −21.53 (−41.67) | 0.81 | 22.03 | 268.55 | 16/500 | 3/500 |
| MCL1 | −22.61 (−47.06) | 0.53 | 22.20 | 281.21 | 83/500 | 0/500 |
| PD-L1 | −25.55 (−124.08) | 0.54 | 26.56 | 311.82 | 130/500 | 0/500 |
| GABARAP | −12.72 (−35.86) | 0.94 | 16.26 | 194.09 | 2/500 | 1/500 |

The PD-L1 best value of −124.08 REU is reproducible across seeds but implausible
for a 12-residue macrocycle and is accompanied by an unremarkable contact
surface; it is treated as a minimization artifact and excluded from
interpretation. Within-target correlations are *r* = −0.25 to −0.77 between ddG
and contact molecular surface, and *r* = +0.05 to +0.09 between ddG and interface
PAE, so the physics and structural gates are close to orthogonal.

#### 6.5 HELM-GPT three-target campaign

**Supplementary Table 6.4 | HELM-GPT three-target campaign.** Phase-1 counts are
over all unique parseable macrocycles; all other values are over the 20
candidates per target that entered structural evaluation. Predicted K_d is
reported in nM, the unit of the HELM-GPT affinity predictors' training label.

| | KRAS-G12D | MDM2/p53 | PD-1/PD-L1 |
|---|---|---|---|
| Unique valid HELM | 11,049 | 10,941 | 10,684 |
| Pass, permeability > −6 | 6,698 | 9,432 | 9,980 |
| Pass, K_d < 10 µM | 11,049 | 10,856 | 10,684 |
| Pass, both gates jointly | 6,698 | 9,381 | 9,980 |
| K_d, best / median (nM) | 2.53 / 4.59 | 2.88 / 4.35 | 22.12 / 45.73 |
| Permeability, median (log cm s⁻¹) | −5.55 | −4.65 | −4.67 |
| Heavy atoms, range | 57–98 | 81–90 | 77–90 |
| Boltz-2 affinity, median | −0.203 | −0.534 | −0.574 |
| Boltz-2 binary probability, median | 0.41 | 0.54 | 0.61 |
| Boltz-2 ligand iPTM, median | 0.78 | 0.84 | 0.85 |
| AlphaFold3 iPTM, median (number ≥ 0.60) | 0.58 (9/20) | 0.70 (20/20) | 0.80 (20/20) |
| Gnina CNN, median pK_d (number > 6.0) | 7.41 (19/20) | 7.63 (20/20) | 7.46 (20/20) |
| Gnina Vina, median / best (kcal mol⁻¹) | −5.97 / −8.55 | −6.36 / −9.61 | −5.52 / −6.71 |
| Best composite | 0.726 | 0.635 | 0.689 |

Six caveats qualify this table.

1. **The affinity gate did not bind.** The predictors emit log₁₀(K_d/nM), so
   the workflow's 10 µM threshold is a cut at 10,000 on that scale, which is
   what the campaign applied (`phase1_summary.json` records `kd_nm_max`
   10000.0). Reinforcement learning drove essentially the whole population
   below it — the weakest arm, PD-1/PD-L1, has a best of 22.12 nM and a median
   of 45.73 nM — so permeability is the only Phase-1 filter that removes
   anything, and the affinity figures record how far each reward model was
   driven rather than a pressure that was exercised. The configuration has
   since been edited to `kd_pass_log_threshold: 1.0` under a comment reading
   the column as micromolar; on the nanomolar scale that is a 10 nM gate, and
   a re-run would not reproduce these counts.
2. **Boltz-2 is extrapolating.** Its affinity head was trained on ligands of up to
   56 heavy atoms, whereas every candidate here exceeds that, so its values are
   directional rather than calibrated.
3. **AlphaFold3 fell back.** It could not construct an RDKit reference conformer
   for these macrocycles, so its iPTM is a useful orthogonal check but not a clean
   ligand prediction. Phase-3 routing prefers the Boltz-2 ligand iPTM where both
   exist; the two are effectively uncorrelated within target (*r* = −0.23 to
   +0.45) with Boltz-2 higher on 50 of 60 complexes (median offset +0.12), so the
   composite reads the more optimistic of the two throughout. Both are reported
   per candidate.
4. **Permeability is not an independent assessment.** It is a prediction from the
   same scorer that shaped the reinforcement-learning reward, so it measures
   consistency with the objective.
5. **PD-1/PD-L1 structural confidence is not confirmation.** It presented the
   highest median ligand iPTM of the three arms despite the weakest affinity
   distribution, and its reward model showed top-decile enrichment of only 0.33.
   Its reward model is also the campaign's weakest-supported: 186 curated
   activities in all (130 training), pooling 173 IC₅₀, 9 K_d and 4 EC₅₀ values,
   and drawn entirely from PD-L1 ligands rather than from the PD-1/PD-L1
   interface.
6. **The Phase-3 composite ranks the Boltz-2 affinity term in the wrong
   direction.** `affinity_pred_value` is log₁₀(IC₅₀/µM), where lower is
   stronger, but `postprocess_phase3.py` normalizes it as higher-is-better at
   weight 0.15. Reversing that term alone, with every other saved term
   unchanged, moves the top-ranked candidate in all three arms (from Phase-1
   rank 4 to 1 for KRAS-G12D, 6 to 17 for MDM2/p53 and 16 to 5 for PD-1/PD-L1;
   mean |Δrank| 3.1–5.7 of 20). The Phase-1 selection is unaffected, since the
   Boltz-2 term enters only at Phase 3. The composite rankings, the
   representative structures exported from them and Extended Data Fig. 7f
   should be regenerated once the direction is corrected.

#### 6.6 Synthetic Stage-4 metric episode

The interface energetics in §6.4 supersede an earlier set of Stage-4 values. On
the compute nodes used for the campaign, PyRosetta failed to load and the
interface-metrics tool fell back silently to a synthetic metric generator,
returning a success code. The substitution was therefore not surfaced at run
time, and the synthetic values are identifiable in retrospect: they are uniform
on [−60, −10] REU and uncorrelated with the recomputed energies (*r* = −0.008;
Extended Data Fig. 6). The correction is not a constant offset and changes the
ordering of the panel — the number of GABARAP designs passing the physics
criteria falls from 111 to 2 while PD-L1 rises from 94 to 130 — so the original
counts also ranked the four targets incorrectly. Of the three MDM2 Stage-5
cluster representatives selected on the synthetic values, all three fall in the
lower half of their own arm by recomputed interface energy, and the design that
is in fact best by recomputed energy was never selected.

The affected values influenced only Stage-4 filtering and the downstream
composite ranking; Stages 1–3 were unaffected and were carried through unchanged,
and all 2,000 designs have since been recomputed. Three corrections were made to
the tool: the fallback now aborts rather than emitting synthetic data; the
contact-surface filter follows the declared peptide chain rather than assuming
the peptide is the first chain in the file; and the random seed is fixed with
replicate variance reported. We report the episode in full because it bears on a
general property of agentic frameworks: an agent that routes on tool exit codes
will propagate a silent fallback without surfacing it, so scientific tools
invoked by agents should fail loudly rather than degrade.

#### 6.7 Provenance

RFdiffusion was run with `seed=None` in the RFpeptides campaign, so backbone
generation is not seed-reproducible and per-candidate seeds cannot be recovered
retroactively; an explicit seed is set in the current code. Structure exports for
the best design of each arm, with their targets and a per-file inventory, are
distributed with the code; chain assignments differ between the Rosetta and
re-predicted complexes as described in Methods.

#### 6.8 RFpeptides structural-threshold revision

The analysis reported here applies iPAE < 0.30 and pLDDT > 0.70 to RFpeptides,
the same structural criteria used for AfCycDesign, so that the two
backbone-design workflows are compared on one standard. The saved production
runs selected at iPAE < 0.20 with ddG < −30 REU, SAP < 35 and CMS > 300 Å², as
recorded in each run's `pipeline_config.json`; those runs, their Stage-5
selections and their clustering records are unchanged. All 2,000 saved designs
were rescored from the recomputed PyRosetta replicate means. No design was
regenerated.

**Supplementary Table 6.5 | Effect of the structural-threshold revision.**
Structural passes require both criteria; joint passes additionally require the
three physics criteria, which are identical under both settings.

| Target | Structural passes, iPAE < 0.20 | Structural passes, iPAE < 0.30 | Joint passes |
|---|---|---|---|
| MDM2 | 26/500 (5.2%) | 75/500 (15.0%) | 1 → 3 |
| MCL1 | 1/500 (0.2%) | 3/500 (0.6%) | 0 → 0 |
| PD-L1 | 0/500 (0%) | 0/500 (0%) | 0 → 0 |
| GABARAP | 1/500 (0.2%) | 5/500 (1.0%) | 1 → 1 |
| Total | 28/2,000 (1.40%) | 83/2,000 (4.15%) | 2 → 4 |

The two newly joint-passing MDM2 designs are `epitope_155` (iPAE 0.260,
pLDDT 0.702, ddG −30.80 ± 1.68 REU) and `epitope_424` (iPAE 0.262, pLDDT 0.702,
ddG −35.24 ± 0.18 REU). Both sit immediately above the pLDDT cut-off, and
`epitope_424` clears contact molecular surface by 1.4 Å² and aggregation
propensity by 1.1, each within one replicate standard deviation, so its wide
interface-energy margin should not be read as overall robustness. The
previously passing MDM2 `epitope_187` and GABARAP `epitope_357` remain
acceptable, and the exported representative structure of each arm is unchanged.

Relaxing interface PAE therefore raises structural yield without bringing the
structural and physics filters into agreement. It also removes interface PAE
from the acceptance altogether on this panel: every design with pLDDT > 0.70
has iPAE below 0.282, so the structural pass is decided by pLDDT alone, and the
two criteria should not be presented as independent evidence. The central
configuration additionally carries per-target thresholds taken from the
RFpeptides paper (GABARAP iPAE < 0.13, PD-L1 and RbtA < 0.40, MDM2
ddG < −50 REU); those were not applied by the production runs and are not
applied here, and under them no design in the panel passes jointly.

---

## 5. Extended Data figure captions

> **Extended Data Fig. 5 | AfCycDesign multi-target campaign.**
> Four targets × two binder lengths × 500 designs (*n* = 4,000). **a**, **b**,
> Re-predicted pLDDT and interface PAE for all 1,000 designs per target, shown as
> violin, interquartile bar and per-design jitter, with the open circle and
> printed value giving the median. No acceptance line is drawn: the usable
> threshold is target-dependent, and a single shared gate would misrepresent the
> comparison. Asterisks mark the two arms run against cropped targets, which are
> not on the same footing as the other two. **c**, Median interface PAE for the
> same designs re-predicted against the cropped target used during the campaign
> and against the intact protein. Cropping lowers median interface PAE by
> 0.15–0.17 for PCSK9 (107 of 496 residues retained) and by 0.51–0.52 for RbtA
> (166 of 441), so the apparent advantage of these arms in **a** and **b** is
> substantially an artifact of target size. **d**, Best design per arm by the
> composite score 0.50·pLDDT + 0.50·(1 − iPAE) on re-predicted values.
> Design-time versus re-predicted confidence, the iPTM and composite
> distributions, and the sampling-yield projection are provided as separate
> panels with the source data.

> **Extended Data Fig. 6 | RFpeptides multi-target evaluation.**
> Four targets × 500 designs (*n* = 2,000). **a**–**f**, Distributions of
> recomputed interface energy (ddG), recomputed aggregation propensity (SAP),
> recomputed contact molecular surface (CMS), re-predicted interface PAE,
> re-predicted pLDDT and the five-term Stage-5 composite score, shown as violin,
> interquartile bar and per-design jitter, with the open circle and printed value
> giving the median. Interface energy is reported in Rosetta Energy Units and is
> not a calibrated free energy. Designs falling outside the plotted range are not
> drawn; 19 designs lie outside the ddG axis and one outside the CMS axis,
> the former including PD-L1's extreme value of
> −124.08 REU, which is reproducible across seeds but implausible for a
> 12-residue macrocycle and is treated as a minimization artifact. Medians and
> interquartile ranges are computed over the whole arm, including designs outside
> the plotted range. **g**, Designs clearing both the physics and the structural
> criteria as the pLDDT cut-off is swept toward the gate at 0.70, with the
> physics criteria held fixed; solid lines are measured, dashed lines are
> log-linear extrapolations, and the legend gives the sampling depth each arm's
> tail implies for 10 jointly passing designs. pLDDT rather than interface PAE
> is swept because every design with pLDDT > 0.70 already clears iPAE < 0.30
> (highest such value 0.282), so interface PAE excludes no design at the gate
> and the curve's value there is the joint acceptance count. Asterisks mark the
> two arms whose Rosetta and AlphaFold stages did not see the same target, so
> that their joint curve combines metrics from two different complexes.
> **h**, Highest-composite design of each target on the recomputed metrics, with
> the criteria it clears. The composite ranks within an arm and has no gate of
> its own, so the design at the top of an arm need not be one that clears both
> sets of criteria: four designs do so across the whole panel, three against
> MDM2 and one against GABARAP.

> **Extended Data Fig. 7 | HELM-GPT three-target permeability campaign.**
> Approximately 11,000 unique parseable macrocycles per target, of which the top
> 20 per target advanced to structural evaluation (*n* = 60). **a**–**d**,
> Distributions of predicted K_d, predicted permeability, Boltz-2 ligand iPTM and
> Gnina CNN affinity over the 20 candidates of each arm, shown as violin,
> interquartile bar and per-candidate jitter, with the open circle and printed
> value giving the median. These 20 were already selected on the Phase-1
> composite, so each spread is a truncated one. **e**, Attrition from generation
> to structural evaluation at the workflow's stated thresholds (K_d < 10 µM,
> permeability > −6.0), recomputed from the Phase-1 population and reproducing
> the counts the run recorded. The affinity row sits close to the parsed row in
> every arm because reinforcement learning drove almost the whole population
> below 10 µM; the permeability term is the only Phase-1 filter that binds, and
> the two gates jointly retain 6,698, 9,381 and 9,980 macrocycles
> (Supplementary Table 6.4).
> **f**, Highest-composite candidate of each target, with the number of the four
> quality gates it clears. AlphaFold3 iPTM is reported per candidate; Phase-3
> routing prefers the Boltz-2 ligand iPTM wherever both exist, and the two are
> effectively uncorrelated within target. The composite that selects this
> candidate ranks the Boltz-2 affinity term in the wrong direction
> (Supplementary Note 6.5, caveat 6), which changes the top-ranked candidate in
> every arm; this panel is drawn on the composite as the campaign computed it.
