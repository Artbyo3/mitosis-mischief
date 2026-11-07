# MITOSIS MISCHIEF — Research Report 001-Q
# Unresolved Questions for Computational Cancer Biology: Prioritization and Feasibility Analysis

- **Author**: Mitosis Mischief Research Worker
- **Date**: 2026-11-06
- **Status**: Complete / Verified
- **Scope**: Systematic ranking and methodological evaluation of outstanding scientific questions in cellular transformation, evaluated by scientific relevance, public data availability, and computational feasibility.

---

## Evaluation Framework and Ranking Criteria

To guide future computational tasks in the Mitosis Mischief repository without premature simulation development or uncontrolled compute expenditure, unresolved questions are prioritized across three dimensions:

1. **Scientific Relevance**: The degree to which answering the question elucidates the fundamental transition of a normal human cell into a malignant, self-sustaining clone.
2. **Available Data**: The richness, statistical power, accessibility, and documentation of public primary datasets (e.g., TCGA, PCAWG, DepMap, CCLE, Human Cell Atlas, 1000 Genomes).
3. **Computational Feasibility**: The tractability of mathematical formulation (e.g., ordinary/partial differential equations, continuous-time Markov chains, agent-based spatial models, graph neural networks) running within standard computational constraints.

All proposals adhere to the project's standard verdict formats:
- `Investigate [target] because [mechanism and evidence].`
- `Do not pursue [target] because [obstacle, risk, or counterevidence].`
- `Pilot [computational analysis] first because [specific uncertainty].`

---

## Ranked Prioritization Matrix

| Rank | Research Question | Scientific Relevance | Available Data | Computational Feasibility | Recommended Action |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **1** | **Epithelial Clonal Competition & Transformation Threshold** | Very High | High (Deep sequencing, single-cell RNA-seq) | High (Agent-based lattice models) | **Investigate & Pilot** |
| **2** | **Mitotic Missegregation vs Replication Stress as Aneuploidy Driver** | Very High | High (TCGA copy-number, replication timing) | High (Biophysical ODE checkpoint models) | **Investigate & Pilot** |
| **3** | **Mutational Sequence & Evolutionary Trajectory Bifurcations** | High | High (PCAWG time-resolved, TCGA multi-region) | High (Continuous-time Markov chains) | **Investigate & Pilot** |
| **4** | **Collateral Vulnerabilities from Recurrent Aneuploid Arm Losses** | High | High (DepMap CRISPR screens, CCLE, TCGA) | Medium (Stoichiometric / network models) | **Investigate & Pilot** |
| **5** | **Whole-Genome Clinical Drug Response Simulation** | Low (Premature) | Low (Confounded observational outcomes) | Low (Combinatorial state explosion) | **Do not pursue** |
| **6** | **Epigenetic Plasticity Drift vs Genetic Mutation Clocks** | Medium | Medium (DNA methylation arrays, WGBS) | Medium (Stochastic master equations) | **Pilot first** |

---

## Detailed Evaluation of Ranked Questions

### Priority 1: Epithelial Clonal Competition and the Transformation Threshold
- **Scientific Relevance**: Very High.
  - Recent ultra-deep sequencing studies of healthy, phenotypically normal human tissues (e.g., Martincorena et al., Science 2015, PMID: 25998146) demonstrate that physiologically normal epidermis, esophagus, and colon are colonised by extensive clones harboring established cancer driver mutations (such as *NOTCH1*, *TP53*, *PIK3CA*) without progression to malignancy.
  - This fundamentally challenges the simplistic "driver mutation = tumor" paradigm and demonstrates that tissue architecture, mechanical cell extrusion, and local cellular competition act as powerful homeostatic barriers against transformation.
- **Available Data**:
  - High. Deep duplex targeted sequencing of non-cancerous human tissues; single-cell RNA-seq of normal vs pre-invasive tissue margins; spatial transcriptomics of premalignant lesions.
- **Computational Feasibility**:
  - High. 2D and 3D agent-based lattice and vertex models simulating cell proliferation, contact inhibition, mechanical extrusion, and neighbor-dependent apoptosis run efficiently without supercomputing clusters.
- **Verdicts**:
  - **Investigate** epithelial clonal competition dynamics under oncogenic load **because** deep sequencing reveals high somatic mutation burdens in healthy tissue, proving that single driver mutations are insufficient for malignant transformation (PMID: 25998146).
  - **Pilot** agent-based 2D spatial epithelial lattice simulations first **because** mechanical extrusion rates versus apoptosis thresholds in human tissue remain quantitatively uncalibrated.

---

### Priority 2: Disentangling Mitotic Mis-segregation from Replication Stress as the Primary Source of Pan-Cancer Aneuploidy
- **Scientific Relevance**: Very High.
  - Somatic copy-number alterations and broad aneuploidy affect >88% of human solid tumors (Taylor et al., Cancer Cell 2018, PMID: 29622463).
  - However, germline mutations in core spindle assembly checkpoint (SAC) genes are virtually non-existent in human cancer patients due to embryonic lethality. It remains unresolved whether aneuploidy is initiated by primary defects in spindle attachment mechanics, or whether oncogene-induced replication stress (causing stalled forks, incomplete DNA replication, and fragile site breakage) secondarily deranges chromosome segregation.
- **Available Data**:
  - High. TCGA Pan-Cancer copy-number calls, whole-genome sequencing replication timing profiles (Repli-seq), and high-content live-cell imaging datasets (e.g., Look-Seq; Zhang et al., Nature 2015, PMID: 26017310).
- **Computational Feasibility**:
  - High. Coupled systems of ordinary differential equations (ODEs) modeling the kinetic networks of ATR-Chk1 (replication checkpoint) and MPS1-MAD2-CDC20-APC/C (spindle checkpoint).
- **Verdicts**:
  - **Investigate** replication-fork collapse versus spindle-attachment failure as primary sources of aneuploidy **because** aneuploidy is pervasive across solid tumors despite the absence of primary spindle checkpoint germline defects (PMID: 29622463).
  - **Pilot** coupled biophysical ODE models of ATR-Chk1 replication stress and Mad2-Cdc20 spindle checkpoints first **because** kinetic thresholds governing whether stalled forks induce mitotic delay or catastrophic premature division remain debated.

---

### Priority 3: Mutational Sequence Ordering and Evolutionary Trajectory Bifurcations
- **Scientific Relevance**: High.
  - Clinical and experimental studies demonstrate that the chronological sequence of acquiring identical driver mutations significantly dictates tumor biology. In myeloproliferative neoplasms, whether *TET2* mutation precedes *JAK2* V617F or vice versa fundamentally alters disease phenotype, thrombosis risk, and stem-cell self-renewal capacity (Ortmann et al., N Engl J Med 2015, PMID: 25671173).
  - Similar order-dependent epistatic effects are implicated in the classical colorectal adenoma-carcinoma sequence (*APC* $\to$ *KRAS* $\to$ *TP53*).
- **Available Data**:
  - High. Time-resolved phylogenetic reconstructions from PCAWG (2,658 tumors; Gerstung et al., Nature 2020, PMID: 32025013) and multi-region sequencing of early-stage carcinomas (e.g., TRACERx).
- **Computational Feasibility**:
  - High. Continuous-time Markov chains, Bayesian network inference, and branching probabilistic processes modeling discrete state transitions between genomic states.
- **Verdicts**:
  - **Investigate** pathway inactivation chronological ordering **because** clinical genetics confirms that mutation sequence alters stem-cell differentiation, disease trajectory, and therapeutic sensitivity (PMID: 25671173).
  - **Pilot** continuous-time Markov chain evolutionary trajectory reconstructions on cross-sectional colorectal cancer data first **because** unobserved intermediate subclonal extinction events create survival bias in bulk genomic snapshots.

---

### Priority 4: Predictable Collateral Vulnerabilities from Recurrent Aneuploid Arm Losses
- **Scientific Relevance**: High.
  - Large-scale chromosomal arm deletions frequently eliminate "passenger" genes that encode essential housekeeping functions redundantly shared with paralogs (e.g., deletion of chromosome 1p36 removes *ENO1*, rendering cancer cells dependent on its paralog *ENO2*; Muller et al., Nature 2012, PMID: 22895339).
  - Because aneuploid deletions are clonal and irreversible, identifying these collateral synthetic lethalities provides a rational strategy for targeted interventions without relying on direct undruggable oncogenes (like *MYC* or *RAS*).
- **Available Data**:
  - High. Cancer Dependency Map (DepMap; Achilles CRISPR and RNAi loss-of-function screens across >1,000 human cancer cell lines), CCLE genomic profiles, and TCGA copy-number loss matrices.
- **Computational Feasibility**:
  - Medium. Paralog gene network mapping combined with constraint-based flux balance analysis (FBA) of metabolic pathways and graph neural networks predicting dependency scores.
- **Verdicts**:
  - **Investigate** paralog vulnerability in arm-level aneuploid deletions **because** whole-chromosome and arm-level losses permanently eliminate metabolic and structural paralog genes across 88% of tumors (PMID: 22895339, 29622463).
  - **Pilot** constraint-based stoichiometric flux modeling of glycolytic and nucleotide paralogs across DepMap loss-of-function screens first **because** metabolic flux redirection can compensate for partial enzyme loss in complex media.

---

### Priority 5 (Negative Recommendation): Whole-Genome Clinical Drug Response Simulation
- **Scientific Relevance**: Low / Premature.
  - Attempting to simulate complete human clinical treatment responses or discover speculative cures directly from observational sequencing data skips necessary mechanistic validation.
- **Obstacles**:
  - Extreme combinatorial state space; lack of dynamic pharmacokinetic/pharmacodynamic data in public repositories; microenvironmental and immune system variables cannot be reliably inferred from bulk tumor profiles alone.
- **Verdict**:
  - **Do not pursue** whole-genome clinical drug response simulation across all combinations **because** combinatorial explosion and lack of pharmacokinetic data in public omics datasets preclude reliable in silico drug response forecasting without primary experimental calibration.

---

### Priority 6: Epigenetic Plasticity Drift vs Genetic Mutation Clocks
- **Scientific Relevance**: Medium.
  - Epigenetic modifications (DNA methylation, histone acetylation) can silence tumor suppressor genes (e.g., *MLH1*, *CDKN2A*) without altering nucleotide sequences.
  - It remains unresolved how the rate of spontaneous epimutation compares to somatic mutation clocks during the aging process in human stem cells.
- **Available Data**:
  - Medium. Illumina Infinium 450k/EPIC methylation array cohorts in TCGA; whole-genome bisulfite sequencing (WGBS) datasets.
- **Computational Feasibility**:
  - Medium. Stochastic master equations and Fokker-Planck equations modeling drift in CpG island methylation distributions over chronological time.
- **Verdicts**:
  - **Investigate** epigenetic silencing rates of tumor suppressor promoters compared to somatic deletion rates **because** promoter hypermethylation of *MLH1*, *CDKN2A*, and *BRCA1* can silence protective barriers without altering DNA sequence (PMID: 8252616, 29625050).
  - **Pilot** stochastic transition matrix models comparing methylation drift to point mutation clocks across aging human cohorts first **because** epigenetic state reversibility rates in vivo are less constrained than irreversible genetic deletions.
