"""A small linear-programming economic dispatch engine.

This mirrors the "transport model" that PyPSA's simple electricity market examples use:
buses connected by *controllable* links with a capacity limit (like an NTC/HVDC line —
no impedance, no Kirchhoff voltage law, just "up to K MW can flow this way"). It is built
entirely on ``scipy.optimize.linprog`` (bundled with SciPy, no commercial solver, no PyPSA
dependency) so the app stays self-contained and installable with `pip install -r
requirements.txt` alone.

The model, for every snapshot t:
    minimise      sum_i  marginal_cost_i * g_{i,t}
    subject to    for every bus b:  (generation + storage discharge + net link inflow
                                      - storage charge) at b, snapshot t  =  load at b, t
                  0 <= g_{i,t} <= p_max_pu_{i,t} * p_nom_i        (generators)
                  -p_nom_l <= f_{l,t} <= p_nom_l                  (bidirectional links)
                  0 <= charge/discharge <= p_nom_u                (storage power)
                  0 <= soc_{u,t} <= max_hours_u * p_nom_u          (storage energy)
                  soc_{u,t} = soc_{u,t-1} + eff*charge - discharge/eff   (storage continuity)

The dual (shadow price) of each bus/snapshot's power-balance equation is exactly the
locational marginal price at that bus in that hour — the same quantity PyPSA reports as
``network.buses_t.marginal_price``.
"""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.optimize import linprog


@dataclass
class Generator:
    name: str
    bus: str
    p_nom: float
    marginal_cost: float
    p_max_pu: object = 1.0  # float, or a list/array with one entry per snapshot
    p_min_pu: object = 0.0  # float, or a list/array — set to -1 to model a price-sensitive
    # "negative generator" load (PyPSA's trick: p_max_pu=0, p_min_pu=-1, marginal_cost =
    # willingness-to-pay -- the LP will "produce" a negative amount, i.e. consume, exactly
    # when doing so is worth at least its stated cost).
    color: str = "#64748b"


@dataclass
class Load:
    name: str
    bus: str
    p_set: object  # float, or a list/array with one entry per snapshot


@dataclass
class Link:
    name: str
    bus0: str
    bus1: str
    p_nom: float
    bidirectional: bool = True


@dataclass
class StorageUnit:
    name: str
    bus: str
    p_nom: float
    max_hours: float
    efficiency: float = 1.0
    color: str = "#0ea5e9"


@dataclass
class Network:
    buses: list
    snapshots: list = field(default_factory=lambda: [0])
    generators: list = field(default_factory=list)
    loads: list = field(default_factory=list)
    links: list = field(default_factory=list)
    storage_units: list = field(default_factory=list)

    def add_generator(self, *args, **kwargs):
        self.generators.append(Generator(*args, **kwargs))

    def add_load(self, *args, **kwargs):
        self.loads.append(Load(*args, **kwargs))

    def add_link(self, *args, **kwargs):
        self.links.append(Link(*args, **kwargs))

    def add_storage_unit(self, *args, **kwargs):
        self.storage_units.append(StorageUnit(*args, **kwargs))


def _as_series(value, n):
    if np.isscalar(value):
        return np.full(n, float(value))
    arr = np.asarray(value, dtype=float)
    assert len(arr) == n, "time-varying value must have one entry per snapshot"
    return arr


def solve(net: Network) -> dict:
    """Solve the LP for every snapshot jointly (storage links snapshots together).

    Returns a dict with pandas objects, deliberately named to echo PyPSA's own result
    accessors:
        generators_t   -- DataFrame, index=snapshots, columns=generator names
        storage_p_t    -- DataFrame, net storage dispatch (+discharge / -charge)
        storage_soc_t  -- DataFrame, state of charge
        links_t        -- DataFrame, flow bus0->bus1 (+) or bus1->bus0 (-)
        marginal_price -- DataFrame, index=snapshots, columns=bus names
        objective      -- float, total system cost
        status         -- "optimal" or a solver message if it failed
    """
    T = len(net.snapshots)
    gens = net.generators
    stores = net.storage_units
    links = net.links

    # ---- variable layout ----
    # order: [gen_0_t0..gen_0_tT-1, gen_1_t0.., ...] then storage charge, discharge, soc, then links
    idx = {}
    n_vars = 0

    def alloc(key, count):
        nonlocal n_vars
        idx[key] = (n_vars, n_vars + count)
        n_vars += count

    for g in gens:
        alloc(("gen", g.name), T)
    for u in stores:
        alloc(("charge", u.name), T)
        alloc(("discharge", u.name), T)
        alloc(("soc", u.name), T)
    for l in links:
        alloc(("link", l.name), T)

    c = np.zeros(n_vars)
    lb = np.zeros(n_vars)
    ub = np.zeros(n_vars)

    gen_avail = {}
    for g in gens:
        s, e = idx[("gen", g.name)]
        p_max_pu = _as_series(g.p_max_pu, T)
        p_min_pu = _as_series(g.p_min_pu, T)
        avail = p_max_pu * g.p_nom
        gen_avail[g.name] = avail
        lb[s:e] = p_min_pu * g.p_nom
        ub[s:e] = avail
        c[s:e] = g.marginal_cost

    for u in stores:
        s, e = idx[("charge", u.name)]
        lb[s:e], ub[s:e] = 0.0, u.p_nom
        s, e = idx[("discharge", u.name)]
        lb[s:e], ub[s:e] = 0.0, u.p_nom
        s, e = idx[("soc", u.name)]
        lb[s:e], ub[s:e] = 0.0, u.p_nom * u.max_hours

    for l in links:
        s, e = idx[("link", l.name)]
        lb[s:e] = -l.p_nom if l.bidirectional else 0.0
        ub[s:e] = l.p_nom

    # ---- equality constraints ----
    A_rows = []
    b_rows = []
    row_labels = []  # (bus, t) for power balance rows, or ("soc", name, t) for storage

    load_by_bus = {b: np.zeros(T) for b in net.buses}
    for ld in net.loads:
        load_by_bus[ld.bus] += _as_series(ld.p_set, T)

    for t in range(T):
        for b in net.buses:
            row = np.zeros(n_vars)
            for g in gens:
                if g.bus == b:
                    s, _ = idx[("gen", g.name)]
                    row[s + t] = 1.0
            for u in stores:
                if u.bus == b:
                    sc, _ = idx[("charge", u.name)]
                    sd, _ = idx[("discharge", u.name)]
                    row[sc + t] = -1.0
                    row[sd + t] = 1.0
            for l in links:
                sflow, _ = idx[("link", l.name)]
                if l.bus0 == b:
                    row[sflow + t] = -1.0  # flow defined bus0->bus1; leaving bus0
                if l.bus1 == b:
                    row[sflow + t] = 1.0  # arriving at bus1
            A_rows.append(row)
            b_rows.append(load_by_bus[b][t])
            row_labels.append(("balance", b, t))

    for u in stores:
        sc, _ = idx[("charge", u.name)]
        sd, _ = idx[("discharge", u.name)]
        ss, _ = idx[("soc", u.name)]
        eff = u.efficiency
        for t in range(T):
            row = np.zeros(n_vars)
            row[ss + t] = 1.0
            if t == 0:
                rhs = 0.0  # start empty
            else:
                row[ss + t - 1] = -1.0
                rhs = 0.0
            row[sc + t] += -eff
            row[sd + t] += 1.0 / eff
            A_rows.append(row)
            b_rows.append(rhs)
            row_labels.append(("soc", u.name, t))

    A_eq = np.array(A_rows)
    b_eq = np.array(b_rows)
    bounds = list(zip(lb, ub))

    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")

    out = {"status": "optimal" if res.success else (res.message or "infeasible")}
    if not res.success:
        out.update(
            generators_t=pd.DataFrame(index=net.snapshots),
            storage_p_t=pd.DataFrame(index=net.snapshots),
            storage_soc_t=pd.DataFrame(index=net.snapshots),
            links_t=pd.DataFrame(index=net.snapshots),
            marginal_price=pd.DataFrame(index=net.snapshots, columns=net.buses),
            objective=float("nan"),
            gen_avail={k: v for k, v in gen_avail.items()},
        )
        return out

    x = res.x

    gen_t = {}
    for g in gens:
        s, e = idx[("gen", g.name)]
        gen_t[g.name] = x[s:e]
    generators_t = pd.DataFrame(gen_t, index=net.snapshots)

    storage_p, storage_soc = {}, {}
    for u in stores:
        sc, _ = idx[("charge", u.name)]
        sd, _ = idx[("discharge", u.name)]
        ss, _ = idx[("soc", u.name)]
        storage_p[u.name] = x[sd:sd + T] - x[sc:sc + T]
        storage_soc[u.name] = x[ss:ss + T]
    storage_p_t = pd.DataFrame(storage_p, index=net.snapshots)
    storage_soc_t = pd.DataFrame(storage_soc, index=net.snapshots)

    links_t = {}
    for l in links:
        s, e = idx[("link", l.name)]
        links_t[l.name] = x[s:e]
    links_t = pd.DataFrame(links_t, index=net.snapshots)

    # marginal prices: dual of the "balance" rows, in the order we appended them
    marginals = res.eqlin.marginals
    price = {b: np.zeros(T) for b in net.buses}
    for row, lbl in zip(marginals, row_labels):
        if lbl[0] == "balance":
            _, b, t = lbl
            price[b][t] = row
    marginal_price = pd.DataFrame(price, index=net.snapshots)

    return dict(
        status="optimal",
        generators_t=generators_t,
        storage_p_t=storage_p_t,
        storage_soc_t=storage_soc_t,
        links_t=links_t,
        marginal_price=marginal_price,
        objective=float(res.fun),
        gen_avail=gen_avail,
    )
