# Trackloom plan

Build an offline dispatch simulator for fictional rail networks. The core is a discrete event engine that keeps train positions, occupied blocks, reservations and dispatch decisions consistent through disruption and restart. The current line schedule is only a small reference for exclusive occupancy.

## Occupancy and dispatch

Represent junctions, directed blocks, platform capacity and train length. Separate reserving a path from occupying it. A train must not release a block until its rear clears it, and no conflicting movement may reserve or occupy the same protected section.

Add timetables, dwell times, priorities and rerouting after closures. Reservations need a defined ordering and cancellation rule. Detect circular waits, explain the blocked movements and test whether a proposed resolution preserves occupancy and route continuity. Keep a simple dispatcher for comparison with later policies.

## Event history and recovery

Define an ordering for simultaneous events and keep simulated time separate from wall time. Save the event queue, train state, reservations and random generator state together. Checkpoint recovery must reproduce the same event trace as uninterrupted execution. An edit must identify the revision it changes; late worker results cannot attach to another network revision.

Add a browser interface served locally with bundled assets. Show train positions, waits, closures and dispatch reasons using fictional tracks. It must run without a GPU, sound, network access or a native desktop toolkit.

## Qualification targets

- Use generated networks with 20,000 blocks, 5,000 trains and one million processed events while keeping total application memory below 2 GiB, including workers and the browser.
- For a fixed generated network of 20,000 blocks and 40,000 directed links with 5,000 scheduled trains, run 100 seeded single block closures. Measure from accepting each edit through recomputing and publishing a consistent dispatch plan for that revision. The target is a 95th percentile of at most two seconds, excluding drawing but including worker queue time. Disclose hardware, seeds, affected trains and whether caches are warm.
- Never double book an exclusive block. Check every reservation and occupancy interval independently, including cancellations, train tails and simultaneous events.
- Preserve route continuity and train ordering constraints. Independently enumerate feasible schedules on small networks and check the engine's accepted schedules against them.
- Require restart traces to match uninterrupted traces, and compare incremental dispatch after an edit with a fresh run from the same checkpoint and event inputs.

These are future, unmeasured targets. The starter has no network dispatcher or recovery system. No claim is made that every timetable is feasible or every disruption can be resolved within the target time.

Use a recorded proposed machine profile of four logical cores and 16 GiB RAM. Count all application processes toward the memory cap. This does not assume every hosted desktop has that hardware. Freeze the generated corpus and edit sequence before comparing dispatchers. Include a feasible disruption subset with known alternate routes. Compare completed journeys, total weighted delay and unresolved trains against the same fixed reference dispatcher under the same decision budget. Holding every train indefinitely cannot pass as a successful disruption response.

Start by making the current interval trace a reference fixture, then add finite train occupancy and junction reservations. Build disruption handling and checkpoint replay against those invariants before adding the interface or large workloads. All networks, schedules and incident inputs remain fictional; this is not a real railway control or safety certification system.
