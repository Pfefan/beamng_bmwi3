"""Shared helpers for the project's own JBeam tools (validator, drop test). Not BeamNG code."""
import re, json


def load(fn):
    """Parse a JBeam file: strip // comments and trailing commas, then strict JSON."""
    src = open(fn).read()
    src = re.sub(r'//[^\n]*', '', src)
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
