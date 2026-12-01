# Trackloom

A beginning for an offline railway operations simulator in Python.

The starter schedules trains across one sequence of exclusive blocks. Each block has a fixed traversal duration. Trains wait when a block is occupied, and the output records their entry, departure and waiting times.

## Run

Use Python 3.11 or newer from this folder. There are no runtime dependencies.

```sh
python -m trackloom examples/line.json
python -m unittest discover -s tests -v
```

Time is an integer count in one unit chosen for the whole schedule. Arrivals at the same time are ordered by train name. Occupancy includes entry and excludes departure, so another train may enter at the exact departure time. Output is JSON sorted by entry time, block order and train name.

## Limits

Every train travels through the same blocks in the same direction. Waiting happens in imaginary holding areas with unlimited space outside the blocks. This does not model trains holding an earlier block while waiting for the next one.

There are no junctions, moving trains of finite length, rerouting, signal logic, deadlock handling, checkpoints or editor. Inputs are limited to 64 blocks and 128 trains. Durations are positive integers and release times are nonnegative integers, each at most one billion. Those are input limits, not measured capacity claims.

The example is fictional. The [plan](docs/plan.md) describes the larger dispatch engine and its checks. The code runs offline on the CPU and does not control real railways.
