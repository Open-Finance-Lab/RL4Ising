# Candidate Research Source: Random couplings for equilibrium spin-glass simulations

## Available material

The Zenodo dataset (<https://zenodo.org/records/7250436>) separates the Ising problems from the experimental outputs. Download `couplings.tar.gz` (24.3 kB) for the random pairwise interaction weights. The larger `datasets.tar.gz` contains spin configurations sampled by the quantum annealer.

## Usefulness for RL4Ising

RL4Ising could use the coupling files directly as a source of benchmark problems. For an instance with matching experimental samples, the team could evaluate both the sampled configurations and the RL solutions using the same energy function.

The authors use $H=\sum_{\langle i,j\rangle}J_{ij}s_i s_j$

## Links

- Published paper: <https://doi.org/10.21468/SciPostPhys.15.1.018>
- Open-access preprint: <https://arxiv.org/abs/2210.11288>
- Dataset overview and README: <https://zenodo.org/records/7250436>
- Download Ising couplings (instance inputs): <https://zenodo.org/records/7250436/files/couplings.tar.gz?download=1>
- Download sampled spin configurations (experimental outputs): <https://zenodo.org/records/7250436/files/datasets.tar.gz?download=1>
- Authors’ training and analysis code: <https://doi.org/10.5281/zenodo.7118502>

## Reference

Scriva, G., Costa, E., McNaughton, B., & Pilati, S. (2023). Accelerating equilibrium spin-glass simulations using quantum annealers via generative deep learning. *SciPost Physics, 15*, 018. DOI: <https://doi.org/10.21468/SciPostPhys.15.1.018>.

## AI Assistance Disclosure

ChatGPT assisted with identifying research sources and organizing the information presented in this document.
