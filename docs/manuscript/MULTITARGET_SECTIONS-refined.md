# Multi-target evaluation — refined manuscript text

Drafted against `CycPepMCP_v6.docx` (paragraph numbers in brackets refer to that
file) and `CycPepMCP-SI-v4.docx`. Figures referenced:

| Manuscript label | File |
|---|---|
| Figure 5 | `results/figures/figure5_benchmark-01.png` |
| Extended Data Fig. 5 | `results/figures/afcycdesign_benchmark_summary.pdf` |
| Extended Data Fig. 6 | `results/figures/rfpeptides_benchmark_figure.pdf` |
| Extended Data Fig. 7 | `results/figures/helmgpt_benchmark_figure.pdf` |

Campaign values were initially summarized on 2026-11-09. The HELM-GPT unit and
threshold interpretation was corrected on 2026-11-10 after inspection of the
actual model-training recipe and production records: its reward predictors emit
log₁₀(K_d/nM), not log₁₀(K_d/µM). The applied 10,000 nM gate equals the stated
10 µM gate. The existing HELM-GPT figure script's µM interpretation and stricter
funnel must therefore be corrected before submission. A separate Phase-3 error
rewards increasing Boltz affinity values, although lower values indicate stronger
predicted binding; original composite rankings require recalculation. See
`HELMGPT_EXECUTION_AUDIT.md` for verified gates, counts and provenance.

---

## 1. Results — new section

Insert as a new Heading 2 after [158] (end of the HELM-GPT case study) and
before the Discussion [159].

### Multi-target evaluation across targets and workflows

We have demonstrated end-to-end execution of individual workflows on single targets. To assess workflow behavior across targets, we evaluated three protocols on separate target panels (Figure 5). Each campaign proceeded without user intervention after the initial natural-language instruction.

The AfCycDesign workflow was evaluated against Bcl-xL, PCSK9, RbtA and XIAP at binder lengths of 14 and 16 residues, with 500 designs per target–length combination (Figure 5A). Acceptance rates, defined by re-predicted pLDDT > 0.70 and iPAE < 0.30, ranged from 81.0% for 14-residue RbtA binders to 0% for PCSK9 at both lengths. The 14-residue arms yielded higher acceptance rates than the 16-residue arms for all three targets with acceptable designs, although the magnitude of this difference varied by target. Target identity was associated with substantial variation in acceptance, and none of the 1,000 PCSK9 designs passed both thresholds. Across all eight arms, median design-time pLDDT exceeded re-predicted values by 0.06–0.36, whereas median design-time iPAE was lower by 0.13–0.39. These differences support independent re-prediction for evaluating designs because optimization can produce confidence estimates that are optimistic relative to subsequent assessment. Target truncation also affected the results: restoring intact PCSK9 and RbtA increased median iPAE by 0.15–0.17 and 0.51–0.52, respectively (Extended Data Fig. 5). Thus, cropping lowered iPAE and increased apparent interface confidence, which should be checked against the intact target. These findings support using AfCycDesign for structure-guided optimization around defined binding regions, followed by independent evaluation in the full target context.

RFpeptides generated 500 designs each for MDM2, MCL1, PD-L1 and GABARAP (Figure 5B). Using iPAE < 0.30 and pLDDT > 0.70 as the acceptable structural criteria, 75 MDM2 designs (15.0%), three MCL1 designs (0.6%) and five GABARAP designs (1.0%) passed, whereas no PD-L1 design passed. Recomputed interface energy correlated with contact molecular surface but showed little linear association with interface PAE. PD-L1 produced the most physics-passing designs (130/500), yet none met the structural criteria. Four designs passed both structural and physics criteria: three for MDM2 and one for GABARAP (Extended Data Fig. 6). Three cleared the energy threshold by less than twice their replicate standard deviation; one MDM2 design had a larger margin. The observed joint yields correspond to approximately 1,700 and 5,000 attempts for 10 passing designs for MDM2 and GABARAP, respectively, assuming unchanged sampling efficiency; extrapolating the measured tails of MCL1 and PD-L1, which reach no joint pass, gives of order 7.4 × 10⁴ and 3.7 × 10⁴. Only pLDDT binds among the structural criteria at these thresholds: the highest interface PAE among the 83 designs with pLDDT > 0.70 is 0.282, so iPAE < 0.30 excludes none of them. Different target extents in their scoring stages further limit joint interpretation. RFpeptides supports canonical-amino-acid backbone exploration followed by complementary structural and energetic selection.

HELM-GPT sampled approximately 11,000 macrocycles each for KRAS-G12D, MDM2/p53 and PD-1/PD-L1 (Figure 5C). Reinforcement learning used an equally weighted sum of transformed predicted affinity and permeability, followed by selection at predicted K_d < 10 µM and permeability > −6.0 log cm s⁻¹. These gates retained 6,698, 9,381 and 9,980 macrocycles, respectively; the top 20 per target advanced to structural evaluation. Among advanced candidates, median predicted K_d values were 4.59, 4.35 and 45.73 nM. PD-1/PD-L1 yielded no candidates under a stricter 10 nM gate, although all 20 selected candidates met the applied 10 µM gate. It nevertheless had the highest median Boltz-2 iPTM (0.85), illustrating that favorable structural confidence does not imply the strongest affinity predictions across targets. Boltz outputs were verified against all 60 raw prediction records. However, the Phase-3 composite treated higher Boltz affinity values as better, reversing the documented direction; composite rankings require correction before interpretation. HELM-GPT supports exploration of noncanonical chemistry with joint affinity and permeability objectives, but its predictions require validation beyond the reward models.

Across workflows, acceptance depended strongly on the target, and favorable optimization scores did not ensure agreement with subsequent assessments. Sampling-yield extrapolations suggested differences exceeding two orders of magnitude in the effort required to reach acceptance gates, subject to assumptions about the fitted tails. The panels and composite scores differ across workflows, so these results support workflow selection by design objective rather than a performance ranking. They also expose the need for explicit tool validation: RFpeptides energetics were recomputed after discovery of a silent synthetic fallback (Supplementary Note 6.6). Together, the campaigns demonstrate automated execution and informative failure analysis across targets; experimental binding, permeability and functional activity remain to be established.

---

## 2. Figure 5 caption

> **Figure 5 | Multi-target evaluation of the three CycPepMCP workflows.**
> Each row is one workflow run over its own target panel under fixed settings;
> comparisons are restricted to each workflow because the target panels differ
> and the composite scores in the right-hand column are three distinct formulas over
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
> middle, Boltz-2 iPTM; right, the Phase-3 composite score. These 20 per
> target were already selected on the Phase-1 reward, so each distribution is a
> truncated one.
> Acceptance thresholds are omitted because the displayed metrics do not capture
> all workflow-specific acceptance criteria.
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
includes a standalone visualization pipeline using a colorblind-accessible
palette. All benchmark figures were generated with synthetic
smoke-test records excluded (`--skip-mock`).

### Multi-target evaluation

To characterize workflow behavior beyond the single-target case studies, each protocol was evaluated on a separate panel of targets using fixed workflow settings without per-target tuning. Because the target panels and scoring schemes differed, the benchmark compares workflow–target combinations and does not support a direct ranking of protocols.

The AfCycDesign protocol was evaluated against RbtA, XIAP, Bcl-xL and PCSK9 at binder lengths of 14 and 16 residues, with 500 designs per target–length combination (4,000 designs total). Structural acceptance was assessed using Step-6 re-predicted values, with the acceptable tier defined as pLDDT > 0.70 and iPAE < 0.30. Design-time and re-predicted metrics were analyzed separately and were not pooled. PCSK9 and RbtA were cropped from 496 to 107 residues and from 441 to 166 residues, respectively. Every design generated against these cropped targets was additionally re-predicted against the intact protein to assess the effect of target representation.

The RFpeptides protocol was evaluated against GABARAP, MDM2, MCL1 and PD-L1, with 500 designs per target (2,000 designs total). Structural confidence was assessed by AfCycDesign re-prediction. For the revised benchmark analysis, acceptable designs were defined as those with iPAE < 0.30 and pLDDT > 0.70; these criteria were applied retrospectively to all 2,000 saved designs. Joint acceptance additionally required recomputed mean interface energy (ddG) < −30 REU, spatial aggregation propensity (SAP) < 35 and contact molecular surface (CMS) > 300 Å². Structural acceptance counts were 5, 75, 3 and 0 for GABARAP, MDM2, MCL1 and PD-L1, respectively; one GABARAP design and three MDM2 designs also passed the physics criteria. These revised assessments are distinct from the original Stage-5 selection, which used iPAE < 0.20 and the original Stage-4 physics flags, without an explicit pLDDT filter. Pairwise clustering used a configured RMSD cutoff of 2.0 Å: the original MDM2 run assigned six selected candidates to three clusters, whereas no candidates entered clustering for the other targets. Because the original Stage-4 values were subsequently identified as synthetic and replaced by recomputed interface metrics, these historical cluster assignments do not represent selection under the revised acceptance criteria. No design-versus-reprediction RMSD acceptance gate was applied, and clustering was not rerun as part of the revised analysis.

Rosetta interface metrics were recomputed for all 2,000 RFpeptides designs in three replicate calculations using explicit random seeds (6,000 evaluations). Calculations used PyRosetta 2026.3, the beta_nov16 score function, beta_nov16_cart for minimization and the protocol in configs/rosetta_interface_metrics.xml, with PeptideCyclizeMover applied before and after interface minimization. The ddG filter used jump=1, repeats=5, repack=1, relax_mover=min and extreme_value_removal=1. Metrics are reported as replicate means with standard deviations. Interface energies are expressed in Rosetta Energy Units (REU), rather than calibrated binding free energies. For MCL1 and PD-L1, Rosetta and structural re-prediction used different target extents (119 versus 145 residues and 59 versus 117 residues, respectively); joint assessments for these targets were therefore interpreted with this limitation.

The HELM-GPT protocol was evaluated against PD-1/PD-L1, KRAS-G12D and MDM2/p53, generating approximately 11,000 unique, parseable macrocycles per target. Candidates satisfying predicted K_d < 10 µM and permeability > −6.0 log cm s⁻¹ were ranked by Phase-1 composite reward, and the top 20 per target advanced to structural evaluation (60 total). Reward-model affinity outputs were interpreted as log₁₀(K_d/nM). Targets were assessed using predicted affinity, permeability, Boltz-2 iPTM and Gnina CNN affinity. Structural confidence was not directly compared with the other workflows because HELM-GPT incorporates noncanonical amino acids outside the AfCycDesign evaluation used here.

Sampling requirements were assessed separately for the two backbone-design workflows. For AfCycDesign, iPAE cutoffs were swept from 0.70 to 0.20 to estimate the sampling depth required for 10 designs below this confidence threshold, independently of the acceptable-tier definition. For RFpeptides, pLDDT cutoffs were swept from 0.30 to 0.70 while holding the physics criteria fixed. At pLDDT > 0.70, every design also satisfied iPAE < 0.30, so the endpoint equaled the joint acceptance count. Where passing designs were observed, sampling depth for 10 passes was estimated as 10 divided by the observed passing fraction. Otherwise, a log-linear model was fitted to the four tightest cutoffs with nonzero counts and extrapolated to the endpoint, anchored at the last measured count. Solid and dashed lines denote measured and extrapolated regions, respectively. These extrapolations assume continuation of the measured tail and provide order-of-magnitude guidance for design-budget allocation, rather than validated predictions of future yield.

Also revise, in the existing Methods text:

- **[182]**, RFpeptides Stage-3 criteria: delete the `Cα-RMSD < 1.5 Å` clause (no
  design-versus-reprediction RMSD was computed). Describe the case study as
  “AfCycDesign re-prediction, with iPAE < 0.30 used alongside physics filters
  for selection; pLDDT was reported.” The pipeline did not explicitly enforce
  pLDDT > 0.70 in its clustering selection. The original MCL1 case study used
  a 1.5 Å pairwise clustering cutoff, with four candidates assigned to three
  groups; this is distinct from a reprediction-fidelity gate.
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
AfCycDesign workflows.** Medians over 500 designs per arm, with the maximum
pLDDT and minimum iPAE in parentheses; these extrema need not describe the same
design. Parenthetical target lengths denote binder length in residues. Passing denotes the structural criteria only (RFpeptides,
iPAE < 0.30 and pLDDT > 0.70; AfCycDesign *Acceptable*, iPAE < 0.30 and
pLDDT > 0.70).

| Workflow | Target (binder length) | pLDDT median (max) | iPAE median (min) | Passing designs |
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

No AfCycDesign design reached the *Good* (pLDDT > 0.85, iPAE < 0.15) or *Excellent*
(pLDDT > 0.90, iPAE < 0.11) tier on re-predicted values. The 14-residue arms had higher acceptance rates than the 16-residue arms for
all three targets yielding acceptable designs: 81.0% versus 75.0% for RbtA,
12.0% versus 1.2% for Bcl-xL, and 4.2% versus 1.2% for XIAP. This pattern is
limited to three targets and does not establish a general binder-length effect.
Binder length was not varied in the other two workflows.

#### 6.2 Design-time optimism in AfCycDesign

Each AfCycDesign arm includes design-time metrics and independent AF-multimer
re-predictions for the same designs, allowing their confidence estimates to be
compared directly.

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

Re-predicted pLDDT and interface PAE are strongly anticorrelated within every target
(*r* = −0.92 to −0.99), indicating substantial redundancy between the two terms of the composite
score in Figure 5A.

#### 6.3 Target cropping control

Bcl-xL (175 residues) and XIAP (89 residues) were used intact. PCSK9 was cropped
from 496 to 107 residues and RbtA from 441 to 166. Re-predicting the same
peptides against intact targets increased median interface PAE over each full
arm by 0.51–0.52 for RbtA and 0.15–0.17 for PCSK9.
A hotspot ablation was also performed on PCSK9 and XIAP but with only two designs
per condition; it is reported as exploratory and no conclusion is drawn from it.

#### 6.4 RFpeptides interface energetics

**Supplementary Table 6.3 | Rosetta interface metrics for the RFpeptides panel.**
Medians over 500 designs per target. Physics criteria are ddG < −30 REU,
SAP < 35 and CMS > 300 Å². Joint acceptance additionally requires
iPAE < 0.30 and pLDDT > 0.70; no RMSD acceptance gate is applied.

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
PAE, indicating little linear association between interface energy and interface
PAE. This does not establish statistical independence of the acceptance gates.

#### 6.5 HELM-GPT three-target campaign

**Supplementary Table 6.4 | HELM-GPT three-target campaign.** Phase-1 counts are
over all unique parseable macrocycles; other values summarize the 20 advanced
candidates per target. HELM-GPT reward-model K_d values are in nM. Boltz affinity
values use a separate log₁₀(IC₅₀/µM) scale, with lower values indicating stronger
predicted binding.

| | KRAS-G12D | MDM2/p53 | PD-1/PD-L1 |
|---|---|---|---|
| Unique valid HELM | 11,049 | 10,941 | 10,684 |
| Pass, permeability > −6 | 6,698 | 9,432 | 9,980 |
| Pass, applied K_d < 10 µM (10,000 nM) | 11,049 | 10,856 | 10,684 |
| Pass, both applied gates jointly | 6,698 | 9,381 | 9,980 |
| Pass, stricter K_d < 10 nM | 3,325 | 1,471 | 0 |
| Pass, permeability and stricter K_d jointly | 1,991 | 1,354 | 0 |
| K_d, best / median (nM) | 2.53 / 4.59 | 2.88 / 4.35 | 22.12 / 45.73 |
| Permeability, median (log cm s⁻¹) | −5.55 | −4.65 | −4.67 |
| Heavy atoms, range | 57–98 | 81–90 | 77–90 |
| Boltz-2 affinity, median log₁₀(IC₅₀/µM) | −0.203 | −0.534 | −0.574 |
| Boltz-2 binary probability, median (number ≥ 0.50) | 0.41 (6/20) | 0.54 (12/20) | 0.61 (20/20) |
| Boltz-2 iPTM, median (number ≥ 0.70) | 0.78 (15/20) | 0.84 (19/20) | 0.85 (19/20) |
| AlphaFold3 iPTM, median (number ≥ 0.60) | 0.58 (9/20) | 0.70 (20/20) | 0.80 (20/20) |
| Gnina CNN, median pK_d (number > 6.0) | 7.41 (19/20) | 7.63 (20/20) | 7.46 (20/20) |
| Gnina Vina, median / best (kcal mol⁻¹) | −5.97 / −8.55 | −6.36 / −9.61 | −5.52 / −6.71 |

The original best-composite values are omitted because the affinity term was
scored in the wrong direction. Six points qualify interpretation.

1. **RL reward shaping and post-generation gates differ.** All targets used
   500 RL steps, batch size 24 and REINVENT loss, with the contrastive-preference
   term disabled. The reward summed a reverse-sigmoid affinity term (parameters
   0, 2; midpoint 10 nM) and a sigmoid permeability term (parameters −8, −4;
   midpoint −6). These were continuous rewards, not hard gates. Post-generation
   selection used raw affinity log score < 4 (K_d < 10,000 nM = 10 µM) and
   permeability > −6, then selected the top 20 by reward. All 60 advanced
   candidates satisfied both applied gates. The stricter raw-score < 1 gate
   corresponds to 10 nM and yields no PD-1/PD-L1 candidates; it was not the
   campaign's applied gate.
2. **Boltz values were collected without a hard acceptance filter.** Its iPTM,
   binary binding probability and affinity were incorporated into ranking.
   Configured assessment thresholds include iPTM ≥ 0.70 and binary probability
   ≥ 0.50, but the campaign retained all 20 candidates per target through
   Phase 3. The configured affinity minimum of 0.0 also uses the wrong direction
   for the native Boltz scale; any intended affinity gate requires a documented
   maximum and unit convention.
3. **The original composite reverses Boltz affinity.** The native value is
   log₁₀(IC₅₀/µM), with lower values indicating stronger predicted binding.
   Phase 3 normalized it as higher-is-better with weight 0.15. Reversing this
   term alone changes the highest-ranked candidate in every target panel.
   Boltz predictions need not be rerun for this scoring correction, but ranking
   tables, selected structures and composite panels must be regenerated.
4. **Boltz affinity is outside the recommended ligand-size range.** All advanced
   candidates have 57–98 heavy atoms, exceeding the documented 56-atom training
   size limit. These affinity estimates should not be treated as calibrated
   macrocycle measurements. HELM-GPT K_d and Boltz affinity are distinct
   predictor outputs and are not interchangeable.
5. **Structural predictor provenance matters.** The saved `conf_iptm` column
   comes from Boltz's `iptm` field. Phase 3 uses that track whenever available,
   rather than choosing the maximum of Boltz and AlphaFold3 per candidate.
   AlphaFold3 used a fallback representation after reference-conformer failure;
   its predictions require interpretation in that context.
6. **Reward consistency is not independent validation.** Permeability and
   reward-model affinity are the same predictors used during RL. PD-1/PD-L1
   has weaker reward-model affinities than the other two panels despite higher
   median Boltz iPTM, and its reward model has top-decile enrichment of 0.33.
   These assessments require experimental validation.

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
the peptide is the first chain in the file; and explicit random seeds are used with
replicate variability reported. We report the episode in full because it bears on a
general property of agentic frameworks: an agent that routes on tool exit codes
can propagate synthetic outputs without detecting the substitution. Scientific
tools should therefore return an explicit failure when the requested calculation
cannot be performed.

#### 6.7 Provenance

RFdiffusion was run with `seed=None` in the RFpeptides campaign, so backbone
generation is not seed-reproducible and per-candidate seeds cannot be recovered
retroactively; an explicit seed is set in the current code. Structure exports for
the best design of each arm, with their targets and a per-file inventory, are
distributed with the code; chain assignments differ between the Rosetta and
re-predicted complexes as described in Methods.

---

## 5. Extended Data figure captions

> **Extended Data Fig. 5 | AfCycDesign multi-target campaign.**
> Four targets × two binder lengths × 500 designs (*n* = 4,000). **a**, **b**,
> Re-predicted pLDDT and interface PAE for all 1,000 designs per target, shown as
> violin, interquartile bar and per-design jitter, with the open circle and
> printed value giving the median. Acceptance thresholds are omitted; structural
> tier definitions and passing counts are given in Supplementary Table 6.1. Asterisks mark the two arms run against cropped targets, which are
> not on the same footing as the other two. **c**, Median interface PAE for the
> same designs re-predicted against the cropped target used during the campaign
> and against the intact protein. Cropping lowers median interface PAE by
> 0.15–0.17 for PCSK9 (107 of 496 residues retained) and by 0.51–0.52 for RbtA
> (166 of 441), so the apparent advantage of these arms in **a** and **b** is
> sensitive to target cropping. **d**, Best design per arm by the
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
> criteria as the pLDDT cutoff is swept from 0.30 to the gate at 0.70 while
> holding ddG < −30 REU, SAP < 35 and CMS > 300 Å² fixed. pLDDT rather than
> interface PAE is swept because every design with pLDDT > 0.70 already clears
> iPAE < 0.30 (highest such value 0.282), so interface PAE excludes no design
> at the gate. Solid curves show measured counts and dashed curves log-linear
> extrapolations of the measured tail; the legend gives the sampling depth each
> arm implies for 10 joint passes (1,667 attempts for MDM2 and 5,000 for
> GABARAP, measured; approximately 74,068 for MCL1 and 37,403 for PD-L1,
> extrapolated). Asterisks mark the two arms whose Rosetta and AlphaFold stages
> used different target extents. **h**, Highest-composite design of each target
> on the recomputed metrics, with the criteria it clears. Across the panel,
> four designs clear both sets of criteria: three for MDM2 and one for GABARAP.


> **Extended Data Fig. 7 | HELM-GPT three-target permeability campaign.**
> Approximately 11,000 unique parseable macrocycles per target, of which the top
> 20 per target advanced to structural evaluation (*n* = 60). **a**–**d**,
> Distributions of predicted K_d, predicted permeability, Boltz-2 iPTM and
> Gnina CNN affinity over the 20 candidates of each arm, shown as violin,
> interquartile bar and per-candidate jitter, with the open circle and printed
> value giving the median. These 20 were already selected on the Phase-1
> composite, so each spread is a truncated one. **e**, Attrition using the
> applied gates of K_d < 10,000 nM (10 µM) and permeability > −6.0: the
> affinity gate retains 11,049, 10,856 and 10,684 macrocycles, and both gates
> jointly retain 6,698, 9,381 and 9,980. A separate stricter 10 nM analysis
> retains 1,991, 1,354 and zero candidates jointly with permeability and must
> be labeled as a sensitivity analysis rather than the executed selection.
> **f**, Representative candidates after correction of the Boltz-affinity
> direction in composite ranking. This panel and the composite panels require
> regeneration before use. AlphaFold3 iPTM is reported separately; Phase-3
> routing uses Boltz iPTM wherever that track is available.


---

## 6. Discussion — additional paragraph

Insert into the existing Discussion after the paragraph interpreting the three
single-target case studies, before the broader limitations and future directions.

The multi-target evaluation clarifies the distinction between reliable workflow execution and successful molecular design. CycPepMCP completed campaigns across diverse targets, but acceptance varied substantially, and agreement among optimization objectives, structural confidence and interface energetics was limited. The results suggest complementary applications: AfCycDesign for optimization around defined binding regions, RFpeptides for backbone exploration with structural and physics-based selection, and HELM-GPT for noncanonical macrocycles requiring joint affinity and permeability optimization. These applications reflect workflow capabilities rather than a comparative ranking, because the protocols used different target panels and scoring schemes. The limited overlap between RFpeptides structural and physics acceptance, target-cropping effects, optimistic design-time confidence and the HELM-GPT scoring-direction error further show that automated execution must be paired with consistent target representations, explicit units and assessment beyond the optimization reward. The silent synthetic fallback in RFpeptides additionally demonstrates that successful tool exit codes cannot establish scientific validity. Future evaluations should combine shared target panels, validated tool outputs and experimental measurements to determine whether computational selection translates into binding and functional activity.

---

## Editorial checks before manuscript integration

- Restore nM labels for HELM-GPT reward-model K_d in Extended Data Fig. 7a;
  correct its figure script to use log₁₀(K_d/nM) and the applied 10,000 nM gate.
- Reverse the Boltz affinity term in Phase-3 scoring and regenerate composite
  panels, rankings and representative-structure exports. The documented native
  affinity scale is lower-is-better; the probability and iPTM remain higher-is-better.
- Confirm the seed schedule for the three Rosetta replicates. The original draft
  describes both independent replicates and a fixed seed without specifying how
  seeds differ across replicates; the refined text uses “explicit random seeds.”
- Clarify the subset used for the original §6.3 paired-control values (RbtA,
  pLDDT 0.558 → 0.379 and iPAE 0.477 → 0.744; PCSK9, pLDDT
  0.585 → 0.319 and iPAE 0.469 → 0.762). These values do not reproduce the
  stated full-arm median iPAE increases and have been omitted from the insertion
  text pending clarification.
- The RFpeptides case-study/campaign difference is confirmed by saved production
  configurations and logs: iPAE < 0.30 and 1.5 Å clustering for the original
  MCL1 case study; iPAE < 0.20 and 2.0 Å clustering for all four campaign targets.
  pLDDT > 0.70 is an analysis criterion, not an explicit pipeline clustering gate.

The RFpeptides threshold and clustering statements were checked against saved
production configurations, logs and output schemas on 2026-11-10, as detailed
below. External predictor specifications and the remaining campaign claims have
not been independently revalidated in this revision.


## RFpeptides execution audit — 2026-11-10

Production records: `/home/xux/Desktop/AgentMCP/CycPepMCP/results/`.
The four-target campaign is in `rfpeptides_out/prod/<target>/run/`; the original
MCL1 case study is in `case2_mcl1_rfpeptides/prod_pipeline/`.

| Run | Final iPAE cutoff | Explicit pLDDT gate in pipeline clustering selection | Pairwise RMSD cutoff | Original Stage-5 outcome |
|---|---|---|---|---|
| Original MCL1 case study | < 0.30 | None | 1.5 Å | 4 candidates → 3 clusters |
| Campaign MDM2 | < 0.20 | None | 2.0 Å | 6 candidates → 3 clusters |
| Campaign MCL1 | < 0.20 | None | 2.0 Å | No candidates entered clustering |
| Campaign PD-L1 | < 0.20 | None | 2.0 Å | No candidates entered clustering |
| Campaign GABARAP | < 0.20 | None | 2.0 Å | No candidates entered clustering |

Evidence: each run's `pipeline_config.json` and `pipeline.log`, plus
`stage5/clusters.json` where present. The original per-design summaries contain
no design-versus-reprediction RMSD column. The benchmark figure script defines
structural acceptance originally as iPAE < 0.20 and pLDDT > 0.70, without RMSD.
The revised retrospective analysis now uses iPAE < 0.30, as specified above;
the historical run thresholds and clustering outcomes in this table are unchanged.

The Stage-5 cutoff compares designs with cluster representatives; it does not
measure how faithfully a re-predicted structure reproduces its designed backbone.
Thus, the absence of an RMSD acceptance gate applies to all four campaign targets
as well as the original MCL1 case study. Zero clusters for three campaign targets
reflects no eligible candidates under the original selection, rather than evidence
of failed RMSD computation. Historical clustering used the original Stage-4
values, subsequently identified as synthetic, and should not be presented as
validated diversity among candidates passing the recomputed physics criteria.

The external `rmsd_benchmark.py` also contains a synthetic demonstration fallback.
Its saved CSV schema is identical for real and demonstration calculations, and
the pipeline does not preserve individual RMSD subprocess output. The inspected
artifacts therefore establish the configured cutoffs and recorded assignments,
but do not independently establish that those pairwise RMSDs came from real
PyRosetta calculations. No quantitative structural-diversity claim is made from
these assignments.


## RFpeptides acceptable-threshold revision — 2026-11-10

The current analysis defines *Acceptable* as re-predicted iPAE < 0.30 and
pLDDT > 0.70. Physics criteria remain ddG < −30 REU, SAP < 35 and CMS > 300 Å².
All 2,000 saved designs were reassessed using recomputed PyRosetta replicate
means; no designs were regenerated and no original run configurations changed.

| Target | Structural passes at iPAE < 0.20 (previous) | Structural passes at iPAE < 0.30 (current) | Joint passes, previous → current |
|---|---|---|---|
| MDM2 | 26/500 (5.2%) | 75/500 (15.0%) | 1 → 3 |
| MCL1 | 1/500 (0.2%) | 3/500 (0.6%) | 0 → 0 |
| PD-L1 | 0/500 | 0/500 | 0 → 0 |
| GABARAP | 1/500 (0.2%) | 5/500 (1.0%) | 1 → 1 |
| Total | 28/2,000 (1.4%) | 83/2,000 (4.15%) | 2 → 4 |

The two newly joint-passing MDM2 designs are `epitope_155` (iPAE 0.260,
pLDDT 0.702, ddG −30.80 ± 1.68 REU) and `epitope_424` (iPAE 0.262,
pLDDT 0.702, ddG −35.24 ± 0.18 REU). Both are close to the pLDDT cutoff;
the second has a substantially larger interface-energy margin on ddG, although
it clears contact molecular surface by 1.4 Å² and aggregation propensity by 1.1,
each within one replicate standard deviation, so that margin should not be read
as overall robustness. The previously passing MDM2 `epitope_187` and GABARAP
`epitope_357` remain acceptable, and the exported representative structure of
each arm is unchanged.

Relaxing iPAE therefore increases structural yield without establishing broad
agreement between structural and physics filters. It also removes interface PAE
from the acceptance altogether on this panel: every design with pLDDT > 0.70 has
iPAE below 0.282, so the structural pass is decided by pLDDT alone and the two
criteria should not be presented as independent evidence. The central
configuration additionally carries per-target thresholds taken from the
RFpeptides paper (GABARAP iPAE < 0.13, PD-L1 and RbtA < 0.40, MDM2
ddG < −50 REU); those were not applied by the production runs and are not
applied here, and under them no design in the panel passes jointly. The revised
analysis source records and passing-design table accompany the regenerated
RFpeptides figures.
