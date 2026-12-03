# CO₂ injection windows: an exact buffer and throughput screen

**A scheduling result with synthetic examples, not a storage design or project forecast.** Two capture-and-storage chains with identical total capture and identical total injection capacity can deliver materially different quantities. The order of outages matters.

| Repeating eight-slot schedule | Potential capture | Injection capacity | Minimum buffer for full delivery | Maximum delivery with a 5 t buffer |
|---|---:|---:|---:|---:|
| Four consecutive off slots, then four on | 40 t | 40 t | 20 t | 25 t |
| Off and on alternate | 40 t | 40 t | 5 t | 40 t |
| Two off, two on, repeated | 40 t | 40 t | 10 t | 30 t |

Capture is 5 t every slot; each on slot can accept up to 10 t. The first schedule strands **37.5% of potential capture** with the small buffer, even though aggregate injection capacity is adequate. The last schedule has two separate missed-delivery windows, so checking only the single worst one understates the shortfall.

## Model and exact certificate

For slot i, let a_i be the mass of CO₂ available at the handoff, s_i the maximum mass the downstream chain can accept in that slot, and B the capacity for inventory held **between** slots. Use consistent mass units (e.g. kg or tonnes per slot, not a rate). Capture and service may meet within the slot; instant sequencing, ramping, and additional capacity limits are not modeled. Assume lossless carryover, freely divisible flow, optional curtailment at the handoff, and a repeating schedule with equal starting and ending inventory. This is a steady-periodic screen, not a first-period forecast with a mandatory empty buffer.

Build a directed graph with a source, a sink, and one vertex per slot. Source→i has capacity a_i, i→sink has capacity s_i, and i→i+1 (wrapping) has capacity B. Conservation at each slot is exactly the inventory balance; flow into the sink is delivered mass. A pure carry-around circulation can be removed without affecting delivery. The max-flow/min-cut theorem therefore gives the exact minimum shortfall L relative to A=Σa_i:

    L(B) = max over slot sets S of [ Σ_(i in S)(a_i−s_i) − B*k(S) ],

where k(S) counts edges crossing forward from S to its complement. Proof: the cut has capacity Σ_(i outside S) a_i + Σ_(i in S) s_i + B*k(S). Subtract this capacity from A and maximize. The empty set gives zero; the full set has k=0 and gives the all-period deficit. For a proper nonempty S, k counts its separate cyclic contiguous blocks. A maximizing set is a checkable certificate: exactly which collection of windows forces the shortfall.

**Full-delivery rule.** If Σa_i>Σs_i, no finite interim buffer can deliver all available CO₂ per repeat. Otherwise the minimum B equals the largest positive cumulative deficit Σ(a_i−s_i) over a single contiguous cyclic window, or zero. Necessity follows by taking that window alone. Sufficiency follows because every proper S is a disjoint union of such blocks, each with deficit at most B. The combined-window certificate is needed for the *amount* of loss when the buffer is undersized.

**If only the outage count is known.** With constant arrivals a, k off slots of zero capacity, and the other n−k slots each offering s≥a, the worst shortfall over all possible orderings is

    max(0, n*a − (n−k)*s, k*a − B).

Any proper nonempty cut contains at most k positive contributions of a and pays at least one charge B. The full and empty cuts impose the first two universal alternatives. A contiguous outage block attains the third term when 0<k<n; k=0 or k=n follow directly from the full/empty cuts. If totals suffice, the robust no-loss buffer is k*a. This formula does not justify assuming outages are randomly interspersed.

## How to use it

- Start with paired timestamped capture offers and actual allowable downstream acceptance, not capacity nameplates or monthly averages. Put the system boundary at the handoff; account for transport, well outages, and shared allocations in s_i if they can legitimately be represented as an exogenous capacity schedule. Check slot width against known sequence constraints.
- Compare a proposed buffer and an outage stress case. If even the idealized maximum delivered mass is below the project's contracted mass, the schedule or model assumptions must change. Do not interpret curtailed capture as vented CO₂ unless independently shown.
- This is a throughput bound only. Compression losses and emissions, intermediate storage design, well pressures, nonperiodic outages, metering, downstream leakage, additionality, and permanence are outside the model. Injection mass is not net atmospheric removal. The fixed schedule is deliberately synthetic; no field data or engineering specifications are implied.

## Reproduce

Python 3.10+, standard library only. Use integer mass units; rescale to kg for sub-tonne increments.

    python buffer.py
    python -m unittest -v

The cut calculation uses two linear-time dynamic programs (condition on first slot), reconstructing a maximizing set. Minimum full-delivery buffer uses maximum/minimum linear subarrays and their circular complement. Six tests include an independent enumeration of feasible integer inventory transitions over 250 random schedules and exhaustive small binary-outage permutations.

## Prior work

- [IEAGHG, Components of CCS Infrastructure: Interim CO₂ Holding Options](https://ieaghg.org/publications/2023-04%20Components%20of%20CCS%20Infrastructure%20-%20Interim%20CO2%20Holding%20Options.pdf), 2023, covers the purpose and practical use of interim holding.
- [Ford and Fulkerson, Maximal Flow Through a Network](https://doi.org/10.4153/CJM-1956-045-5), 1956, provides the underlying theorem.

Interim holding and network flow are established. This note supplies a small auditable scheduling model, a closed-form outage-order stress test, and cut certificates; it does not claim that applying flow models to CO₂ logistics is unprecedented.
