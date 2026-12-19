"""Shared helpers for the project's own JBeam tools (validator, drop test). Not BeamNG code."""
import re, json


def load(fn):
    """Parse a JBeam file: strip // comments and trailing commas, then strict JSON."""
    src = open(fn).read()
    src = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*', lambda m: m.group(0) if m.group(0).startswith('"') else '', src)
    src = re.sub(r',(\s*[\]\}])', r'\1', src)
    return json.loads(src)


def load_pc(fn):
    """Return the slotType -> part map of a .pc config (empty dict if fn is None)."""
    return load(fn).get('parts', {}) if fn else {}


def walk_chain(parts, overrides=None, on_error=print):
    """Part names reached from the single slotType "main" part, following slot defaults unless a
    .pc override picks another part for that slot type ("" = slot left empty)."""
    overrides = overrides or {}
    mains = [n for n, p in parts.items() if p.get('slotType') == 'main']
    if len(mains) != 1:
        on_error(f'expected exactly one main part, got {mains}')
        return []
    chain = []

    def walk(n):
        chain.append(n)
        for r in parts[n].get('slots', [])[1:]:
            if not isinstance(r, list):
                continue
            typ, dflt = r[0], r[1]
            chosen = overrides.get(typ, dflt)
            if chosen == '':
                continue
            if chosen not in parts:
                on_error(f'slot {typ} of {n}: part {chosen} not found')
                continue
            if parts[chosen].get('slotType') != typ:
                on_error(f'slot {typ} of {n}: part {chosen} has slotType {parts[chosen].get("slotType")}')
            walk(chosen)
    walk(mains[0])
    for typ, part in overrides.items():
        if part and part not in chain:
            on_error(f'config picks {part} for slot {typ}, but that slot is not in the resolved chain')
    return chain


def iter_rows(part, section, opts_index):
    """Yield (row, options) for every data row of a JBeam table section. Dict rows update the running option
    state (as JBeam does); a dict at row[opts_index] overrides it for that row only."""
    state = {}
    for row in part.get(section, [])[1:]:
        if isinstance(row, dict):
            state.update(row)
            continue
        options = dict(state)
        if len(row) > opts_index and isinstance(row[opts_index], dict):
            options.update(row[opts_index])
        yield row, options


def number(value, default):
    """JBeam numeric option -> float ("FLT_MAX" and missing values included)."""
    if value == 'FLT_MAX':
        return float('inf')
    if value == '-FLT_MAX':
        return float('-inf')
    return float(value) if isinstance(value, (int, float)) else default


def load_vehicle(files, pc=None, on_error=print):
    """Resolve the slot chain over the given JBeam files and collect its physics network.
    Returns dict(chain, nodes={name: (xyz, options)}, beams=[(a, b, options)], wheels=[(row, options)])."""
    parts = {}
    for fn in files:
        parts.update(load(fn))
    chain = walk_chain(parts, load_pc(pc), on_error)
    nodes, beams, wheels = {}, [], []
    for name in chain:
        part = parts[name]
        for row, options in iter_rows(part, 'nodes', 4):
            nodes[row[0]] = (tuple(row[1:4]), options)
        for section in ('beams', 'hydros'):
            for row, options in iter_rows(part, section, 2):
                beams.append((row[0], row[1], options))
        for row, options in iter_rows(part, 'pressureWheels', 8):
            wheels.append((row, options))
    return dict(chain=chain, parts=parts, nodes=nodes, beams=beams, wheels=wheels)
