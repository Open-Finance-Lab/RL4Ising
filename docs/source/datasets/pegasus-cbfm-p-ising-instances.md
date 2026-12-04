# Candidate Research Source: Pegasus CBFM-P Ising benchmarks

## Available material

The LANL repository (<https://github.com/lanl-ansi/arXiv-2210.04291>) stores Pegasus instances in `data/instances/` using the `bqpjson` format. Instance IDs run from 1 to 50 at each lattice size. The corresponding solver outputs are stored separately in `data/results/`.

## Usefulness for RL4Ising

The shared instance IDs let the team compare an RL solution with Gurobi or parallel tempering on the exact same problem. The recorded time or iteration limits provide context for each comparison.

## Links

- Published paper: <https://doi.org/10.1007/s10732-024-09530-5>
- Open-access preprint: <https://arxiv.org/abs/2210.04291>
- Dataset README and naming conventions: <https://github.com/lanl-ansi/arXiv-2210.04291>
- Ising instance files: <https://github.com/lanl-ansi/arXiv-2210.04291/tree/main/data/instances>
- Solver outputs by instance and time limit: <https://github.com/lanl-ansi/arXiv-2210.04291/tree/main/data/results>
- Processing scripts: <https://github.com/lanl-ansi/arXiv-2210.04291/tree/main/scripts>
- bqpjson file-format documentation: <https://bqpjson.readthedocs.io/>

## Reference

Tasseff, B., Albash, T., Morrell, Z., Vuffray, M., Lokhov, A. Y., Misra, S., & Coffrin, C. (2024). On the emerging potential of quantum annealing hardware for combinatorial optimization. *Journal of Heuristics, 30*, 325–358. DOI: <https://doi.org/10.1007/s10732-024-09530-5>.

## AI Assistance Disclosure

ChatGPT assisted with identifying research sources and organizing the information presented in this document.
