"""Schedule arrivals at exclusive blocks in deterministic order."""

import heapq

MAX_BLOCKS = 64
MAX_TRAINS = 128
MAX_TIME = 1_000_000_000


class ScheduleError(ValueError):
    pass


def _fields(value, expected, label):
    if not isinstance(value, dict) or set(value) != expected:
        raise ScheduleError(f"{label} requires only {', '.join(sorted(expected))}")


def _name(value, label):
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 64:
        raise ScheduleError(f"{label} must be a name of 1 to 64 characters without outer spaces")
    return value


def _time(value, label, minimum):
    if type(value) is not int or not minimum <= value <= MAX_TIME:
        raise ScheduleError(f"{label} must be an integer from {minimum} to {MAX_TIME}")
    return value


def simulate(manifest):
    """Return occupancy intervals and waits for one shared route.

    Every train follows the listed blocks in order. Each block's duration is
    the same for every train. Waiting takes place outside blocks in unlimited
    holding areas. Equal arrival times are resolved by train name.
    """
    _fields(manifest, {"blocks", "trains"}, "Schedule")
    raw_blocks, raw_trains = manifest["blocks"], manifest["trains"]
    if not isinstance(raw_blocks, list) or not 1 <= len(raw_blocks) <= MAX_BLOCKS:
        raise ScheduleError(f"Use 1 to {MAX_BLOCKS} blocks")
    if not isinstance(raw_trains, list) or len(raw_trains) > MAX_TRAINS:
        raise ScheduleError(f"Use a list of at most {MAX_TRAINS} trains")
    blocks, trains = [], []
    block_names, train_names = set(), set()
    for raw in raw_blocks:
        _fields(raw, {"name", "duration"}, "Block")
        name = _name(raw["name"], "Block name")
        if name in block_names:
            raise ScheduleError(f"Duplicate block {name}")
        block_names.add(name)
        blocks.append((name, _time(raw["duration"], "Block duration", 1)))
    for raw in raw_trains:
        _fields(raw, {"name", "release"}, "Train")
        name = _name(raw["name"], "Train name")
        if name in train_names:
            raise ScheduleError(f"Duplicate train {name}")
        train_names.add(name)
        trains.append((_time(raw["release"], "Train release", 0), name, 0))

    pending = trains[:]
    heapq.heapify(pending)
    available = [0] * len(blocks)
    records = []
    while pending:
        ready, train, index = heapq.heappop(pending)
        block, duration = blocks[index]
        enter = max(ready, available[index])
        leave = enter + duration
        available[index] = leave
        records.append({"train": train, "block": block, "ready": ready,
                        "enter": enter, "leave": leave, "wait": enter - ready})
        if index + 1 < len(blocks):
            heapq.heappush(pending, (leave, train, index + 1))

    order = {name: index for index, (name, _) in enumerate(blocks)}
    return sorted(records, key=lambda item: (item["enter"], order[item["block"]], item["train"]))
