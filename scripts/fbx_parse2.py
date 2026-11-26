#!/usr/bin/env python3
"""Correct FBX 7.4 (7400) binary parser.

Fixes vs the old fbx_info.py:
  1. Sibling loop stops at the enclosing end_offset (old one ran away to EOF and
     duplicated every node many times).
  2. Children are read strictly inside the node's own [props_end, node_end) range.
  3. Object nodes are (uid:int64, name:string, class:string) — old code had name/uid swapped.
  4. Proper property reader for all FBX types incl. zlib arrays.

Node = {'name': str, 'props': [(code, value), ...], 'children': [Node]}
"""
import struct, zlib

PROP_SIZES = {'Y': 2, 'C': 1, 'I': 4, 'F': 4, 'D': 8, 'L': 8}
PROP_FMT = {'Y': 'h', 'C': 'B', 'I': 'i', 'F': 'f', 'D': 'd', 'L': 'q'}
ARR_FMT = {'f': 'f', 'i': 'i', 'd': 'd', 'l': 'q', 'b': 'B'}


def _read_array(code, raw, array_len):
    fmt = ARR_FMT[code]
    if array_len == 0:
        return []
    return list(struct.unpack(f'<{array_len}{fmt}', raw))


def read_props(data, cur, prop_end, count):
    props = []
    for _ in range(count):
        if cur >= prop_end:
            raise ValueError(f'property overrun at {cur:#x} (end {prop_end:#x})')
        t = data[cur]
        ch = chr(t)
        cur += 1
        if ch in PROP_SIZES:
            v = struct.unpack_from('<' + PROP_FMT[ch], data, cur)[0]
            props.append((ch, v))
            cur += PROP_SIZES[ch]
        elif ch in ARR_FMT:
            array_len, encoding, comp_len = struct.unpack_from('<III', data, cur)
            cur += 12
            raw = data[cur:cur + comp_len]
            cur += comp_len
            if encoding == 1:
                raw = zlib.decompress(raw)
            props.append((ch + 'a', _read_array(ch, raw, array_len)))
        elif ch in ('S', 'R'):
            slen = struct.unpack_from('<I', data, cur)[0]
            cur += 4
            b = data[cur:cur + slen]
            cur += slen
            if ch == 'S':
                props.append(('S', b.decode('utf-8', errors='replace')))
            else:
                props.append(('R', bytes(b)))
        else:
            raise ValueError(f'unknown property type {ch!r} ({t:#x}) at {cur - 1:#x}')
    if cur != prop_end:
        raise ValueError(f'property desync: consumed {cur:#x}, expected {prop_end:#x}')
    return props


def read_node_list(data, offset, end_offset, depth=0):
    """Read sibling nodes in [offset, end_offset). Stops on the 13-byte NULL record."""
    if depth > 64:
        raise ValueError('FBX nesting too deep')
    nodes = []
    while offset + 13 <= end_offset:
        n_end, n_nprops, n_plen, n_nlen = struct.unpack_from('<IIIB', data, offset)
        # NULL record terminates the sibling list
        if n_end == 0 and n_nprops == 0 and n_plen == 0 and n_nlen == 0:
            break
        # sanity: must be a plausible node header
        if n_end <= offset or n_end > end_offset or n_nlen > 200:
            break
        name = data[offset + 13: offset + 13 + n_nlen]
        # name must be printable ASCII (FBX node names are)
        if any(b < 0x20 or b > 0x7e for b in name):
            break
        name = name.decode('ascii')
        p_start = offset + 13 + n_nlen
        p_end = p_start + n_plen
        props = read_props(data, p_start, p_end, n_nprops) if n_nprops else []
        children = []
        if p_end < n_end:
            children = read_node_list(data, p_end, n_end, depth + 1)
        nodes.append({'name': name, 'props': props, 'children': children})
        offset = n_end
    return nodes


def parse_fbx(fn):
    with open(fn, 'rb') as f:
        data = f.read()
    magic = b'Kaydara FBX Binary  \x00\x1a\x00'
    if data[:23] != magic:
        raise ValueError('not a binary FBX file')
    version = struct.unpack_from('<I', data, 23)[0]
    # top-level: sections run to EOF; the footer after the last section is
    # rejected by the sanity checks in read_node_list
    top = read_node_list(data, 27, len(data))
    return version, top


def find_section(top, name):
    for n in top:
        if n['name'] == name:
            return n
    return None


class FBXDoc:
    """High-level view: objects by uid + connections + global settings."""

    def __init__(self, fn):
        self.fn = fn
        self.version, self.top = parse_fbx(fn)
        self.objects = {}          # uid -> {'type','name','class','node'}
        self.conn = []             # (ctype, child_uid, parent_uid, prop or None)
        obj_sec = find_section(self.top, 'Objects')
        if obj_sec:
            for c in obj_sec['children']:
                p = c['props']
                if len(p) >= 2 and c['name'] in (
                        'Model', 'Geometry', 'Material', 'Texture', 'Video',
                        'NodeAttribute', 'Deformer', 'Pose', 'AnimationStack',
                        'AnimationLayer', 'AnimationCurveNode', 'Constraint',
                        'CollectionExclusive'):
                    uid = p[0][1]          # int64 unique id
                    name = p[1][1] if p[1][0] == 'S' else str(p[1][1])
                    klass = p[2][1] if len(p) > 2 and p[2][0] == 'S' else ''
                    self.objects[uid] = {'type': c['name'], 'name': name,
                                         'class': klass, 'node': c, 'uid': uid}
        con_sec = find_section(self.top, 'Connections')
        if con_sec:
            for c in con_sec['children']:
                if c['name'] != 'C' or len(c['props']) < 3:
                    continue
                ctype = c['props'][0][1]
                child = c['props'][1][1]
                parent = c['props'][2][1]
                prop = c['props'][3][1] if len(c['props']) > 3 else None
                self.conn.append((ctype, child, parent, prop))
        # global settings
        self.global_settings = {}
        gs = find_section(self.top, 'GlobalSettings')
        if gs:
            for sub in gs['children']:
                if sub['name'] != 'Properties70':
                    continue
                for p in sub['children']:
                    if p['name'] != 'P' or not p['props']:
                        continue
                    pname = p['props'][0][1]
                    vals = [x[1] for x in p['props'][4:] if x[0] in ('D', 'I', 'L', 'F')]
                    self.global_settings[pname] = vals[0] if len(vals) == 1 else vals

    # -------- graph helpers --------
    def children_of(self, uid):
        """OO connections where uid is the parent, in file order."""
        return [(c, p) for (t, c, p, _) in self.conn if t == 'OO' and p == uid]

    def parent_of(self, uid):
        for (t, c, p, _) in self.conn:
            if t == 'OO' and c == uid:
                return p
        return None

    def by_type(self, t):
        return [o for o in self.objects.values() if o['type'] == t]


if __name__ == '__main__':
    import sys
    version, top = parse_fbx(sys.argv[1])
    print(f'version {version}')
    for n in top:
        print(f'  {n["name"]:24s} props={len(n["props"])} children={len(n["children"])}')
