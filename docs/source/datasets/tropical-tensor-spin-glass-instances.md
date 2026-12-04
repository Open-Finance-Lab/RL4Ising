# Candidate Research Source: Spin-glass generation and exact ground-state benchmarks

## Available material

The archived TropicalTensors.jl repository (<https://github.com/TensorBFS/TropicalTensors.jl>) demonstrates how to construct a square-lattice Ising model with random +1 and −1 couplings and zero local fields. The paper also studies random spin glasses on Chimera graphs and computes exact ground-state energies.

## Usefulness for RL4Ising

The team could generate a small set of mixed-sign problems, solve each exactly with the tensor-network method, and measure how often an RL solver reaches the known minimum. Comparing energies avoids penalizing an RL solver for finding a different configuration with the same minimum energy.

## Links

- Published paper: <https://doi.org/10.1103/PhysRevLett.126.090506>
- Open-access preprint: <https://arxiv.org/abs/2008.06888>
- Archived solver and setup instructions: <https://github.com/TensorBFS/TropicalTensors.jl>
- Example: build a lattice and assign spin couplings: <https://github.com/TensorBFS/TropicalTensors.jl#examples>
- Example notebooks: <https://github.com/TensorBFS/TropicalTensors.jl/tree/master/notebooks>
- Benchmark scripts: <https://github.com/TensorBFS/TropicalTensors.jl/tree/master/benchmarks>

## Reference

Liu, J.-G., Wang, L., & Zhang, P. (2021). Tropical Tensor Network for Ground States of Spin Glasses. *Physical Review Letters, 126*, 090506. DOI: <https://doi.org/10.1103/PhysRevLett.126.090506>.

## AI Assistance Disclosure

ChatGPT assisted with identifying research sources and organizing the information presented in this document.
