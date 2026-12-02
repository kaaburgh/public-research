#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run independent Windows dGPU experiments; strict parsing also works offline."""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import platform
import random
import statistics
import subprocess
import sys
from pathlib import Path

FIELDS = 'block,heap,pattern,mib,threads,steps,logical_loads,gpu_ms,wall_ms,local_used,local_budget,nonlocal_used,nonlocal_budget'.split(',')
PATTERNS = ('dependent', 'shared', 'sequential')
REQUIRED = {'DEFAULT', 'CUSTOM_L0_WRITE_BACK'}
OPTIONAL = {'GPU_UPLOAD'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_samples(stdout, stderr, status, shape, blocks):
    require(status == 0, f'nonzero exit {status}')
    require(stderr.count('COMPLETE; every dispatch matched CPU oracle') == 1, 'missing completion marker')
    require('software=0' in stderr and 'debug=0' in stderr, 'not a normal hardware run')
    require('FAILED:' not in stderr and 'SKIP mandatory L0' not in stderr, 'failed or skipped required path')
    reader = csv.DictReader(io.StringIO(stdout))
    require(reader.fieldnames == FIELDS, 'unexpected CSV schema')
    rows = {}
    for r in reader:
        require(set(r) == set(FIELDS) and all(v is not None for v in r.values()), 'malformed row')
        block, mib, threads, steps, loads = (int(r[k]) for k in ('block','mib','threads','steps','logical_loads'))
        heap, pattern = r['heap'], r['pattern']
        require(0 <= block < blocks and (mib,threads,steps) == shape and loads == threads*steps, 'wrong shape')
        require(heap in REQUIRED|OPTIONAL and pattern in PATTERNS, 'unknown heap or pattern')
        gpu, wall = float(r['gpu_ms']), float(r['wall_ms'])
        require(math.isfinite(gpu) and math.isfinite(wall) and 0 < gpu <= 500 and wall > 0, 'invalid timing')
        lu, lb, nu, nb = (int(r[k]) for k in ('local_used','local_budget','nonlocal_used','nonlocal_budget'))
        require(min(lu,lb,nu,nb) >= 0 and lb-lu >= 256*(1<<20), 'budget gate failed')
        key = (block,heap,pattern)
        require(key not in rows, 'duplicate cell')
        rows[key] = (gpu,wall)
    heaps = {key[1] for key in rows}
    require(REQUIRED <= heaps <= REQUIRED|OPTIONAL, 'required heap missing')
    require(set(rows) == {(b,h,p) for b in range(blocks) for h in heaps for p in PATTERNS}, 'incomplete matrix')
    require(('GPU_UPLOAD' not in heaps) == ('SKIP GPU_UPLOAD:' in stderr), 'GPU_UPLOAD status ambiguous')
    return rows


def summary(rows):
    heaps = sorted({key[1] for key in rows})
    blocks = sorted({key[0] for key in rows})
    out = {}
    for pattern in PATTERNS:
        out[pattern] = {}
        for heap in heaps:
            vals = [rows[b,heap,pattern][0] for b in blocks]
            ratios = [rows[b,heap,pattern][0]/rows[b,'DEFAULT',pattern][0] for b in blocks]
            out[pattern][heap] = {'median_gpu_ms':statistics.median(vals), 'min_gpu_ms':min(vals), 'max_gpu_ms':max(vals), 'median_paired_ratio_to_default':statistics.median(ratios)}
    return out


def fixture():
    lines = [','.join(FIELDS)]
    for b in range(6):
        for h in sorted(REQUIRED):
            for p in PATTERNS:
                lines.append(f'{b},{h},{p},1,256,16,4096,{2 if h=="DEFAULT" else 8},10,1073741824,4294967296,0,4294967296')
    return '\n'.join(lines)+'\n', 'software=0 debug=0\nSKIP GPU_UPLOAD: build option disabled\nCOMPLETE; every dispatch matched CPU oracle\n'


def self_test():
    a,b = fixture()
    result = parse_samples(a,b,0,(1,256,16),6)
    require(len(result)==36, 'wrong fixture count')
    require(summary(result)['dependent']['CUSTOM_L0_WRITE_BACK']['median_paired_ratio_to_default']==4, 'wrong ratio')
    variants = [(a,b,1),(a,b.replace('COMPLETE;','MISSING;'),0),(a,b.replace('software=0','software=1'),0),(a,b.replace('debug=0','debug=1'),0),(a,b.replace('SKIP GPU_UPLOAD:','UNKNOWN'),0),(a.splitlines()[0]+'\n',b,0),('\n'.join(a.splitlines()[:-1])+'\n',b,0),(a+a.splitlines()[-1]+'\n',b,0),(a.replace(',4096,',',4095,',1),b,0),(a.replace(',10,',',nan,',1),b,0),(a.replace(',1073741824,4294967296,',',4294967296,4294967296,',1),b,0),(a.replace('CUSTOM_L0_WRITE_BACK','OTHER',1),b,0)]
    for i,(x,y,z) in enumerate(variants):
        try:
            parse_samples(x,y,z,(1,256,16),6)
        except ValueError:
            continue
        raise AssertionError(f'bad fixture {i} accepted')
    print(f'{len(variants)+2} parser/summary checks passed')


def run(args):
    require(os.name=='nt', 'hardware runner requires Windows')
    exe = args.exe.resolve(strict=True)
    require(exe.is_file(), 'executable not found')
    require(0 <= args.adapter < 256 and 6 <= args.blocks <= 40 and 2 <= args.repeats <= 10, 'invalid arguments')
    out = args.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    env = {k:v for k,v in os.environ.items() if k.upper()!='LOCALITY_DEBUG'}
    metadata = {'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'platform':platform.platform(),'adapter':args.adapter,'blocks':args.blocks,'repeats':args.repeats,'notes':args.notes,'seed':1592594996,'shape_order':[]}
    shapes = [(m,t,s) for m in (1,4,16,64) for t,s in ((256,16),(2048,128))]
    rng = random.Random(metadata['seed'])
    plan=[]
    for repeat in range(args.repeats):
        order=shapes.copy();rng.shuffle(order)
        plan.extend((repeat,shape) for shape in order)
    metadata['shape_order']=plan
    (out/'metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    def execute(name,command,extra_env=None):
        # Record raw output even on failure. Never continue after timeout/nonzero exit.
        try:
            proc=subprocess.run([str(exe),*command],env={**env,**(extra_env or {})},capture_output=True,timeout=300,check=False)
        except subprocess.TimeoutExpired as e:
            (out/(name+'.stdout')).write_bytes(e.stdout or b'')
            (out/(name+'.stderr')).write_bytes(e.stderr or b'')
            raise
        (out/(name+'.stdout')).write_bytes(proc.stdout)
        (out/(name+'.stderr')).write_bytes(proc.stderr)
        return proc.returncode,proc.stdout.decode('utf-8',errors='strict'),proc.stderr.decode('utf-8',errors='strict')
    status,stdout,stderr=execute('ownership',['--ownership',str(args.adapter)],{'LOCALITY_DEBUG':'1'} if args.debug_validation else None)
    require(status==0 and 'OWNERSHIP CORRECTNESS COMPLETE' in stdout,'native ownership check failed')
    require('software=0' in stderr,'native ownership selected software')
    # Small hardware smoke with same output/parser gates before larger runs.
    shape=(1,256,16)
    status,stdout,stderr=execute('hardware-smoke',[str(args.adapter),*map(str,shape),'6'])
    parse_samples(stdout,stderr,status,shape,6)
    summaries=[]
    for i,(repeat,shape) in enumerate(plan):
        name=f'{i:03d}-r{repeat}-{shape[0]}MiB-{shape[1]}t-{shape[2]}s'
        status,stdout,stderr=execute(name,[str(args.adapter),*map(str,shape),str(args.blocks)])
        results=parse_samples(stdout,stderr,status,shape,args.blocks)
        summaries.append({'name':name,'repeat':repeat,'shape':shape,'summary':summary(results)})
        # Partial results remain explicit; only a separate completion marker marks all runs complete.
        (out/'summary.json').write_text(json.dumps(summaries,indent=2),encoding='utf-8')
        print(name,'validated',flush=True)
    (out/'COMPLETE.json').write_text(json.dumps({'runs':len(plan),'status':'complete'},indent=2),encoding='utf-8')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--self-test',action='store_true')
    p.add_argument('--exe',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--adapter',type=int,default=0);p.add_argument('--blocks',type=int,default=8)
    p.add_argument('--repeats',type=int,default=2);p.add_argument('--notes',default='')
    p.add_argument('--debug-validation',action='store_true',help='require installed D3D12 Graphics Tools for ownership check')
    a=p.parse_args()
    if a.self_test:self_test()
    else:
        require(a.exe is not None and a.output is not None,'--exe and --output required')
        run(a)


if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.TimeoutExpired) as e:
        print(f'FAILED: {e}',file=sys.stderr);sys.exit(1)
