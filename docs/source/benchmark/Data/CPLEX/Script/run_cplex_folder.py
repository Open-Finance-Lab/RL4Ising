#!/usr/bin/env python3
"""
Run the CPLEX MaxCut/QUBO solver on every regular file in an input directory.

Dependencies (in the Python environment used on FOCI):
    cplex, docplex, networkx, numpy

Example:
    python run_cplex_folder.py /path/to/graph_files
    python run_cplex_folder.py /path/to/graph_files --output-dir /path/to/results
"""

import argparse
import csv
import re
import sys
import time
from pathlib import Path
from math import sqrt

import networkx as nx
from docplex.mp.model import Model


TIME_LIMIT_SECONDS = 3600  # one hour per input file


def natural_sort_key(path: Path):
    """Sort names naturally: graph2 before graph10."""
    return [
        int(part) if part.isdigit() else part.lower()
        for part in re.split(r"(\d+)", path.name)
    ]


def read_nxgraph(filename: Path) -> nx.Graph:
    """
    Read the graph format used by the supplied notebook:
      first non-comment line: number_of_nodes number_of_edges
      subsequent lines:      node1 node2 weight
    Lines containing // comments and blank lines are ignored.
    """
    graph = nx.Graph()

    with filename.open("r", encoding="utf-8") as file:
        meaningful_lines = (
            line.strip()
            for line in file
            if line.strip() and not line.lstrip().startswith("//")
        )

        try:
            header = next(meaningful_lines).split()
        except StopIteration:
            raise ValueError("Input file is empty or contains only comments.")

        if len(header) < 2:
            raise ValueError(
                "Expected the first non-comment line to contain "
                "'number_of_nodes number_of_edges'."
            )

        num_nodes = int(header[0])
        # The edge count is part of the input format; the graph is built
        # from the edge records below.
        _num_edges = int(header[1])

        if num_nodes < 0:
            raise ValueError("The number of nodes cannot be negative.")

        graph.add_nodes_from(range(1, num_nodes + 1))

        for line_number, line in enumerate(meaningful_lines, start=2):
            fields = line.split()
            if len(fields) != 3:
                raise ValueError(
                    f"Expected 'node1 node2 weight' near data line "
                    f"{line_number}, got: {line!r}"
                )

            node1, node2 = int(fields[0]), int(fields[1])
            weight = float(fields[2])

            if node1 not in graph or node2 not in graph:
                raise ValueError(
                    f"Edge ({node1}, {node2}) references a node outside "
                    f"the declared range 0..{num_nodes}."
                )

            graph.add_edge(node1, node2, weight=weight)

    return graph


def cplex_maxcut(graph: nx.Graph, time_limit: int = TIME_LIMIT_SECONDS):
    """Solve the same MaxCut/QUBO model as the supplied notebook."""
    nodes = graph.number_of_nodes()
    if nodes == 0:
        raise ValueError("The graph has no nodes.")

    # Construct the weighted adjacency matrix, as in the notebook.
    adjacency = nx.to_numpy_array(graph, nodelist=range(1, nodes + 1), weight="weight")

    model = Model(name="maxcut_qubo")
    model.set_time_limit(time_limit)
    model.set_log_output(True)
    model.parameters.mip.tolerances.mipgap = 0.0

    x = model.binary_var_list(nodes, name="x")

    objective = model.sum(
        -adjacency[i, j] * (2 * x[i] - 1) * (2 * x[j] - 1)
        * (1 / sqrt(nodes))
        for i in range(nodes)
        for j in range(i + 1, nodes)
        if adjacency[i, j] != 0.0
    )
    model.minimize(objective)

    solution = model.solve()

    # A time limit can be reached without CPLEX finding a feasible solution.
    if solution is None:
        details = model.solve_details
        status = str(details.status)
        return None, None, status

    binary_solution = "".join(str(int(round(x[i].solution_value))) for i in range(nodes))
    status = str(model.solve_details.status)
    return float(solution.objective_value), binary_solution, status


def main():
    parser = argparse.ArgumentParser(
        description="Run CPLEX on every regular file in a directory."
    )
    parser.add_argument(
        "input_dir",
        help="Folder containing graph input files on the FOCI cluster.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Folder for results (default: INPUT_DIR/cplex_results).",
    )
    parser.add_argument(
        "--time-limit",
        type=int,
        default=TIME_LIMIT_SECONDS,
        help="CPLEX time limit per file in seconds (default: 3600).",
    )
    args = parser.parse_args()

    input_dir = Path(args.input_dir).expanduser().resolve()
    if not input_dir.is_dir():
        parser.error(f"Input directory does not exist or is not a directory: {input_dir}")
    if args.time_limit <= 0:
        parser.error("--time-limit must be a positive number of seconds.")

    # Generate an output folder name from the input directory.
    folder_name = "_".join(input_dir.parts[-4:]).lower()

    output_dir = Path.home() / f"cplex_results_{folder_name}"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Only regular files directly inside the specified directory are processed.
    input_files = sorted(
        (p for p in input_dir.iterdir() if p.is_file()),
        key=natural_sort_key,
    )

    # Do not accidentally process result files if output_dir is inside input_dir.
    input_files = [p for p in input_files if p.parent != output_dir]

    if not input_files:
        print(f"No regular files found in {input_dir}")
        return 0

    results_path = output_dir / "CPLEX_results.csv"
    solutions_path = output_dir / "CPLEX_solutions.txt"
    errors_path = output_dir / "CPLEX_errors.log"

    # Start fresh on each run rather than appending to stale results.
    with results_path.open("w", newline="", encoding="utf-8") as results_file, \
         solutions_path.open("w", encoding="utf-8") as solutions_file, \
         errors_path.open("w", encoding="utf-8") as errors_file:

        writer = csv.writer(results_file)
        writer.writerow(["filename", "objective_value", "status", "runtime_seconds"])

        total = len(input_files)
        print(f"Found {total} files in {input_dir}")
        print(f"CPLEX time limit: {args.time_limit} seconds per file")
        print(f"Writing output to: {output_dir}", flush=True)

        for index, input_file in enumerate(input_files, start=1):
            print(f"\n[{index}/{total}] Solving {input_file.name}", flush=True)
            start = time.monotonic()

            try:
                graph = read_nxgraph(input_file)
                objective, bitstring, status = cplex_maxcut(
                    graph, time_limit=args.time_limit
                )
                runtime = time.monotonic() - start

                writer.writerow([
                    input_file.name,
                    "" if objective is None else objective,
                    status,
                    f"{runtime:.3f}",
                ])
                results_file.flush()

                if bitstring is None:
                    solutions_file.write(f"{input_file.name}\tNO_FEASIBLE_SOLUTION\n")
                else:
                    solutions_file.write(f"{input_file.name}\t{bitstring}\n")
                solutions_file.flush()

                print(
                    f"Finished {input_file.name}: status={status}, "
                    f"objective={objective}, runtime={runtime:.1f}s",
                    flush=True,
                )

            except Exception as exc:
                runtime = time.monotonic() - start
                message = f"{input_file.name}: {type(exc).__name__}: {exc}"
                print(f"ERROR: {message}", file=sys.stderr, flush=True)
                errors_file.write(message + "\n")
                errors_file.flush()

                writer.writerow([input_file.name, "", f"ERROR: {type(exc).__name__}", f"{runtime:.3f}"])
                results_file.flush()
                solutions_file.write(f"{input_file.name}\tERROR\n")
                solutions_file.flush()

    print("\nAll input files have been processed.", flush=True)
    print(f"Results:   {results_path}")
    print(f"Solutions: {solutions_path}")
    print(f"Errors:    {errors_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
