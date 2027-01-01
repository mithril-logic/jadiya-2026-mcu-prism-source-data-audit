#!/usr/bin/env python3
"""Reproduce the Prism source-data audit of Jadiya et al., EMBO J 2026.
Author: lordmaster (mithril-logic)
All row indices are zero-based and ranges are inclusive.
"""
import os, sys, re, json, glob, zipfile, io, csv, struct, math, collections, itertools
import hashlib, argparse, urllib.request, subprocess, tempfile, warnings
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
BASE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/"
SOURCES = {
    '41467_2019_11813_MOESM4_ESM.xlsx': ('c6435ad98dc68a55d954573eee6e725d548a06904b18efcd958375983087fdd4', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC6715724.1/41467_2019_11813_MOESM4_ESM.xlsx'),
    '44318_2026_809_MOESM10_ESM.zip': ('d5cc9897e189bb1f8960b61dbbe0cee18ccdcd43e6c650fef651939fc2573e12', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM10_ESM.zip'),
    '44318_2026_809_MOESM11_ESM.zip': ('558f8ff4b019ed063d1e0f59d1e915fafd157ff4c4b0bc9a9ecb753860ee5694', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM11_ESM.zip'),
    '44318_2026_809_MOESM12_ESM.zip': ('0f21b9de1abc4c56081375bf383eaa1741d540fb4b29f648209e6b7d61514614', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM12_ESM.zip'),
    '44318_2026_809_MOESM3_ESM.zip': ('61c3122d984f59311d18ae152cf0ce2b852d321547974fdb697f48cc656ba278', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM3_ESM.zip'),
    '44318_2026_809_MOESM4_ESM.zip': ('b673944f3f3fad2db3734f2f61c05b33559527d1e0aa205e7fb8b6c1467be961', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM4_ESM.zip'),
    '44318_2026_809_MOESM5_ESM.zip': ('3ccaf81412a489e2c9091a2578616c95a092609f576e015a601df59a9bbfaabf', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM5_ESM.zip'),
    '44318_2026_809_MOESM6_ESM.zip': ('b202ca8db7e5607184d8a6a2969232f2f44f8f95ead2729bf9c0242b6cab4e06', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM6_ESM.zip'),
    '44318_2026_809_MOESM7_ESM.zip': ('a00e16ffc2b6aca19075e811070248dd586daae8f66e86435b597941ee0a590a', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM7_ESM.zip'),
    '44318_2026_809_MOESM8_ESM.zip': ('282f2d8b5dc508392d0e25d4d12ab7078f606ba31e8cb993ec00015b35824e96', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM8_ESM.zip'),
    '44318_2026_809_MOESM9_ESM.zip': ('07ce79be09cbd58eea3056daa129c29ecfd0fa65da2b7888b7808d62ab96246d', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/44318_2026_809_MOESM9_ESM.zip'),
    'PMC13324160.1.pdf': ('b7d683c2d1f5678e85a1211e79c1e33f9e4118b5b9a768ff3bf9776908b0cbfb', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/PMC13324160.1.pdf'),
    'article.xml': ('4a8ec6eb64e8641892ad51493e431063e0e5c1bc56247a5b2ad638f6ea8aa324', 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13324160.1/PMC13324160.1.xml'),
}
checks = []

def check(name, condition):
    checks.append((name, bool(condition)))
    print(("PASS " if condition else "FAIL ") + name)
    if not condition:
        raise SystemExit("Check failed: " + name)

def fmt(v):
    return '%.7g' % v

def load_sources(args):
    if args.download:
        dirs = []
    elif args.sources:
        dirs = [Path(args.sources)]
    else:
        dirs = [ROOT / 'sources', ROOT / 'data', ROOT.parent / 'sources']
    out = {}
    for n, (h, url) in SOURCES.items():
        p = next((d / n for d in dirs if (d / n).is_file()), None)
        if p is not None:
            b = p.read_bytes()
            origin = 'local'
        else:
            req = urllib.request.Request(url, headers={'User-Agent': 'mithril-logic-source-data-audit'})
            with urllib.request.urlopen(req, timeout=120) as r:
                b = r.read()
            origin = 'downloaded'
        actual = hashlib.sha256(b).hexdigest()
        if actual != h:
            raise SystemExit(f'FAIL sha256 {n}: expected {h}, got {actual}')
        print(f'PASS sha256 {n} ({origin})')
        checks.append(('sha256 ' + n, True))
        out[n] = b
    return out

def extract_prism(src):
    files = {}
    def walk(data, prefix, depth=0):
        if depth > 10:
            raise ValueError('Archive nesting too deep')
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for info in z.infolist():
                name = info.filename
                if info.is_dir() or os.path.basename(name).startswith('._') or '__MACOSX/' in name:
                    continue
                low = name.lower()
                if low.endswith(('.pzfx', '.prism')):
                    files[prefix + '/' + name] = z.read(info)
                elif low.endswith('.zip'):
                    walk(z.read(info), prefix + '/' + name[:-4] + '_unz', depth + 1)
    for n in sorted(src):
        if n.endswith('.zip') and '_MOESM' in n and n.startswith('44318_'):
            walk(src[n], n[:-4])
    return files

NUM = re.compile(r'^\s*-?\d+(\.\d+)?([eE][-+]?\d+)?\s*$')

def runs(b):
    out = []
    for m in re.finditer(rb'[\x20-\x7e\t]{2,}', b):
        out.append((m.start(), m.group().decode('ascii')))
    for m in re.finditer(rb'(?:[\x20-\x7e\t]\x00){2,}', b):
        out.append((m.start(), m.group().decode('utf-16le')))
    out.sort()
    return out

def pzf_columns(path):
    b = path
    cols = []; cur = None
    for off, s in runs(b):
        t = s.strip()
        if NUM.match(t):
            if cur is not None:
                cur['vals'].append(t)
        else:
            if cur is not None and len(cur['vals']) >= 3:
                cols.append(cur)
            cur = {'label': t[:60], 'offset': off, 'vals': []}
    if cur is not None and len(cur['vals']) >= 3:
        cols.append(cur)
    return cols

def prism_columns(path):
    z = zipfile.ZipFile(io.BytesIO(path)); cols = []
    names = z.namelist()
    sets = {}
    for n in names:
        if n.startswith('data/sets/') and n.endswith('.json'):
            j = json.loads(z.read(n)); t0=j.get('title','');sets[j.get('uid', os.path.basename(n)[:-5])] = t0 if isinstance(t0,str) else json.dumps(t0)[:40]
    for n in names:
        if n.startswith('data/sheets/') and n.endswith('sheet.json'):
            j = json.loads(z.read(n))
            if 'ANALYSIS_VIEW' in (j.get('flags') or []):
                continue
            t = j.get('table', {}); uid = t.get('uid')
            ds = t.get('dataSets', [])
            fn = 'data/tables/%s/data.csv' % uid
            if fn not in names: continue
            rows = list(csv.reader(io.StringIO(z.read(fn).decode('utf8', 'replace'))))
            ncol = max((len(r) for r in rows), default=0)
            for c in range(ncol):
                vals = [r[c].strip() for r in rows if c < len(r) and NUM.match(r[c] or '')]
                if len(vals) >= 3:
                    tt=j.get('title','');lab = (tt if isinstance(tt,str) else json.dumps(tt)[:40]) + ':' + (sets.get(ds[c], '') if c < len(ds) else 'col%d' % c)
                    cols.append({'label': lab[:80], 'offset': c, 'vals': vals})
    return cols


def extract_raw(files):
    HDR = re.compile(rb'(?=(.{2}\x00\x00\x01\x00\x00\x00\x00\x00\x00\x00))', re.S)
    def fmt(v): return '%.7g' % v
    out = []
    for rel, b in sorted(files.items()):
        if not rel.endswith('.pzfx'): continue
        for m in HDR.finditer(b):
            h = m.start(); n = struct.unpack_from('<I', b, h)[0]
            if not (2 <= n <= 50000): continue
            s = h + 12
            if s + 12 * n > len(b): continue
            if any(b[s + 12*k + 4: s + 12*k + 8] != b'\x01\x00\x00\x00' for k in range(n - 1)): continue
            vals = [struct.unpack_from('<f', b, s + 12*k)[0] for k in range(n)]
            fin = [v for v in vals if math.isfinite(v)]
            if len(fin) < 2 or not all(v == 0 or 1e-6 < abs(v) < 1e7 for v in fin): continue
            if all(v == int(v) and abs(v) > 65535 for v in fin): continue
            pre = b[max(0, h - 80):h]
            lab = re.findall(rb'[\x20-\x7e]{2,}', pre)
            out.append(dict(file=rel, kind='pzf_f32', label=(lab[-1].decode() if lab else '') + '@%d' % h, offset=h,
                            vals=[fmt(v) if math.isfinite(v) else 'nan' for v in vals]))
    # Fallback: maximal runs of 12-byte cells (flag==1, constant tag) not already covered by a header-parsed column
    REC = re.compile(rb'(?:.{4}\x01\x00\x00\x00[\x00-\xff]\x00\x00\x00){3,}', re.S)
    cov = collections.defaultdict(list)
    for c in out: cov[c['file']].append((c['offset'], c['offset'] + 12 * (len(c['vals']) + 1)))
    extra = []
    for rel, b in sorted(files.items()):
        if not rel.endswith('.pzfx'): continue
        for m in REC.finditer(b):
            if any(a <= m.start() < z for a, z in cov[rel]): continue
            s0 = m.group(); recs = []
            for k in range(0, len(s0), 12): recs.append((struct.unpack_from('<f', s0, k)[0], s0[k+8], m.start() + k))
            while recs and math.isfinite(recs[0][0]) and recs[0][0] != 0 and abs(recs[0][0]) < 1e-30: recs.pop(0)
            if len(recs) < 3 or len(set(r[1] for r in recs)) != 1: continue
            fin = [r[0] for r in recs if math.isfinite(r[0])]
            if len(fin) < 3 or len(set(fin)) < 2 or not all(x == 0 or 1e-6 < abs(x) < 1e7 for x in fin): continue
            if all(x == int(x) and abs(x) > 65535 for x in fin): continue
            extra.append(dict(file=rel, kind='pzf_f32_run', label='run@%d' % recs[0][2], offset=recs[0][2], vals=[fmt(r[0]) if math.isfinite(r[0]) else 'nan' for r in recs]))

    out += extra
    for rel, b in sorted(files.items()):
        if rel.endswith('.prism'):
            for i, c in enumerate(prism_columns(b)):
                c['vals'] = [fmt(float(v)) for v in c['vals']]
                c.update(file=rel, kind='prism', idx=i)
                out.append(c)
    return out

def sig(v):
    if v == 'nan': return 0
    m = ('%.7g' % abs(float(v)))
    m = m.split('e')[0].replace('.', '').lstrip('0').rstrip('0')
    return len(m)


def screen(cols):
    def junk(c):
        fin = [float(v) for v in c['vals'] if v != 'nan']
        return all(x == int(x) and abs(x) > 65535 for x in fin)
    cols = [c for c in cols if not junk(c)]
    uniq = {}
    for c in cols:
        uniq.setdefault((c['file'], tuple(c['vals'])), []).append(c['label'])
    U = [dict(file=k[0], vals=list(k[1]), labels=v) for k, v in uniq.items()]
    print('raw columns after junk filter', len(cols), 'unique per file', len(U), 'files', len(set(u['file'] for u in U)), 'values', sum(len(u['vals']) for u in U))
    # also count identical columns duplicated within a file (Prism stores copies; reported for info)
    K = 4
    idx = collections.defaultdict(set)
    for i, c in enumerate(U):
        v = c['vals']
        for j in range(len(v) - K + 1):
            w = tuple(v[j:j+K])
            if all(sig(x) >= 4 for x in w) and len(set(w)) == K:
                idx[w].add(i)
    pairs = collections.Counter()
    for w, s in idx.items():
        if 1 < len(s) < 30:
            for a, b in itertools.combinations(sorted(s), 2): pairs[(a, b)] += 1
    res = []
    for (a, b), n in pairs.most_common():
        A, B = U[a], U[b]
        hp = lambda c: set(x for x in c['vals'] if sig(x) >= 4)
        res.append(dict(n_kmers=n, shared_hp_vals=len(hp(A) & hp(B)), a_file=A['file'], a_label=A['labels'][0], a_n=len(A['vals']), b_file=B['file'], b_label=B['labels'][0], b_n=len(B['vals']), identical=A['vals'] == B['vals']))
    print('pairs sharing >=1 run of 4 hp values:', len(res), 'same-file', sum(r['a_file'] == r['b_file'] for r in res), 'cross-file', sum(r['a_file'] != r['b_file'] for r in res), 'fully identical', sum(r['identical'] for r in res))
    # (2) constant ratio / offset
    ro = []
    byn = collections.defaultdict(list)
    for i, c in enumerate(U):
        fin = [float(v) for v in c['vals'] if v != 'nan']
        if len(fin) == len(c['vals']) and len(fin) >= 4 and sum(sig(v) >= 4 for v in c['vals']) >= 4:
            byn[len(fin)].append(i)
    for n, ids in byn.items():
        for a, b in itertools.combinations(ids, 2):
            x = [float(v) for v in U[a]['vals']]; y = [float(v) for v in U[b]['vals']]
            if x == y: continue
            d = [p - q for p, q in zip(x, y)]
            if max(d) - min(d) < 1e-5 * max(1, max(abs(t) for t in x)):
                ro.append(dict(kind='offset', k=d[0], a=U[a]['file'], al=U[a]['labels'][0], b=U[b]['file'], bl=U[b]['labels'][0], n=n)); continue
            if all(q != 0 for q in y):
                r = [p / q for p, q in zip(x, y)]
                if max(r) - min(r) < 1e-5 * abs(r[0]) and abs(r[0] - 1) > 1e-6:
                    ro.append(dict(kind='ratio', k=r[0], a=U[a]['file'], al=U[a]['labels'][0], b=U[b]['file'], bl=U[b]['labels'][0], n=n))
    print('constant ratio/offset pairs', len(ro), collections.Counter(r['kind'] for r in ro))

    return U, res, ro

G = ['N2a-scr', 'N2a-Mcu-shRNA', 'APPswe-scr', 'APPswe-Mcu-shRNA']
PANELS = {'5H':'Fig 5 H.pzfx','5I':'Fig 5 I.pzfx','EV5H':'EV5H.pzfx','EV5I':'EV5I.pzfx'}
DOSES = {
 '5H':['untreated','dose 1: ionomycin 2 µM','dose 2: ionomycin 5 µM','dose 3: ionomycin 10 µM'],
 'EV5H':['untreated','dose 1: ionomycin 2 µM','dose 2: ionomycin 5 µM','dose 3: ionomycin 10 µM'],
 '5I':['untreated','dose 1: TBH 10 µM','dose 2: TBH 20 µM','dose 3: TBH 50 µM'],
 'EV5I':['untreated','dose 1: TBH 10 µM','dose 2: TBH 20 µM','dose 3: TBH 50 µM'],
}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--figures',action='store_true',help='write figures/*.png')
    ap.add_argument('--sources',help='directory containing source files; missing files are downloaded')
    ap.add_argument('--download',action='store_true',help='download all source files instead of reading local copies')
    args=ap.parse_args()
    print('=== Checksums ===')
    src=load_sources(args)
    files=extract_prism(src)
    byname={os.path.basename(k):k for k in files}
    check('unique Prism file names',len(byname)==len(files))
    raw=extract_raw(files)
    print('\n=== Screening ===')
    U,shared,ro=screen(raw)

    def colfile(fn):
        return [u for u in U if os.path.basename(u['file'])==fn]
    parsed={u['file'] for u in U}
    coverage=dict(total=len(files),binary=sum(k.endswith('.pzfx') for k in files),
                  prism10=sum(k.endswith('.prism') for k in files),parsed=len(parsed),
                  unparsed=len(files)-len(parsed),unique_columns=len(U),
                  values=sum(len(u['vals']) for u in U),
                  unparsed_files=sorted(set(files)-parsed))
    print('Coverage:',{k:v for k,v in coverage.items() if k!='unparsed_files'})
    check('coverage: 58 of 115 Prism files parsed, 57 not parsed',
          (coverage['total'],coverage['parsed'],coverage['unparsed'],coverage['unique_columns'],coverage['values'])==(115,58,57,323,40398))
    check('no constant ratio or offset pairs',len(ro)==0)
    res={'coverage':coverage,'constant_ratio_offset_pairs':len(ro)}

    # Recover the final cell of columns that the general parser left with 47 values.
    D={}; short={}; recovered={}
    for panel,fn in PANELS.items():
        cs=sorted([u for u in colfile(fn) if len(u['vals']) in (47,48)],key=lambda u:int(u['labels'][0].split('@')[1]))
        check(panel+' has four groups',len(cs)==4)
        b=files[byname[fn]]
        D[panel]=[];short[panel]=[];recovered[panel]=[]
        for c in cs:
            off=int(c['labels'][0].split('@')[1])
            fallback=c['labels'][0].startswith('run@')
            start=off if fallback else off+12
            n,flag,tag=struct.unpack_from('<III',b,start-12)
            vals=list(c['vals'])
            if len(vals)<48:
                last=struct.unpack_from('<f',b,start+12*47)[0]
                hdr_ok=n==48 and flag==1 and math.isfinite(last)
                check(panel+' '+c['labels'][0]+' final cell recoverable from 48-row header',hdr_ok)
                vals.append(fmt(last))
            rawvals=[fmt(struct.unpack_from('<f',b,start+12*k)[0]) for k in range(48)]
            if n!=48 or vals!=rawvals:
                raise SystemExit('Inconsistent 48-row column')
            D[panel].append(vals);short[panel].append(vals[:47])
            recovered[panel].append(fallback)
    res['data']={p:{G[g]:D[p][g] for g in range(4)} for p in D}

    def within(cs):
        out=[]
        def hp(v):
            return len(v.replace('.','').replace('-','').lstrip('0'))>=5
        N=len(cs[0])
        for g1 in range(4):
            for g2 in range(4):
                for r1 in range(N):
                    for r2 in range(N):
                        if (g1,r1)>=(g2,r2) or cs[g1][r1]!=cs[g2][r2] or not hp(cs[g1][r1]):continue
                        if r1>0 and r2>0 and cs[g1][r1-1]==cs[g2][r2-1]:continue
                        L=0
                        while r1+L<N and r2+L<N and cs[g1][r1+L]==cs[g2][r2+L]:L+=1
                        if L>=4:
                            out.append(dict(g1=g1,r1=r1,g2=g2,r2=r2,length=L))
        return out

    def describe(panel,m):
        g1,r1,g2,r2,L=[m[k] for k in ('g1','r1','g2','r2','length')]
        vals=D[panel][g1][r1:r1+L]
        return dict(m,first_group=G[g1],first_rows=[r1,r1+L-1],first_dose=r1//12,
                    second_group=G[g2],second_rows=[r2,r2+L-1],second_dose=r2//12,
                    values=vals,distinct=len(set(vals)),significant_digits=[sig(v) for v in vals])

    def samepos(a,b):
        out=[]
        for g in range(4):
            x,y=D[a][g],D[b][g]
            eq=[r for r in range(48) if x[r]==y[r]]
            out.append(dict(group=G[g],
                equal_rows_0_46=sum(r<47 for r in eq),
                untreated_0_11=sum(r<12 for r in eq),
                treated_12_46=sum(12<=r<=46 for r in eq),
                treated_12_47=sum(r>=12 for r in eq),
                by_dose_original={f'dose{d}':sum(r//12==d and r<47 for r in eq) for d in (1,2,3)},
                by_dose_full={f'dose{d}':sum(r//12==d for r in eq) for d in range(4)},
                equal_rows=eq,different_rows=[r for r in range(48) if r not in eq],
                row47=[x[47],y[47]]))
        return out

    print('\n=== Block means ===')
    means={};fullmeans={};prism={}
    for p,fn in PANELS.items():
        means[p]=[[round(sum(map(float,c[12*d:12*d+12]))/12,3) for d in range(3)] for c in D[p]]
        fullmeans[p]=[[sum(map(float,c[12*d:12*d+12]))/12 for d in range(4)] for c in D[p]]
        print(p,means[p])
        text=pzf_columns(files[byname[fn]])
        m1=next(c['vals'] for c in text if c['label']=='Mean 1')
        m2=next(c['vals'] for c in text if c['label']=='Mean 2')
        stored=[]
        # Prism pairwise-comparison table, columns in dose-major order.
        for i in range(16):
            if i%4<3:
                stored.append(m1[(i//4)*6+(0,3,5)[i%4]])
            else:
                stored.append(m2[(i//4)*6+2])
        ok=True;prism[p]=[[None]*4 for _ in range(4)]
        for d in range(4):
            for g in range(4):
                s=stored[d*4+g]
                prism[p][g][d]=s
                dec=len(s.split('.')[1]) if '.' in s else 0
                if abs(fullmeans[p][g][d]-float(s))>0.5*10**(-dec)+1e-9:
                    ok=False
        print(p,'Prism statistical results:',prism[p])
        check(p+' all 16 block means match Prism statistical results',ok)
    res['block_means_rounded3']=means
    res['block_means_full']=fullmeans
    res['prism_statistical_means']=prism

    print('\n=== F1: Fig 5H ===')
    f1=[describe('5H',m) for m in within(short['5H'])]
    for m in f1:
        print(f"{m['first_group']} rows {m['first_rows'][0]}-{m['first_rows'][1]} (dose {m['first_dose']}) == "
              f"{m['second_group']} rows {m['second_rows'][0]}-{m['second_rows'][1]} (dose {m['second_dose']}): "
              f"{m['length']} values; {m['distinct']} distinct; significant digits {m['significant_digits']}")
        print(' ',m['values'])
    check('F1 duplicated blocks',[(m['g1'],m['r1'],m['g2'],m['r2'],m['length']) for m in f1]==
          [(0,12,1,24,12),(0,30,2,12,6),(0,38,2,26,9),(2,18,3,30,5)])
    cells={(m[gk],r) for m in f1 for gk,rk in (('g1','r1'),('g2','r2')) for r in range(m[rk],m[rk]+m['length'])}
    print('F1 cells involved:',len(cells),'of 192')
    res['F1']=dict(matches=f1,cells_involved=len(cells))

    for key,a,b in [('F2','5H','5I'),('F3','EV5H','EV5I')]:
        print(f'\n=== {key}: Fig {a} vs Fig {b} ===')
        s=samepos(a,b)
        for x in s:
            print(f"{x['group']}: rows 0-46 {x['equal_rows_0_46']}/47; untreated {x['untreated_0_11']}/12; "
                  f"treated rows 12-46 {x['treated_12_46']}/35 {x['by_dose_original']}; "
                  f"full treated rows 12-47 {x['treated_12_47']}/36 {x['by_dose_full']}; "
                  f"row 47 {x['row47']}; differing rows {x['different_rows']}")
        res[key]=dict(groups=s,
            untreated_identical_across_panels=all(D[a][g][:12]==D[b][g][:12] for g in range(4)),
            treated_total_original=sum(x['treated_12_46'] for x in s),
            treated_total_full=sum(x['treated_12_47'] for x in s))
        print('Total treated equal:',res[key]['treated_total_original'],'/140 (rows 12-46);',
              res[key]['treated_total_full'],'/144 (rows 12-47)')
        check(f'{key} untreated blocks identical',res[key]['untreated_identical_across_panels'])

    check('F2 counts',[x['treated_12_46'] for x in res['F2']['groups']]==[11,6,0,13])
    check('F3 counts',[x['treated_12_46'] for x in res['F3']['groups']]==[32,29,28,33])
    v=D['5I']
    pairs=[[g,r] for g in range(4) for r in range(47) if v[g][r:r+2]==['3.297','3.727091']]
    single=[[g,r] for g in range(4) for r in range(48) if v[g][r]=='3.297']
    res['F2']['within_5I_pairs']=[dict(group=G[g],rows=[r,r+1]) for g,r in pairs]
    res['F2']['within_5I_3.297']=[dict(group=G[g],row=r) for g,r in single]
    print('Fig 5I repeated pairs:',res['F2']['within_5I_pairs'])
    print('Fig 5I occurrences of 3.297:',res['F2']['within_5I_3.297'])
    check('F2 repeated pairs within Fig 5I',pairs==[[2,14],[2,18],[2,43]] and single==[[1,22],[2,14],[2,18],[2,43]])

    res['F3']['within']={}
    for p in ('EV5H','EV5I'):
        ms=[describe(p,m) for m in within(short[p])]
        res['F3']['within'][p]=ms
        print(p,'within-file matches:',[(m['first_group'],m['first_rows'],m['second_group'],m['second_rows'],m['values']) for m in ms])
        check(p+' within-file match',[(m['g1'],m['r1'],m['g2'],m['r2'],m['length']) for m in ms]==[(2,27,3,36,4)])
    print('Within-file matches in full 48 rows:',
          {p:[(m['g1'],m['r1'],m['g2'],m['r2'],m['length']) for m in within(D[p])] for p in ('5H','5I','EV5H','EV5I')})
    res['within_full_48']={p:[describe(p,m) for m in within(D[p])] for p in PANELS}

    print('\n=== F4: Fig 5C ===')
    cc={u['labels'][0]:u['vals'] for u in colfile('Fig 5 C.pzfx')}
    tn={'run@177549':'N2a-Scr','run@253024':'N2a-MCUshRNA','run@319374':'APPswe-Scr','run@378758':'APPswe-MCUshRNA'}
    traces={nm:cc[k] for k,nm in tn.items()}
    b=files[byname['Fig 5 C.pzfx']]
    labels=[]
    for k,nm in tn.items():
        off=int(k.split('@')[1])
        labels.append(re.findall(rb'[ -~]{3,}',b[off-300:off])[-1].decode())
    check('Fig 5C trace labels',labels==['N2a-Scr cont','N2a-MCUshRNA','APPswe-Scr cont','APPswe-MCUshRNA'])
    time=[float(t) for t in cc['Time (s)@439293'][:2111]]
    check('Fig 5C time column is increasing through 2111 samples',all(time[i]<time[i+1] for i in range(2110)))

    def segments(a,b,minlen=20):
        idx=collections.defaultdict(list)
        for j in range(len(b)-minlen+1):
            idx[tuple(b[j:j+minlen])].append(j)
        out=[]
        for i in range(len(a)-minlen+1):
            for j in idx.get(tuple(a[i:i+minlen]),[]):
                if i>0 and j>0 and a[i-1]==b[j-1]:continue
                L=0
                while i+L<len(a) and j+L<len(b) and a[i+L]==b[j+L]:L+=1
                out.append((i,j,L))
        return out

    pairwise=[]
    for A,B in itertools.combinations(traces,2):
        ss=segments(traces[A],traces[B])
        longest=max(ss,key=lambda x:x[2])
        pairwise.append(dict(a=A,b=B,segments=[list(s) for s in ss],total=sum(s[2] for s in ss),
                             longest=dict(a_rows=[longest[0],longest[0]+longest[2]-1],
                                          b_rows=[longest[1],longest[1]+longest[2]-1],length=longest[2])))
        print(A,'vs',B,'segments(i,j,len):',ss,'total',sum(s[2] for s in ss))
    check('F4 all six pairs share 829-855 consecutive values',
          [p['longest']['length'] for p in pairwise]==[829,840,837,829,855,837])

    details=[]
    a=traces['N2a-Scr'];bb=traces['APPswe-MCUshRNA']
    for i,j,L in segments(a,bb):
        seg=list(map(float,a[i:i+L]))
        d=dict(a_rows=[i,i+L-1],b_rows=[j,j+L-1],length=L,min=min(seg),max=max(seg),
               first=a[i],last=a[i+L-1],a_time=[time[i],time[i+L-1]],b_time=[time[j],time[j+L-1]],
               distinct=len(set(seg)))
        details.append(d)
        print(f"N2a-Scr rows {i}-{i+L-1} == APPswe-MCUshRNA rows {j}-{j+L-1} (len {L}): "
              f"min {min(seg):.4f} max {max(seg):.4f}, first {a[i]} last {a[i+L-1]}; "
              f"APPswe time {time[j]:.4f}-{time[j+L-1]:.4f} s; N2a time {time[i]:.4f}-{time[i+L-1]:.4f} s")
    check('F4 detailed segments',[(d['a_rows'][0],d['b_rows'][0],d['length']) for d in details]==
          [(4,1,298),(6,302,296),(303,1,301),(305,302,837)])

    selfrep={}
    for nm,v in traces.items():
        # Original check: repeat starting at row 1.
        best=(0,0)
        for j in range(2,len(v)):
            if v[j]==v[1]:
                L=0
                while j+L<len(v) and 1+L<len(v) and v[1+L]==v[j+L]:L+=1
                if L>best[0]:best=(L,j)
        ss=[s for s in segments(v,v) if s[0]<s[1]]
        initial=[s for s in ss if s[0]<100]
        selfrep[nm]=dict(from_row1_length=best[0],segments=[list(s) for s in ss],initial=[list(s) for s in initial])
        print(nm,'n=',len(v),'self-repeat from row 1:',best[0],'initial self-repeats:',initial)
        check(nm+' initial baseline repeats within the trace',initial==[(3,302,299)])

    # Segment common to all four traces, aligned to APPswe-MCUshRNA rows 302-1138.
    ref=traces['APPswe-MCUshRNA']
    # Find the longest contiguous portion of the reference that occurs in every trace.
    # Greedy scan over alignment offsets obtained from pairwise matches.
    offsets={nm:set() for nm in traces}
    for p in pairwise:
        if p['b']=='APPswe-MCUshRNA':
            for i,j,L in p['segments']:
                offsets[p['a']].add(i-j)
    names=list(traces)
    # Align on the shared 837-value interval and trim it until all four agree.
    best_common=None
    choices=[sorted(offsets[n]) for n in names[:3]]
    for combo in itertools.product(*choices):
        off=list(combo)+[0]
        runstart=None
        for j in range(0,1157):
            ok=j<=1138
            vals=[]
            if ok:
                for n,o in zip(names,off):
                    k=j+o
                    if not 0<=k<len(traces[n]):
                        ok=False;break
                    vals.append(traces[n][k])
            ok=ok and len(set(vals))==1
            if ok and runstart is None:runstart=j
            if not ok and runstart is not None:
                L=j-runstart
                if best_common is None or L>best_common['length']:
                    best_common=dict(length=L,ranges={n:[runstart+o,j-1+o] for n,o in zip(names,off)})
                runstart=None
    check('F4 segment common to all four traces',best_common is not None and best_common['length']>=20)
    n0=best_common['ranges']['APPswe-MCUshRNA']
    common=ref[n0[0]:n0[1]+1]
    best_common['distinct']=len(set(common))
    best_common['time']={n:[time[r[0]],time[r[1]]] for n,r in best_common['ranges'].items()}
    check('F4 common segment values identical',all(traces[n][r[0]:r[1]+1]==common for n,r in best_common['ranges'].items()))
    print('F4 common to all four:',best_common)

    summaries={}
    for nm,v in traces.items():
        f=list(map(float,v))
        summaries[nm]=dict(n=len(v),min=min(f),max=max(f),argmax=f.index(max(f)),
                           mean_1150_end=sum(f[1150:])/len(f[1150:]),
                           first_row_above_1_8=next(i for i,x in enumerate(f) if x>1.8))
        print(nm,summaries[nm])
    res['F4']=dict(pairwise=pairwise,segments=details,self_repeats=selfrep,common=best_common,traces=summaries)

    print('\n=== Benign shared columns ===')
    def get(fn,label):
        return next(u['vals'] for u in colfile(fn) if u['labels'][0]==label)
    tc=get('Fig 5 C.pzfx','Time (s)@439293')
    te=get('Fig 5 E.pzfx','Time (s)@331065')
    ev=[]
    for i,c in enumerate(colfile('EV5T.prism')):
        for d in colfile('EV5U.prism'):
            if c['vals']==d['vals']:
                ev.append((i,c['vals']))
    nte=0
    while nte<min(len(tc),len(te)) and tc[nte]==te[nte]:nte+=1
    benign=dict(fig5c_fig5e_time_prefix=nte,
                ev5t_ev5u_identical=[dict(values=v,monotonic=all(float(v[i])<float(v[i+1]) for i in range(len(v)-1))) for _,v in ev])
    print('Fig 5C and Fig 5E common time prefix:',nte,'of',len(tc),'and',len(te))
    print('EV5T/EV5U identical columns:',benign['ev5t_ev5u_identical'])
    check('Fig 5C and Fig 5E share the acquisition time axis',nte>0)
    check('EV5T and EV5U share an increasing time column',len(ev)==1 and benign['ev5t_ev5u_identical'][0]['monotonic'])

    print('\n=== Cross-paper comparison with PMC6715724 ===')
    import openpyxl
    warnings.filterwarnings('ignore',category=UserWarning)
    old=collections.defaultdict(list)
    wb=openpyxl.load_workbook(io.BytesIO(src['41467_2019_11813_MOESM4_ESM.xlsx']),read_only=True,data_only=True)
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for v in row:
                if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and sig('%.7g'%v)>=5:
                    old['%.7g'%float('%.7g'%v)].append(ws.title)
    wb.close()
    hits=0;by=collections.defaultdict(list)
    for ui,u in enumerate(U):
        for k,v in enumerate(u['vals']):
            if v!='nan' and sig(v)>=5 and v in old:
                hits+=1;by[ui].append((k,v))
    cross=[]
    for ui,hs in by.items():
        u=U[ui];fv=[float(v) for v in u['vals'] if v!='nan']
        mono=all(fv[i]<=fv[i+1] for i in range(len(fv)-1))
        if not mono and len(hs)>=5:
            cross.append(dict(file=os.path.basename(u['file']),label=u['labels'][0],matches=len(hs)))
    cross.sort(key=lambda x:-x['matches'])
    trace_cross=[x['matches'] for x in cross if x['file'] in ('Fig 5 C.pzfx','Fig 5 E.pzfx') and not x['label'].startswith('Time')]
    print('Cross-paper matches:',hits,'distinct 2019 values:',len(old))
    print('Nonmonotonic columns with >=5 matches:',cross)
    benign['crosspaper']=dict(matches=hits,distinct_2019_values=len(old),columns=cross,
                              trace_matches_min=min(trace_cross),trace_matches_max=max(trace_cross))
    res['benign']=benign

    print('\n=== Published PDF bar charts ===')
    published=compare_published(src['PMC13324160.1.pdf'],fullmeans)
    res['published_bars']=published

    if args.figures:
        make_figures(D,res,traces,time)
    res['checks']=dict(passed=sum(ok for _,ok in checks),total=len(checks))
    with open(ROOT/'results.json','w') as f:
        json.dump(res,f,indent=2,ensure_ascii=False)
        f.write('\n')
    print(f"\n{sum(ok for _,ok in checks)}/{len(checks)} checks passed.")

def compare_published(pdf,fullmeans):
    pat=r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?"
    fills=['rgb(83.099365%, 83.099365%, 83.099365%)','rgb(33.332825%, 62.744141%, 98.429871%)',
           'rgb(100%, 50.195312%, 50.195312%)','rgb(0%, 75.292969%, 0%)']
    paths={}
    with tempfile.TemporaryDirectory() as td:
        for page in (8,23):
            pp=os.path.join(td,'article.pdf');out=os.path.join(td,'p.svg')
            with open(pp,'wb') as f:f.write(pdf)
            subprocess.run(['pdftocairo','-f',str(page),'-l',str(page),'-svg',pp,out],check=True)
            root=ET.parse(out).getroot();items=[]
            def walk(e):
                if e.tag.endswith('defs'):return
                if e.tag.endswith('path'):
                    nums=[float(x) for x in re.findall(pat,e.attrib.get('d',''))]
                    a,b,c,d,tx,ty=(1,0,0,1,0,0)
                    if e.attrib.get('transform'):
                        a,b,c,d,tx,ty=map(float,re.findall(pat,e.attrib['transform']))
                    pts=[(a*x+c*y+tx,b*x+d*y+ty) for x,y in zip(nums[::2],nums[1::2])]
                    if pts:
                        xs=[q[0] for q in pts];ys=[q[1] for q in pts]
                        items.append(dict(box=(min(xs),min(ys),max(xs),max(ys)),n=len(pts),
                                          fill=e.attrib.get('fill'),stroke=e.attrib.get('stroke')))
                for ch in e:walk(ch)
            walk(root);paths[page]=items
    panels=[('5H',8,341.363,250.59,10),('5I',8,461.93,None,10),
            ('EV5H',23,170.734,222.805,150),('EV5I',23,272.578,None,150)]
    out={}
    for panel,page,ax,_,ymax in panels:
        ps=paths[page]
        ylo,yhi=(195,255) if page==8 else (165,230)
        axis=next(p['box'] for p in ps if p['n']==2 and abs(p['box'][0]-ax)<.02 and
                  abs(p['box'][2]-ax)<.02 and p['box'][3]-p['box'][1]>40 and ylo<p['box'][1]<yhi)
        ticks=sorted(set(p['box'][1] for p in ps if p['n']==2 and
                    abs(p['box'][2]-ax)<.01 and .5<p['box'][2]-p['box'][0]<2 and
                    abs(p['box'][3]-p['box'][1])<1e-6 and axis[1]-1<=p['box'][1]<=axis[3]+1),reverse=True)
        check(panel+' published y-axis ticks',len(ticks)==(6 if ymax==10 else 4))
        y0=ticks[0];scale=(ticks[0]-ticks[-1])/ymax
        bars=[]
        for p in ps:
            x0,t,x1,y1=p['box']
            if p['n']==5 and p['fill'] in fills and ax<x0 and x1<ax+76 and abs(y1-y0)<.1 and 2<x1-x0<4:
                bars.append(p)
        bars.sort(key=lambda p:p['box'][0])
        check(panel+' published chart has 16 bars',len(bars)==16)
        rows=[];maxdiff=0
        for i,p in enumerate(bars):
            d,g=divmod(i,4)
            val=(y0-p['box'][1])/scale
            delta=abs(val-fullmeans[panel][g][d]);maxdiff=max(maxdiff,delta)
            rows.append(dict(group=G[g],dose=d,published=val,source=fullmeans[panel][g][d],abs_diff=delta))
            if p['fill']!=fills[g]:raise SystemExit('Unexpected published bar color')
        print(f'{panel}: 16 published bars, maximum absolute difference {maxdiff:.4f}')
        check(panel+' published bars match source-data means',maxdiff*scale<0.1)  # within 0.1 PDF point
        out[panel]=dict(pdf_page=page,max_abs_diff=maxdiff,max_diff_pdf_points=maxdiff*scale,bars=rows)
    return out

def make_figures(D,res,traces,time):
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle,Patch
    from matplotlib.colors import ListedColormap
    from matplotlib.lines import Line2D
    plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','savefig.facecolor':'white',
                         'axes.unicode_minus':False})
    FIG.mkdir(exist_ok=True)
    meta={'Author':'lordmaster (mithril-logic)','Software':'matplotlib'}

    def setup(ax,panel,labels=None):
        ax.set_xlim(-.5,3.5);ax.set_ylim(47.5,-.5)
        ax.set_xticks(range(4));ax.set_xticklabels(['N2a-scr','N2a-Mcu-shRNA','APPswe-scr','APPswe-Mcu-shRNA'],fontsize=10)
        ax.xaxis.tick_top();ax.xaxis.set_label_position('top')
        ax.set_yticks(range(48))
        ax.set_yticklabels([str(r) for r in range(48)],fontsize=7)
        ax.set_ylabel('Row index in Prism table (zero-based)')
        ax.tick_params(axis='both',length=0)
        for r in (12,24,36):
            ax.axhline(r-.5,color='black',lw=1.3)
        for d,label in enumerate(labels if labels is not None else DOSES[panel]):
            ax.text(1.015,12*d+5.5,label.replace(': ',':\n'),transform=ax.get_yaxis_transform(),
                    va='center',ha='left',fontsize=9,clip_on=False)

    # (a) Fig 5H
    fig=plt.figure(figsize=(12,15))
    ax=fig.add_axes([.075,.155,.72,.785])
    arr=np.array(D['5H'],float).T
    vmax=float(np.ceil(arr.max()))
    im=ax.imshow(arr,aspect='auto',cmap='YlGnBu',vmin=0,vmax=vmax,interpolation='nearest')
    for r in range(48):
        for g in range(4):
            ax.text(g,r,D['5H'][g][r],ha='center',va='center',fontsize=8,
                    color='black',
                    bbox=dict(boxstyle='round,pad=0.12',fc='white',ec='none',alpha=.78))
    setup(ax,'5H')
    colors=['#c51b1b','#b85c00','#7b1fa2','#ad1457']
    handles=[]
    for i,m in enumerate(res['within_full_48']['5H']):
        letter='ABCD'[i];color=colors[i]
        for gk,rk in (('g1','r1'),('g2','r2')):
            g,r=m[gk],m[rk]
            ax.add_patch(Rectangle((g-.46,r-.43),.92,m['length']-.14,fill=False,ec=color,lw=2.4,zorder=4))
            for endpoint in (r,):
                ax.text(g-.34,endpoint,letter,ha='center',va='center',fontsize=8,fontweight='bold',
                        color='black',zorder=5,bbox=dict(boxstyle='round,pad=.12',fc='white',ec=color,lw=1.2))
        handles.append(Patch(facecolor='none',edgecolor=color,lw=2.4,
            label=f"{letter}: {m['first_group']} rows {m['first_rows'][0]}–{m['first_rows'][1]} = "
                  f"{m['second_group']} rows {m['second_rows'][0]}–{m['second_rows'][1]} ({m['length']} values)"))
    fig.suptitle('Fig. 5H: Sytox Green membrane-rupture data after ionomycin treatment',fontsize=13,y=.985)
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.008),ncol=1,frameon=False,fontsize=9.5)
    cax=fig.add_axes([.30,.115,.40,.012])
    cb=fig.colorbar(im,cax=cax,orientation='horizontal')
    cb.set_label('Membrane rupture (fold change vs. vehicle)')
    fig.savefig(FIG/'fig1_5h_duplicated_blocks.png',dpi=150,metadata=meta)
    plt.close(fig)

    # (b) EV5H vs EV5I
    fig,ax=plt.subplots(figsize=(11.5,14.5))
    status=np.zeros((48,4),int)
    for r in range(48):
        for g in range(4):
            eq=D['EV5H'][g][r]==D['EV5I'][g][r]
            status[r,g]=(2 if r<12 else 1) if eq else 0
    cmap=ListedColormap(['#f3f3f3','#f6b58f','#dbe4ee'])
    ax.imshow(status,aspect='auto',cmap=cmap,vmin=0,vmax=2,interpolation='nearest')
    for r in range(48):
        for g in range(4):
            x,y=D['EV5H'][g][r],D['EV5I'][g][r]
            txt=x if x==y else f'{x} / {y}'
            ax.text(g,r,txt,ha='center',va='center',fontsize=8 if x==y else 7.5,color='black')
    dose_labels=['untreated','dose 1: 2 µM ionomycin\n10 µM TBH','dose 2: 5 µM ionomycin\n20 µM TBH',
                 'dose 3: 10 µM ionomycin\n50 µM TBH']
    setup(ax,'EV5H',dose_labels)
    ax.set_xticklabels([f"{G[g]}\n{res['F3']['groups'][g]['treated_12_47']}/36 treated rows equal" for g in range(4)],fontsize=9.5)
    for m in res['F3']['within']['EV5H']:
        for gk,rk in (('g1','r1'),('g2','r2')):
            ax.add_patch(Rectangle((m[gk]-.46,m[rk]-.43),.92,m['length']-.14,fill=False,ec='#5e3c99',lw=2.2))
    fig.suptitle('Figs. EV5H and EV5I: Cell Titer Blue viability after ionomycin versus TBH',fontsize=13,y=.985)
    handles=[Patch(fc='#f6b58f',label='Identical treated value'),
             Patch(fc='#dbe4ee',label='Identical untreated value (shared control possible)'),
             Patch(fc='#f3f3f3',ec='#cccccc',label='Different values (EV5H / EV5I)'),
             Patch(fc='none',ec='#5e3c99',lw=2,label='Also duplicated within each panel')]
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.008),ncol=2,frameon=False,fontsize=9.5)
    fig.subplots_adjust(left=.08,right=.73,top=.925,bottom=.07)
    fig.savefig(FIG/'fig2_ev5h_ev5i_equality.png',dpi=150,metadata=meta)
    plt.close(fig)

    # (c) Fig 5C
    fig,axes=plt.subplots(4,1,figsize=(12,10.5),sharex=True,sharey=True)
    colors=['#222222','#1f4fbf','#b22222','#167d16']
    maxn=max(len(v) for v in traces.values())
    for ax,(nm,v),color in zip(axes,traces.items(),colors):
        y=np.array(v,float);x=np.arange(len(y))
        lo,hi=res['F4']['common']['ranges'][nm]
        s=res['F4']['self_repeats'][nm]['initial'][0]
        ax.axvspan(s[0],s[0]+s[2]-1,color='#9ecae1',alpha=.45,lw=0)
        ax.axvspan(lo,hi,color='#fdd49e',alpha=.70,lw=0)
        # Plot stored time range and any later recorded samples; label the boundary.
        ax.plot(x,y,color=color,lw=.8)
        ax.set_title(f'{nm} ({len(v)} points): highlighted rows {lo}–{hi}',loc='left',fontsize=10.5)
        ax.set_ylim(0,5.5);ax.set_xlim(0,maxn-1)
        ax.set_yticks([0,1,2,3,4,5])
        ax.set_ylabel('Fura-FF (R/R0)')
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',color='#dddddd',lw=.6)
        ax.axvline(400*3-1,color='#777777',ls=':',lw=.8)
    ticks=list(range(0,2501,500))
    axes[-1].set_xticks(ticks)
    axes[-1].set_xticklabels([f'{t}\n({time[0]+t/3:.0f} s)' for t in ticks])
    axes[-1].set_xlabel('Sample row index in Prism table (zero-based), with approximate time in seconds')
    fig.text(.5,.098,'Time after 703.6 s is extrapolated at 3 samples/s; two traces extend beyond the stored time column.',ha='center',fontsize=9)
    handles=[Patch(fc='#fdd49e',label=f"Highlighted: {res['F4']['common']['length']} consecutive values identical in all four traces"),
             Patch(fc='#9ecae1',alpha=.7,label='Initial segment repeated later within the same trace (299 values)'),
             Line2D([0],[0],color='#777777',ls=':',label='Approximately 400 s')]
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.005),ncol=1,frameon=False,fontsize=9.5)
    fig.suptitle('Fig. 5C: representative mitochondrial calcium uptake recordings',fontsize=13,y=.99)
    fig.subplots_adjust(left=.08,right=.98,top=.935,bottom=.18,hspace=.32)
    fig.savefig(FIG/'fig3_5c_shared_traces.png',dpi=150,metadata=meta)
    plt.close(fig)

if __name__=='__main__':
    main()
