#!/usr/bin/env python3
"""Quiet batch MaxCut solver.

Usage:
    python maxcut_batch.py /data/.../3D/Diamond/BCQS/18/

Output is inferred as:
    ~/maxcut_output/3D_Diamond_bcqs_18/
"""

import argparse
import csv
import os
import time
from contextlib import contextmanager
from pathlib import Path

import coptpy as cp
import networkx as nx
from coptpy import COPT
from natsort import natsorted

TIME_LIMIT_SECONDS = 300.0


@contextmanager
def silence_native_output():
    """Suppress native C/C++ stdout and stderr during COPT setup/solve."""
    stdout_fd = os.dup(1)
    stderr_fd = os.dup(2)
    null_fd = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(null_fd, 1)
        os.dup2(null_fd, 2)
        yield
    finally:
        os.dup2(stdout_fd, 1)
        os.dup2(stderr_fd, 2)
        os.close(null_fd)
        os.close(stdout_fd)
        os.close(stderr_fd)


def infer_output_dir(input_dir: Path) -> Path:
    """Infer output folder from the final four input path components."""
    if len(input_dir.parts) < 4:
        raise ValueError("Input path must end with components like 3D/Diamond/BCQS/18")
    dimension, geometry, dataset, size = input_dir.parts[-4:]
    folder = f"{dimension}_{geometry}_{dataset.lower()}_{size}"
    return Path.home() / "maxcut_output" / folder


def read_ising_graph(filename: Path) -> nx.Graph:
    """Read weighted edge list and normalize either 0- or 1-based labels."""
    edges = []
    header_read = False

    with filename.open("r", encoding="utf-8") as source:
        for line_number, raw_line in enumerate(source, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#") or line.startswith("//"):
                continue
            fields = line.split()

            if not header_read:
                if len(fields) < 2:
                    raise ValueError(f"Line {line_number}: expected node and edge counts")
                node_count, expected_edges = int(fields[0]), int(fields[1])
                if node_count < 0 or expected_edges < 0:
                    raise ValueError(f"Line {line_number}: negative graph size")
                header_read = True
                continue

            if len(fields) != 3:
                raise ValueError(f"Line {line_number}: expected node1 node2 weight")
            edges.append((int(fields[0]), int(fields[1]), float(fields[2])))

    if not header_read:
        raise ValueError("Missing graph header")

    labels = {v for u, v, _ in edges for v in (u, v)}
    if labels and 0 not in labels and min(labels) >= 1 and max(labels) <= node_count:
        offset = 1
    elif all(0 <= v < node_count for v in labels):
        offset = 0
    else:
        raise ValueError(f"Node labels do not fit a graph with {node_count} vertices")

    graph = nx.Graph()
    graph.add_nodes_from(range(node_count))
    for u, v, weight in edges:
        graph.add_edge(u - offset, v - offset, weight=weight)

    if len(edges) != expected_edges:
        raise ValueError(
            f"Header declares {expected_edges} edges, but read {len(edges)}"
        )
    if graph.number_of_edges() != len(edges):
        raise ValueError("Duplicate edges found in input file")
    return graph


def solve_maxcut(graph: nx.Graph, copt_log: Path):
    """Solve signed weighted MaxCut, returning cut value and assignment."""
    env = cp.Envr()
    try:
        model = env.createModel("maxcut_batch")
        model.setLogFile(str(copt_log))
        model.setParam(COPT.Param.TimeLimit, TIME_LIMIT_SECONDS)
        model.setParam(COPT.Param.RelGap, 0.0)

        x = [
            model.addVar(vtype=COPT.BINARY, name=f"x_{i}")
            for i in range(graph.number_of_nodes())
        ]

        y = {}
        for i, j in graph.edges():
            edge = (min(i, j), max(i, j))
            y[edge] = model.addVar(
                vtype=COPT.BINARY, name=f"y_{edge[0]}_{edge[1]}"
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
        model.solve()

        if model.hasmipsol == 0:
            raise RuntimeError(f"No feasible COPT solution (status={model.status})")

        assignment = [int(round(variable.x)) for variable in x]
        bitstring = "".join(str(bit) for bit in assignment)
        cut_value = sum(
            float(data.get("weight", 1.0))
            for i, j, data in graph.edges(data=True)
            if assignment[i] != assignment[j]
        )
        return cut_value, bitstring
    finally:
        if hasattr(env, "dispose"):
            env.dispose()


def main():
    parser = argparse.ArgumentParser(
        description="Solve all .txt instances in an input directory."
    )
    parser.add_argument(
        "input_dir",
        help="Input directory, e.g. /data/.../3D/Diamond/BCQS/18/",
    )
    args = parser.parse_args()

    input_dir = Path(args.input_dir).expanduser().resolve()
    if not input_dir.is_dir():
        parser.error(f"Input directory does not exist: {input_dir}")

    try:
        output_dir = infer_output_dir(input_dir)
    except ValueError as exc:
        parser.error(str(exc))

    input_files = natsorted(input_dir.glob("*.txt"), key=lambda p: p.name)
    if not input_files:
        parser.error(f"No .txt files found in {input_dir}")

    results_dir = output_dir / "results"
    solutions_dir = output_dir / "solutions"
    logs_dir = output_dir / "logs"
    for folder in (results_dir, solutions_dir, logs_dir):
        folder.mkdir(parents=True, exist_ok=True)

    summary_rows = []

    for index, input_file in enumerate(input_files, start=1):
        started = time.perf_counter()
        stem = input_file.stem
        log_path = logs_dir / f"{stem}_copt.log"

        try:
            graph = read_ising_graph(input_file)
            # Suppress COPT's license banner and multi-line solver output.
            with silence_native_output():
                cut_value, solution = solve_maxcut(graph, log_path)

            elapsed = time.perf_counter() - started
            (results_dir / f"{stem}.txt").write_text(
                f"{cut_value:.15g}\n", encoding="utf-8"
            )
            (solutions_dir / f"{stem}.txt").write_text(
                f"{solution}\n", encoding="utf-8"
            )

            summary_rows.append({
                "file": input_file.name,
                "vertices": graph.number_of_nodes(),
                "edges": graph.number_of_edges(),
                "weighted_cut_value": f"{cut_value:.15g}",
                "binary_solution": solution,
                "runtime_seconds": f"{elapsed:.6f}",
                "status": "SUCCESS",
                "error": "",
            })
            print(
                f"[{index}/{len(input_files)}] {input_file.name} | "
                f"SUCCESS | cut={cut_value:.15g} | time={elapsed:.3f}s",
                flush=True,
            )

        except Exception as exc:
            elapsed = time.perf_counter() - started
            summary_rows.append({
                "file": input_file.name,
                "vertices": "",
                "edges": "",
                "weighted_cut_value": "",
                "binary_solution": "",
                "runtime_seconds": f"{elapsed:.6f}",
                "status": "FAILED",
                "error": repr(exc),
            })
            print(
                f"[{index}/{len(input_files)}] {input_file.name} | "
                f"FAILED | {type(exc).__name__}: {exc} | time={elapsed:.3f}s",
                flush=True,
            )

    summary_file = output_dir / "batch_summary.csv"
    columns = [
        "file", "vertices", "edges", "weighted_cut_value",
        "binary_solution", "runtime_seconds", "status", "error",
    ]
    with summary_file.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=columns)
        writer.writeheader()
        writer.writerows(summary_rows)


if __name__ == "__main__":
    main()
