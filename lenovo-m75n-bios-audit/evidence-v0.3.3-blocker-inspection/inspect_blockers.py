#!/usr/bin/env python3
"""Read-only inspection of the selection blockers recorded in an evidence v0.3.3 pilot receipt
(issues 'untracked_fv' and 'pad_file_data'). Python 3.10+, stdlib only; imports checker.py from --ev.

Writes to --meta (publishable: offsets, sizes, header fields, GUIDs, hashes, statistics; no firmware bytes):
  blocker_metadata.json, blocker_summary.txt, local_bytes_manifest.json
Writes to --bytes (local only, never commit): the enclosing FFS file of each blocker, byte-exact.

Usage: python3 inspect_blockers.py --ev <evidence-v0.3> --receipt <run-1 receipt.json>
                                   --rom-a <1.32> --rom-b <1.33> --meta <dir> --bytes <dir>
Exit: 0 inspected, 2 identity mismatch or receipt without blockers."""
import argparse, collections, hashlib, json, math, pathlib, sys, uuid

FS = {'8C8CE578-8A3D-4F1C-9935-896185C32DD3': 'FFS2', '5473C07A-3DCB-4DCA-BD6F-1E9689E7349A': 'FFS3',
      'FFF12B8D-7696-4C8B-A985-2747075B4F50': 'EFI_SYSTEM_NV_DATA_FV'}
TARGETS = {'SB-001': 'CC0F8A3F-3DEA-4376-9679-5426BA0A907E', 'SB-002': '9FE7DE69-0AEA-470A-B50A-139813649189',
           'SB-003': 'FBF95065-427F-47B3-8077-D13C60710998'}
GUIDS = {**{v: k for k, v in TARGETS.items()}, 'EE4E5898-3914-4259-9D6E-DC7BD79403CF': 'LZMA_SECTION', **{k: 'FS_' + v for k, v in FS.items()}}
SIGS = [b'_FVH', b'$PSP', b'$PL2', b'$BHD', b'$BL2', b'APCB', b'APOB', b'NVAR', b'PE\0\0', b'\xaa\x55\xaa\x55', b'$_IFLASH']
CAP = 64

def u(b, o, n): return int.from_bytes(b[o:o + n], 'little')
def g(b): return str(uuid.UUID(bytes_le=bytes(b))).upper()
def sha(b): return hashlib.sha256(b).hexdigest()
def a8(x): return (x + 7) & ~7

def ffs_header(b, o):
    if o < 0 or o + 24 > len(b): return None
    h = b[o:o + 24]
    return {'offset': o, 'guid': g(h[:16]), 'guid_name': GUIDS.get(g(h[:16])), 'type': h[18], 'attributes': h[19],
            'size': u(h, 20, 3), 'state': h[23], 'header_checksum_ok': (sum(h) - h[17] - h[23]) % 256 == 0}

def fv_header(b, o):
    if o < 0 or o + 56 > len(b) or b[o + 40:o + 44] != b'_FVH': return None
    n, hl = u(b, o + 32, 8), u(b, o + 48, 2)
    ok = 56 <= hl <= n and hl % 2 == 0 and o + hl <= len(b) and sum(u(b, i, 2) for i in range(o, o + hl, 2)) % 65536 == 0
    d = {'offset': o, 'zero_vector_zero': not any(b[o:o + 16]), 'fs_guid': g(b[o + 16:o + 32]), 'fs_name': FS.get(g(b[o + 16:o + 32])),
         'fv_length': n, 'fits_in_buffer': o + n <= len(b), 'attributes': hex(u(b, o + 44, 4)), 'header_length': hl,
         'checksum_ok': ok, 'ext_header_offset': u(b, o + 52, 2), 'revision': b[o + 55], 'block_map': []}
    p = o + 56
    while p + 8 <= o + min(hl, 1024):
        c, s = u(b, p, 4), u(b, p + 4, 4); d['block_map'].append([c, s]); p += 8
        if c == s == 0: break
    e = d['ext_header_offset']
    if e and o + e + 20 <= len(b): d['ext_fv_name'], d['ext_header_size'] = g(b[o + e:o + e + 16]), u(b, o + e + 16, 4)
    return d

def sections(b, o, n):
    out, p = [], 0
    while p < n and len(out) < CAP:
        p = (p + 3) & ~3
        if p + 4 > n: break
        z, t = u(b, o + p, 3), b[o + p + 3]
        if z == 0xFFFFFF: out.append({'rel': p, 'type': t, 'extended_size': True}); break
        if z < 4 or p + z > n: out.append({'rel': p, 'type': t, 'size': z, 'malformed': True}); break
        s = {'rel': p, 'type': t, 'size': z}
        if t == 0x02 and z >= 24: s.update(guid=g(b[o + p + 4:o + p + 20]), guid_name=GUIDS.get(g(b[o + p + 4:o + p + 20])), data_offset=u(b, o + p + 20, 2), guided_attributes=u(b, o + p + 22, 2))
        if t == 0x17: s['fv'] = fv_header(b, o + p + 4)
        out.append(s); p += z
    return out

def walk_fv(b, o, limit=1000):
    """Top-level FFS files of the FV at o (no decompression). Independent of checker.py."""
    h = fv_header(b, o)
    if not h or not h['checksum_ok'] or h['fs_name'] not in ('FFS2', 'FFS3') or not h['fits_in_buffer']: return {'header': h, 'files': None}
    erase = 0xFF if int(h['attributes'], 16) & 0x800 else 0
    end, p, files, stop = o + h['fv_length'], a8(o + h['header_length']), [], 'end_of_volume'
    while p + 24 <= end:
        if all(x == erase for x in b[p:p + 24]): stop = 'erased_header'; break
        f = ffs_header(b, p)
        if f['size'] < 24 or p + f['size'] > end: f['stop'] = 'bad_size'; files.append(f); stop = 'bad_size'; break
        body = p + 24
        if f['type'] in (0x01, 0xF0):
            f['body_starts_with_fv'] = b[body + 40:body + 44] == b'_FVH'
            f['body_erased'] = all(x == erase for x in b[body:p + f['size']]) if f['type'] == 0xF0 else None
        elif 2 <= f['type'] <= 15: f['sections'] = sections(b, body, f['size'] - 24)
        files.append(f); p = a8(p + f['size'])
        if len(files) >= limit: stop = 'list_limit'; break
    return {'header': h, 'files': files, 'stop': stop}

def entropy(b):
    if not b: return 0.0
    c = collections.Counter(b); n = len(b)
    return round(-sum(v / n * math.log2(v / n) for v in c.values()), 3)

def scan(data, base):
    """Signature and structure scan of an opaque byte range. Offsets relative to the range; base = absolute start."""
    out = {'size': len(data), 'sha256': sha(data), 'count_ff': data.count(0xFF), 'count_00': data.count(0),
           'entropy_per_64k': [entropy(data[i:i + 65536]) for i in range(0, len(data), 65536)], 'signatures': {}, 'guid_hits': {}}
    for s in SIGS:
        hits, i = [], data.find(s)
        while i >= 0: hits.append(i); i = data.find(s, i + 1)
        out['signatures'][s.decode('latin-1').encode('unicode_escape').decode()] = {'count': len(hits), 'rel_offsets': hits[:CAP]}
    for gid, name in GUIDS.items():
        pat, hits, i = uuid.UUID(gid).bytes_le, [], -1
        while (i := data.find(pat, i + 1)) >= 0: hits.append(i)
        if hits: out['guid_hits'][name] = {'count': len(hits), 'rel_offsets': hits[:CAP]}
    out['fv_headers'] = [h for h in (fv_header(data, i - 40) for i in out['signatures']['_FVH']['rel_offsets']) if h]
    cand = []
    for i in range(0, len(data) - 24, 8):
        h = data[i:i + 24]; z = u(h, 20, 3)
        if (h[18] in range(1, 16) or h[18] == 0xF0) and 24 <= z <= len(data) - i and (sum(h) - h[17] - h[23]) % 256 == 0 and any(h[:16]) and h[:16] != b'\xff' * 16:
            cand.append({'rel': i, 'guid': g(h[:16]), 'type': h[18], 'size': z})
    out['ffs_header_candidates_8_aligned'] = {'count': len(cand), 'first': cand[:CAP]}
    return out

def run_checker(ev, fvbytes):
    sys.path.insert(0, str(ev))
    import checker
    try:
        c = checker.Checker(fvbytes, list(TARGETS.values())).run([{'offset': 0, 'size': len(fvbytes), 'kind': 'fv'}])
    except checker.Invalid as e:
        return {'error': e.diagnostic()}
    res = {'coverage': c.coverage(), 'issues': c.issues[:CAP], 'opaque_reasons': dict(collections.Counter(x['reason'] for x in c.opaque)),
           'leaf_kinds': dict(collections.Counter(x['kind'] for x in c.leaves)), 'streams': len(c.lineage), 'targets': {}}
    for tid, gid in TARGETS.items():
        p, s, why = c.select(gid)
        res['targets'][tid] = {'select_reason': why, 'counts': s['counts'],
                               'owners': [{'state': o['state'], 'stream': o['stream'], 'offset': o['offset'], 'raw_sha256': [q['sha256'] for q in o['raw']]} for o in s['owners']]}
    return res

def main():
    ap = argparse.ArgumentParser()
    for k in ('ev', 'receipt', 'rom-a', 'rom-b', 'meta', 'bytes'): ap.add_argument('--' + k, required=True)
    a = ap.parse_args()
    ev, meta, raw = pathlib.Path(a.ev).resolve(), pathlib.Path(a.meta), pathlib.Path(a.bytes)
    rc = json.loads(pathlib.Path(a.receipt).read_bytes())
    roms = {'a': pathlib.Path(a.rom_a).read_bytes(), 'b': pathlib.Path(a.rom_b).read_bytes()}
    report = {'tool': 'inspect_blockers.py', 'receipt_sha256': sha(pathlib.Path(a.receipt).read_bytes()), 'roles': {}}
    manifest, lines = [], []
    for role, rom in roms.items():
        if sha(rom) != rc['artifacts'][role]['sha256'] or rc['artifacts'][role]['sha256'] != rc['artifacts'][role]['expected_sha256']:
            print(f'IDENTITY_MISMATCH role {role}', file=sys.stderr); return 2
    meta.mkdir(parents=True, exist_ok=True); raw.mkdir(parents=True, exist_ok=True)
    for role, rom in roms.items():
        q = rc['diagnostics'][role]; R = {'rom_sha256': sha(rom), 'blockers': []}
        root_fvs = [x for x in q['root_regions'] if x['kind'] == 'fv']
        def containing_fv(o): return next((x for x in root_fvs if x['offset'] <= o < x['offset'] + x['size']), None)
        for iss in q['issues']:
            o, kind = iss['offset'], iss['reason']
            B = {'issue': iss}
            if iss['stream'] != 0: B['note'] = 'issue in a decompressed stream: not inspected by this tool'; R['blockers'].append(B); continue
            if kind == 'untracked_fv':
                leaf = next((x for x in q['uninterpreted_leaves'] if x['stream'] == 0 and x['offset'] <= o < x['offset'] + x['size']), None)
                B['enclosing_leaf'] = leaf
                file_off = leaf['offset'] - 24 if leaf and leaf['kind'] == 'raw_ffs_body' else None
                B['enclosing_ffs_file'] = ffs_header(rom, file_off) if file_off is not None else None
                B['fv'] = walk_fv(rom, o)
                n = B['fv']['header']['fv_length'] if B['fv']['header'] else 0
                if B['fv']['header'] and B['fv']['header']['checksum_ok'] and o + n <= len(rom):
                    B['fv_sha256'] = sha(rom[o:o + n])
                    B['nested_fv_scan'] = scan(rom[o:o + n], o)
                    B['checker_on_nested_fv'] = run_checker(ev, rom[o:o + n])
                    if leaf: B['leaf_tail_after_fv'] = scan(rom[o + n:leaf['offset'] + leaf['size']], o + n) if o + n < leaf['offset'] + leaf['size'] else None
            elif kind == 'pad_file_data':
                op = next((x for x in q['opaque'] if x['reason'] == 'pad_file_data' and x['stream'] == 0 and x['offset'] == o), None)
                file_off = o - 24; B['enclosing_ffs_file'] = ffs_header(rom, file_off)
                size = op['size'] if op else B['enclosing_ffs_file']['size'] - 24
                B['pad_data'] = scan(rom[o:o + size], o)
            else:
                B['note'] = 'issue kind not handled by this tool'; R['blockers'].append(B); continue
            fv = containing_fv(o)
            if fv:
                W = walk_fv(rom, fv['offset'])
                B['containing_root_fv'] = {'region': fv, 'header': W['header'], 'stop': W.get('stop'), 'file_count': len(W['files'] or []),
                                           'files': W['files']}
            f = B.get('enclosing_ffs_file')
            if f and f['header_checksum_ok'] and f['size'] >= 24:
                blob = rom[f['offset']:f['offset'] + f['size']]
                name = f"{role}_{kind}_{f['offset']:#x}.bin"; (raw / name).write_bytes(blob)
                manifest.append({'file': name, 'role': role, 'issue': kind, 'rom_offset': f['offset'], 'size': len(blob), 'sha256': sha(blob)})
            R['blockers'].append(B)
            fvh = B.get('fv', {}).get('header') if kind == 'untracked_fv' else None
            lines.append(f"{role} {kind} @{o:#x}: enclosing file {f and (f['guid'], hex(f['type']), f['size'])}" +
                         (f"; nested FV fs={fvh and fvh['fs_name'] or (fvh and fvh['fs_guid'])} len={fvh and fvh['fv_length']} files={len(B['fv']['files'] or [])}; checker targets="
                          f"{ {k: (v['select_reason'], v['counts']['data_valid']) for k, v in B.get('checker_on_nested_fv', {}).get('targets', {}).items()} or B.get('checker_on_nested_fv')}" if kind == 'untracked_fv' else
                          f"; pad data {B['pad_data']['size']} B, 0xFF {B['pad_data']['count_ff']}, sigs { {k: v['count'] for k, v in B['pad_data']['signatures'].items() if v['count']} }, guid hits { {k: v['count'] for k, v in B['pad_data']['guid_hits'].items()} }, FV headers {len(B['pad_data']['fv_headers'])}, FFS candidates {B['pad_data']['ffs_header_candidates_8_aligned']['count']}"))
        report['roles'][role] = R
    for kind in ('untracked_fv', 'pad_file_data'):
        h = [next((m['sha256'] for m in manifest if m['role'] == r and m['issue'] == kind), None) for r in ('a', 'b')]
        lines.append(f'{kind}: enclosing file identical in 1.32 and 1.33: {h[0] is not None and h[0] == h[1]}')
    (meta / 'blocker_metadata.json').write_text(json.dumps(report, indent=1, sort_keys=True))
    (meta / 'blocker_summary.txt').write_text('\n'.join(lines) + '\n')
    (meta / 'local_bytes_manifest.json').write_text(json.dumps(manifest, indent=1))
    print('\n'.join(lines)); return 0

if __name__ == '__main__':
    sys.exit(main())
