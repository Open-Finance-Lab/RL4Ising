#!/usr/bin/env python3
"""
Solve one weighted MaxCut instance with COPT.

Input format:
    First non-comment line: <number_of_nodes> <number_of_edges>
    Remaining non-comment lines: <node1> <node2> <weight>

Example:
    4 5
    0 1 1
    0 2 1
    0 3 1
    1 2 1
    2 3 1

Run:
    python maxcut_test.py \
        --input-file ~/maxcut_project/data/test_graph.txt \
        --output-dir ~/maxcut_output
"""

import argparse
import logging
from pathlib import Path

import coptpy as cp
import networkx as nx
from coptpy import COPT


def read_nxgraph(filename: Path) -> nx.Graph:
    """Read a weighted undirected graph from the text format above."""
    graph = nx.Graph()

    with filename.open("r", encoding="utf-8") as graph_file:
        header_read = False
        expected_edges = None

        for line_number, raw_line in enumerate(graph_file, start=1):
            line = raw_line.strip()

            # Ignore blank lines and full-line // comments.
            if not line or line.startswith("//"):
                continue

            fields = line.split()

            if not header_read:
                if len(fields) < 2:
                    raise ValueError(
                        f"{filename}:{line_number}: expected node and edge counts"
                    )

                num_nodes = int(fields[0])
                expected_edges = int(fields[1])

                if num_nodes < 0 or expected_edges < 0:
                    raise ValueError("Node and edge counts must be nonnegative.")

                graph.add_nodes_from(range(num_nodes))
                header_read = True
                continue

            if len(fields) != 3:
                raise ValueError(
                    f"{filename}:{line_number}: expected "
                    "'node1 node2 weight', got: {line!r}"
                )

            node1 = int(fields[0])
            node2 = int(fields[1])
            weight = float(fields[2])

            if node1 not in graph or node2 not in graph:
                raise ValueError(
                    f"{filename}:{line_number}: edge endpoint is outside "
                    f"the declared node range 0..{graph.number_of_nodes() - 1}"
                )

            graph.add_edge(node1, node2, weight=weight)

    if not header_read:
        raise ValueError(f"{filename} is empty or has no graph header.")

    if graph.number_of_edges() != expected_edges:
        logging.warning(
            "Header declares %s edges, but %s distinct edges were read. "
            "Check for duplicate edge lines.",
            expected_edges,
            graph.number_of_edges(),
        )

    return graph


def solve_maxcut(graph: nx.Graph, time_limit: float, copt_log: Path):
    """
    Solve weighted MaxCut as a binary linear optimization model.

    x[i] = 0 or 1 assigns vertex i to one of the two partitions.
    y[i,j] = x[i] * x[j] linearizes the product.

    The cut contribution of edge (i,j) is:
        weight[i,j] * (x[i] + x[j] - 2*y[i,j])

    We minimize the negative cut value because this uses the
    COPT.MINIMIZE sense already used in the original notebook.
    """
    node_count = graph.number_of_nodes()
    model = None

    env = cp.Envr()
    try:
        model = env.createModel("maxcut_test")
        model.setLogFile(str(copt_log))
        model.setParam(COPT.Param.TimeLimit, float(time_limit))
        model.setParam(COPT.Param.RelGap, 0.0)

        x = [
            model.addVar(vtype=COPT.BINARY, name=f"x_{i}")
            for i in range(node_count)
        ]

        y = {}

        for i, j, data in graph.edges(data=True):
            # Normalize the key so it is independent of edge orientation.
            edge = (min(i, j), max(i, j))
            y[edge] = model.addVar(
                vtype=COPT.BINARY,
                name=f"y_{edge[0]}_{edge[1]}",
            )

            model.addConstr(y[edge] <= x[i])
            model.addConstr(y[edge] <= x[j])
            model.addConstr(y[edge] >= x[i] + x[j] - 1)

        negative_cut = cp.quicksum(
            -float(data.get("weight", 1.0))
            * (x[i] + x[j] - 2 * y[(min(i, j), max(i, j))])
            for i, j, data in graph.edges(data=True)
        )

        model.setObjective(negative_cut, sense=COPT.MINIMIZE)

        logging.info("Starting COPT optimization.")
        model.solve()

        # SolCount is the number of feasible solutions found by COPT.
        if model.hasmipsol == 0:
            raise RuntimeError(
                "COPT finished without finding a feasible solution. "
                "Check the COPT log for details."
            )

        assignment = [int(round(variable.x)) for variable in x]
        solution = "".join(str(bit) for bit in assignment)

        # Calculate the cut value directly from the returned assignment.
        cut_value = 0.0
        for i, j, data in graph.edges(data=True):
            if assignment[i] != assignment[j]:
                cut_value += float(data.get("weight", 1.0))

        return cut_value, solution, model

    finally:
        # Dispose of the environment when supported by the installed COPT API.
        if hasattr(env, "dispose"):
            env.dispose()


def main():
    parser = argparse.ArgumentParser(
        description="Solve one weighted MaxCut graph using COPT."
    )
    parser.add_argument(
        "--input-file",
        required=True,
        help="Path to one input graph file.",
    )
    parser.add_argument(
        "--output-dir",
        default="~/maxcut_output",
        help="Directory for result, solution, and log files "
             "(default: ~/maxcut_output).",
    )
    parser.add_argument(
        "--time-limit",
        type=float,
        default=300.0,
        help="COPT time limit in seconds (default: 300).",
    )
    args = parser.parse_args()

    input_file = Path(args.input_file).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()

    if not input_file.is_file():
        parser.error(f"Input graph file does not exist: {input_file}")
    if args.time_limit <= 0:
        parser.error("--time-limit must be greater than zero.")

    results_dir = output_dir / "results"
    solutions_dir = output_dir / "solutions"
    logs_dir = output_dir / "logs"

    for directory in (results_dir, solutions_dir, logs_dir):
        directory.mkdir(parents=True, exist_ok=True)

    log_file = logs_dir / "maxcut_test.log"
    copt_log = logs_dir / "copt.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file, mode="w", encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )

    logging.info("Input graph: %s", input_file)
    logging.info("Output directory: %s", output_dir)

    graph = read_nxgraph(input_file)
    logging.info(
        "Loaded graph with %d vertices and %d edges.",
        graph.number_of_nodes(),
        graph.number_of_edges(),
    )

    cut_value, solution, model = solve_maxcut(
        graph=graph,
        time_limit=args.time_limit,
        copt_log=copt_log,
    )

    results_file = results_dir / "COPT.txt"
    solutions_file = solutions_dir / "COPT.txt"

    # Write one record for this one-graph test run.
    results_file.write_text(f"{cut_value}\n", encoding="utf-8")
    solutions_file.write_text(f"{solution}\n", encoding="utf-8")

    logging.info("Best feasible cut value: %s", cut_value)
    logging.info("Binary partition: %s", solution)
    logging.info("Result saved to: %s", results_file)
    logging.info("Solution saved to: %s", solutions_file)
    logging.info("COPT solver log: %s", copt_log)

    print("\n===== MAXCUT TEST COMPLETE =====")
    print(f"Input graph:       {input_file.name}")
    print(f"Vertices:          {graph.number_of_nodes()}")
    print(f"Edges:             {graph.number_of_edges()}")
    print(f"Cut value:         {cut_value}")
    print(f"Binary solution:   {solution}")
    print(f"Results directory: {output_dir}")


if __name__ == "__main__":
    main()
