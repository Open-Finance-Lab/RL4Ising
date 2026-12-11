# Candidate Research Source: Bipartite RBM frustrated-loop instances

## Research overview

The paper constructs weighted MAX-2-SAT problems using frustrated loops.
 Its RBM case study uses bipartite interactions and known solutions.
 A frustration index provides a way to vary difficulty.
 The study distinguishes random-loop and structured-loop generation.
 The JMLR article links directly to the author's Ising-Simulation repository.
 The repository describes MATLAB implementations and includes a generators directory.
 This is primarily a generator resource rather than a verified fixed data archive.
 Newly generated instances should retain their configuration and seed.

## Potential usefulness for RL4Ising

- Proposed use: test RL on a graph structure different from a spatial lattice.

- Compare balanced and unbalanced partition sizes at matched total spin counts.

- Build a difficulty sweep using a documented generator parameter.

- Compare random-loop and structured-loop samples as separate test groups.

- Use known solutions to assess optimization success after validating conversion.


## Full links

**1. Published paper**
<https://jmlr.org/papers/v21/19-368.html>

**2. Open-access preprint**
<https://arxiv.org/abs/1905.05334>

**3. Author-linked code repository**
<https://github.com/PeaBrane/Ising-Simulation>

**4. Generator directory**
<https://github.com/PeaBrane/Ising-Simulation/tree/master/generators>

**5. Usage examples**
<https://github.com/PeaBrane/Ising-Simulation/tree/master/examples>

**6. Alternative Python framework**
<https://github.com/PeaBrane/peapods>


## Reference

[1] Pei, Y. R., Manukian, H., & Di Ventra, M. (2020). Generating Weighted MAX-2-SAT Instances with Frustrated Loops: an RBM Case Study. Journal of Machine Learning Research, 21(159), 1–55. <https://jmlr.org/papers/v21/19-368.html>

[2] Pei, Y. R. Ising-Simulation [Software repository linked by the JMLR article]. <https://github.com/PeaBrane/Ising-Simulation>

## AI Assistance Disclosure

ChatGPT assisted with identifying research sources and organizing the
information presented in this document.
