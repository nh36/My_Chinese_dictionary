#!/usr/bin/env python3
"""Build a private, provisional Xiao evidence layer. Never changes dictionary data."""
import argparse
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

from openpyxl.utils.cell import range_boundaries, get_column_letter
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mc_baxter_hill import convert as hill_convert

ROOT = Path(__file__).resolve().parents[1]
STATUS = 'unreviewed evidence'


def write_json(path, obj):
    with path.open('w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)
        f.write('\n')
    path.chmod(0o600)


def graph(c):
    n = ord(c)
    return 0x3400 <= n <= 0x4dbf or 0x4e00 <= n <= 0x9fff or 0xf900 <= n <= 0xfaff or 0x20000 <= n <= 0x323af


def parse_graphs(value):
    """Record plain graphs and literal # positions; do not interpret brackets/IDS."""
    s = str(value or '')
    if any(not (graph(c) or c == '#' or c.isspace()) for c in s):
        return {'raw': value, 'occurrences': [], 'markers': [i for i,c in enumerate(s) if c == '#'], 'status': 'awaiting manuscript', 'reason': 'construction requires interpretation'}
    return {'raw': value, 'occurrences': [{'graph': c, 'offset': i, 'following_markers': [j for j in range(i+1, len(s)) if s[j] == '#' and all(x == '#' for x in s[i+1:j])]} for i,c in enumerate(s) if graph(c)], 'markers': [i for i,c in enumerate(s) if c == '#'], 'status': 'parsed' if s else 'empty'}


def sheets_from_export(export):
    sheets = {}
    for sheet in export['sheets']:
        cells = {c['coordinate']: c for row in sheet['rows'] for c in row['cells']}
        merged = {}
        for rng in sheet['merged_ranges']:
            x1,y1,x2,y2 = range_boundaries(rng)
            anchor = f'{get_column_letter(x1)}{y1}'
            for y in range(y1,y2+1):
                for x in range(x1,x2+1):
                    merged[f'{get_column_letter(x)}{y}'] = (anchor,rng)
        sheets[sheet['name']] = (sheet,cells,merged)
    return sheets


def cell(sheets, sheet, col, row):
    _, cells, merges = sheets[sheet]
    coordinate = f'{get_column_letter(col)}{row}'
    anchor, rng = merges.get(coordinate, (coordinate,None))
    c = cells.get(anchor, {})
    value = c.get('cached_value') if c.get('data_type') == 'f' else c.get('value')
    return {'value': value, 'coordinate': coordinate, 'anchor': anchor, 'merge': rng, 'formula': c.get('value') if c.get('data_type') == 'f' else None}


def import_records(export):
    sheets = sheets_from_export(export)
    first, second = [s['name'] for s in export['sheets']]
    if len(export['sheets']) != 2:
        raise ValueError('Expected exactly two worksheets')
    a = {r: [cell(sheets,first,c,r) for c in range(1,15)] for r in range(3,sheets[first][0]['max_row']+1)}
    b = {r: [cell(sheets,second,c,r) for c in range(1,21)] for r in range(3,sheets[second][0]['max_row']+1)}
    ids = collections.defaultdict(list)
    for row, fields in a.items():
        if fields[0]['value'] is not None: ids[str(fields[0]['value'])].append(row)
    links, discrepancies, records, head_only = [], [], [], []
    pairs = [('type',1,1),('head',2,2),('secondary',3,4),('initial',7,8),('openness',8,9),('division',9,10),('rhyme',10,11),('tone',11,12),('baxter',12,15),('characters',13,16),('xiaoyun',4,18),('large_xiaoyun',5,19)]
    for row, f in b.items():
        link = f[17]['value']; matches = ids.get(str(link), []) if link is not None else []
        rec = {'id': f[0]['value'], 'row': row, 'sheet': second, 'link_id': link, 'matched_source_rows': matches,
               'fields': dict(zip(['id','type','head','domain','secondary','initial_analysis','rhyme_analysis','reference_oc','mc_initial','mc_openness','mc_division','mc_rhyme','mc_tone','corrected_fanqie','mc_category','baxter','characters','link','xiaoyun','large_xiaoyun'], f)), 'status': STATUS}
        rec['characters_parsed'] = parse_graphs(f[16]['value'])
        if len(matches)==1:
            sr = matches[0]; src = a[sr]; rec['source_row'] = sr
            rec['fanqie'] = src[6]
            for name, i, j in pairs:
                x,y=src[i]['value'], f[j]['value']
                if x != y: discrepancies.append({'source_row':sr,'analysis_row':row,'field':name,'source':x,'analysis':y})
            links.append({'source_row':sr,'analysis_row':row,'id':link})
        elif link is None:
            head_only.append(row)
        records.append(rec)
    matched = collections.Counter(x['source_row'] for x in links)
    audit = {'source_data_rows':len(a), 'analysis_data_rows':len(b), 'linked_records':len(links), 'unique_linked_source_rows':len(matched), 'missing_source_rows':[r for r in a if r not in matched], 'duplicate_links':{str(r):n for r,n in matched.items() if n>1}, 'duplicate_source_ids':{k:v for k,v in ids.items() if len(v)>1}, 'head_only_rows':head_only, 'unresolved_links':[{'row':r['row'],'link':r['link_id'],'matches':r['matched_source_rows']} for r in records if r['link_id'] is not None and len(r['matched_source_rows']) != 1], 'discrepancies':discrepancies, 'discrepancies_by_field':dict(collections.Counter(d['field'] for d in discrepancies)), 'discrepancy_kinds':dict(collections.Counter(d['field'] + ':' + ('source_blank' if d['source'] is None else 'analysis_blank' if d['analysis'] is None else 'different_nonblank') for d in discrepancies)), 'categories':dict(collections.Counter(str(r['fields']['type']['value']) for r in records)), 'graph_list_status':dict(collections.Counter(r['characters_parsed']['status'] for r in records))}
    return records,audit


def csv_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def build_mc_index(rows):
    mapping=collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        b=(r.get('normalized_mc_bs') or '').strip(); n=(r.get('normalized_mc_nwh') or '').strip()
        if b and n: mapping[b][n].append(r.get('source_row_number'))
    return mapping


def convert_mc(value,index):
    if value is None or not str(value).strip(): return {'original':value,'normalized_baxter':None,'nwh':None,'status':'missing'}
    norm=str(value).strip(); options=index.get(norm,{})
    return {'original':value,'normalized_baxter':norm,'nwh':next(iter(options)) if len(options)==1 else None,'status':'empirical_unique' if len(options)==1 else ('ambiguous' if options else 'unmapped'), 'candidates':dict(options), 'normalization':'surrounding whitespace only'}


def same_baxter_category(left, right):
    """Compare supported written categories, never treating two failures as a match."""
    first = hill_convert(left).get('syllable')
    return bool(first) and first == hill_convert(right).get('syllable')


def strip_footnotes(s):
    pattern=re.compile(r'\\footnote(?:\[[^]]*\])?\s*\{')
    while True:
        m=pattern.search(s)
        if not m: return s
        depth=1; i=m.end()
        while i<len(s) and depth:
            if s[i]=='{' and (i==0 or s[i-1]!='\\'): depth+=1
            if s[i]=='}' and (i==0 or s[i-1]!='\\'): depth-=1
            i+=1
        s=s[:m.start()]+''.join('\n' if c == '\n' else ' ' for c in s[m.start():i])+s[i:]


def index_entries(entries):
    result=collections.defaultdict(list); by_series=collections.defaultdict(set)
    for e in entries:
        current=None
        heads=e.get('head',{}).get('characters',[])
        if len(heads)==1: current=heads[0]
        for offset,line in enumerate(strip_footnotes(e['raw_block']).splitlines()):
            body=line.split('%',1)[0]
            # Graphs in visible text only; line beginning or Large heading, excluding TeX arguments generally.
            m=re.match(r'^\s*(?:\\item\s*)?(?:\{?\\(?:Large|huge)\{)?([\u3400-\u9fff\U00020000-\U000323af])(?:\}|\s|%|$)',body)
            if m:
                current=m.group(1); by_series[e['id']].add(current)
                result[current].append({'gsc_id':e['id'],'line':e['start_line']+offset,'kind':'visible_graph'})
            if current:
                for mc in re.findall(r'\\textit\{([^{}]*)\}',body):
                    result[current].append({'gsc_id':e['id'],'line':e['start_line']+offset,'kind':'reading','mc_nwh_raw':mc,'association':'provisional_line_context'})
        for h in heads:
            by_series[e['id']].add(h); result[h].append({'gsc_id':e['id'],'line':e['start_line'],'kind':'head'})
    return result,by_series


def hand_entries(path):
    return index_entries(json.loads(path.read_text(encoding='utf-8'))['entries'])


def canonical_entries(path):
    """Index visible entry text from the generated book, not candidate lists."""
    text = path.read_text(encoding='utf-8')
    starts = list(re.finditer(r'\\gsctarget\{(\d{2}-\d{2})\}', text))
    entries = []
    for i, match in enumerate(starts):
        block = text[match.start():starts[i+1].start() if i+1 < len(starts) else len(text)]
        heading = re.search(r'\\paragraph\{\\textoversetlarge\{[^}]*\}\{\\huge\{([^{}])\}', block)
        entries.append({'id': match.group(1), 'start_line': text.count('\n', 0, match.start())+1,
                        'head': {'characters': [heading.group(1)] if heading and graph(heading.group(1)) else []},
                        'raw_block': block})
    return index_entries(entries)


def integrated_entries(path):
    """Index what the canonical builder actually renders, never candidate lists."""
    import build_book
    import render_curated_series as renderer
    if Path(path).resolve() == (ROOT / build_book.DEFAULT_INTEGRATED_SERIES_DIR).resolve():
        records = build_book.build_authoritative_records(
            ROOT / 'main.tex', ROOT / 'data/entries/integrated_series_manifest.json',
            ROOT / 'data/entries/canonical_curation', ROOT / build_book.build_integrated_series.DEFAULT_PILOT_SOURCE)
        build_book.apply_effective_editorial_state(records, ROOT / "data/entries/canonical_curation")
    else:
        records = build_book.load_integrated_records(path)
    curated = [r['curated_entry'] for r in records
               if isinstance(r.get('curated_entry'), dict) and r['curated_entry'].get('id')]
    by_id = {e['id']: e for e in curated}
    overrides = renderer.load_baxter_sagart_rendering_overrides(ROOT / build_book.DEFAULT_BS_RENDERING_OVERRIDES)
    plan = renderer.build_baxter_sagart_rendering_plan(curated, overrides)
    entries = []
    modes = {}
    for r in records:
        block = build_book.render_integrated_record(r, bs_rendering_plan=plan, curated_entry_by_id=by_id)
        extra = [build_book.sanitize_hand_entry(e['raw_block'])
                 for e in r.get('additional_hand_entries', [])]
        if extra:
            target = rf"\gsctarget{{{r['id']}}}"
            if not block.startswith(target):
                raise ValueError(f"Missing series target for {r['id']}")
            block = target + '\n' + '\n'.join(extra) + '\n' + block[len(target):]
        heading = re.search(r'\\paragraph\{\\textoversetlarge\{[^}]*\}\{\\huge\{([^{}])\}', block)
        entries.append({'id': r['id'], 'start_line': 1, 'raw_block': block,
                        'head': {'characters': [heading.group(1)] if heading and graph(heading.group(1)) else []}})
        modes[r['id']] = r.get('render_mode')
    result, series = index_entries(entries)
    for evidence in result.values():
        for item in evidence:
            item['render_mode'] = modes[item['gsc_id']]
            item['line'] = None  # Line numbers belong to a rendered book, not a model record.
    return result, series


def coverage_gaps(occurrences, groups):
    """List all parsed gaps; shared membership is never a series assignment."""
    group_index = {(g['head'], g['domain']): g for g in groups}
    graphs = collections.defaultdict(list)
    pairs = collections.defaultdict(list)
    for o in occurrences:
        graphs[o['graph']].append(o)
        pairs[(o['graph'], str(o['mc']['original'] or ''))].append(o)
    missing = []
    for graph_value, rows in sorted(graphs.items()):
        if any(o['graph_coverage']['canonical_generated'] for o in rows):
            continue
        overlap = sorted({c['gsc_id'] for o in rows
                          for c in group_index[(o['series_head'], o['domain'])]['dictionary_candidates']})
        missing.append({'graph': graph_value, 'source_rows': sorted({o['xiao_row'] for o in rows}),
                        'overlapping_gsc_ids': overlap,
                        'series_assignment': 'unverified_overlap_only' if overlap else 'unmatched',
                        'status': 'unreviewed evidence'})
    uncertain = []
    for (graph_value, reading), rows in sorted(pairs.items()):
        if not any(o['graph_coverage']['canonical_generated'] for o in rows):
            continue
        if any(o['canonical_reading_status'] == 'matching_provisional' for o in rows):
            continue
        uncertain.append({'graph': graph_value, 'baxter_original': reading,
                          'source_rows': sorted({o['xiao_row'] for o in rows}),
                          'status': 'unmatched_or_unparsed_requires_review'})
    return {'distinct_parsed_graphs': len(graphs), 'missing_graphs': missing,
            'present_graph_readings_requiring_review': uncertain,
            'limitations': ['Unparsed constructions are excluded.',
                            'A nonmatch may be a parser or transcription limitation, not a missing reading.',
                            'A shared member does not establish a series assignment.']}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('preserved',type=Path); p.add_argument('output',type=Path); args=p.parse_args()
    output=args.output.resolve()
    if output==ROOT or ROOT in output.parents: raise ValueError('Private output must be outside repository')
    output.mkdir(mode=0o700,parents=True,exist_ok=True)
    export=json.loads(args.preserved.read_text(encoding='utf-8')); records,audit=import_records(export)
    mand=csv_rows(ROOT/'data/derived/mand2mc.csv'); sheng=csv_rows(ROOT/'data/derived/shengfu.csv'); bs=csv_rows(ROOT/'data/derived/bs_gsr.csv')
    idx=build_mc_index(mand)
    train=[r for i,r in enumerate(mand) if i % 5 != 0]
    heldout=[r for i,r in enumerate(mand) if i % 5 == 0]
    heldout_index=build_mc_index(train)
    validation=collections.Counter()
    for r in heldout:
        if not (r.get('normalized_mc_bs') or '').strip() or not (r.get('normalized_mc_nwh') or '').strip(): continue
        result=convert_mc(r['normalized_mc_bs'],heldout_index)
        if result['status']=='empirical_unique': validation['unique_match' if result['nwh']==r['normalized_mc_nwh'].strip() else 'unique_mismatch']+=1
        else: validation[result['status']]+=1
    indices=[]
    for rows,key in [(mand,'normalized_character'),(sheng,'normalized_character'),(bs,'character')]:
        d=collections.defaultdict(list)
        for r in rows:
            if r.get(key): d[r[key]].append(r)
        indices.append(d)
    import build_book
    extracted = build_book.build_integrated_series.extract_tex_entries.extract_entries(
        (ROOT/'main.tex').read_text(encoding='utf-8'), source_path='main.tex')
    hand,hand_series=index_entries(extracted['entries'])
    canonical,series=integrated_entries(ROOT/'data/entries/integrated_series')
    effective_records = build_book.build_authoritative_records(
        ROOT/'main.tex', ROOT/'data/entries/integrated_series_manifest.json',
        ROOT/'data/entries/canonical_curation', ROOT/build_book.build_integrated_series.DEFAULT_PILOT_SOURCE)
    build_book.apply_effective_editorial_state(effective_records, ROOT/'data/entries/canonical_curation')
    effective_by_id = {record['id']: record for record in effective_records}
    packetidx=collections.defaultdict(list); curationidx=collections.defaultdict(list); integratedidx=collections.defaultdict(list)
    for dirname,target,key in [('series_packets',packetidx,'candidate_characters'),('entries/canonical_curation',curationidx,'all_candidates')]:
        for path in (ROOT/'data'/dirname).glob('*.json'):
            obj=json.loads(path.read_text(encoding='utf-8'))
            for item in obj.get(key,[]):
                g=item.get('character') if isinstance(item,dict) else item
                if isinstance(g,str) and len(g)==1 and graph(g): target[g].append(path.stem)
    for obj in effective_records:
        # Structural association only, never infer rendered membership from candidate lists.
        for g in obj.get('preferred_hand_entry',{}).get('head',{}).get('characters',[]) if obj.get('preferred_hand_entry') else []: integratedidx[g].append(obj['id'])
    occurrences=[]; groups=collections.defaultdict(list)
    for r in records:
        f=r['fields']; mc=hill_convert(f['baxter']['value']); mc['mand2mc_empirical_evidence']=convert_mc(f['baxter']['value'],idx); r['mc_conversion']=mc
        key=(str(f['head']['value'] or ''),str(f['domain']['value'] or ''))
        groups[key].append(r)
        for occ in r['characters_parsed']['occurrences']:
            g=occ['graph']; m,s,b=[i.get(g,[]) for i in indices]; h=hand.get(g,[])
            matched=[x for x in m if same_baxter_category(f['baxter']['value'], x.get('normalized_mc_bs'))]
            mstatus='matching' if matched else ('missing_graph' if not m else 'ambiguous' if not mc.get('syllable') else 'unmatched_reading_requires_review')
            occurrences.append({'graph':g,'offset':occ['offset'],'markers':occ['following_markers'],'xiao_row':r['row'],'source_row':r.get('source_row'),'xiao_record_id':r['id'],'series_head':key[0],'domain':key[1], 'mc':mc,'fanqie':r.get('fanqie'), 'corrected_fanqie':f['corrected_fanqie'], 'traditional_mc':{k:f[k] for k in ('mc_initial','mc_openness','mc_division','mc_rhyme','mc_tone','mc_category')}, 'graph_coverage':{'mand2mc':bool(m),'shengfu':bool(s),'baxter_sagart':bool(b),'hand_authored':any(v['kind'] in ('head','visible_graph') for v in h)}, 'mand2mc_reading_status':mstatus, 'baxter_sagart_reading_status': ('matching' if any((v.get('mc_bs') or '').strip()==mc['normalized_baxter'] for v in b) and mc['normalized_baxter'] else 'missing_graph' if not b else 'unmatched_reading_requires_review'), 'shengfu_reading_status': ('ambiguous_requires_category_comparison' if s else 'missing_graph'), 'hand_reading_status': ('matching_provisional' if mc['nwh'] and any(v.get('mc_nwh_raw')==mc['nwh'] for v in h) else 'missing_graph' if not any(v['kind'] in ('head','visible_graph') for v in h) else 'unmatched_or_unparsed_requires_review'), 'mand2mc':m,'shengfu':s,'baxter_sagart':b,'hand_authored':h,'series_packets':packetidx.get(g,[]),'curation':curationidx.get(g,[]),'integrated_head_associations':integratedidx.get(g,[]),'status':STATUS})
            canonical_evidence=canonical.get(g,[])
            occurrences[-1]['canonical_generated'] = canonical_evidence
            occurrences[-1]['graph_coverage']['canonical_generated'] = any(v['kind'] in ('head','visible_graph') for v in canonical_evidence)
            occurrences[-1]['canonical_reading_status'] = ('matching_provisional' if mc['nwh'] and any(v.get('mc_nwh_raw')==mc['nwh'] for v in canonical_evidence) else 'missing_graph' if not occurrences[-1]['graph_coverage']['canonical_generated'] else 'unmatched_or_unparsed_requires_review')
    grouped=[]
    for (head,domain),rows in groups.items():
        chars={o['graph'] for r in rows for o in r['characters_parsed']['occurrences']}; candidates=[]
        for gid,existing in series.items():
            intersection=chars & existing
            if intersection:
                candidates.append({'gsc_id':gid,'shared':sorted(intersection),'xiao_only_observed':sorted(chars-existing),'dictionary_only_observed':sorted(existing-chars),'xiao_overlap':len(intersection)/len(chars) if chars else None,'dictionary_overlap':len(intersection)/len(existing) if existing else None,'classification':'exact_observed_membership' if chars==existing else 'partial_observed_membership','head_shared':head in intersection,'assignment_status':'unverified_overlap_only','qualification':'Shared members do not establish assignment of any other graph. Gaps may reflect coverage or parsing, not analytical disagreement.'})
        grouped.append({'head':head,'domain':domain,'record_rows':[r['row'] for r in rows], 'members':sorted(chars),'quarantined_rows':[r['row'] for r in rows if r['characters_parsed']['status']=='awaiting manuscript'], 'secondary_components':sorted({str(r['fields']['secondary']['value']) for r in rows if r['fields']['secondary']['value'] is not None}), 'dictionary_candidates':candidates, 'status':STATUS})
    reverse=collections.Counter(c['gsc_id'] for g in grouped for c in g['dictionary_candidates'])
    for g in grouped:
        g['relationship_flags']={'possible_merger':len(g['dictionary_candidates'])>1,'possible_split':any(reverse[c['gsc_id']]>1 for c in g['dictionary_candidates']),'unmatched':not g['dictionary_candidates']}
    dossiers=json.loads((ROOT/'data/baxter_sagart/series_crosswalk_draft.json').read_text(encoding='utf-8'))['migration_dossiers']
    dossierlinks=[{'bs_group_id':d['bs_group_id'],'member_gsc_ids':d.get('member_gsc_ids',[]),'xiao_series':[{'head':g['head'],'domain':g['domain']} for g in grouped if any(c['gsc_id'] in d.get('member_gsc_ids',[]) for c in g['dictionary_candidates'])]} for d in dossiers]
    pilot_rows={gid:{row for g in grouped if any(c['gsc_id']==gid for c in g['dictionary_candidates']) for row in g['record_rows']} for gid in ['01-01','03-12','01-18','18-01']}
    pilots={gid:{'series_packet':json.loads((ROOT/f'data/series_packets/{gid}.json').read_text(encoding='utf-8')) if (ROOT/f'data/series_packets/{gid}.json').exists() else None,'integrated':effective_by_id.get(gid),'xiao_series':[g for g in grouped if any(c['gsc_id']==gid for c in g['dictionary_candidates'])], 'xiao_records':[r for r in records if r['row'] in pilot_rows[gid]]} for gid in ['01-01','03-12','01-18','18-01']}
    pilots['geng_related_graphs']=[o for o in occurrences if o['graph'] in ('庚','康','唐')]
    pilots['polyphonic']=[{'graph':g,'records':[{'row':o['xiao_row'],'mc':o['mc']['original']} for o in os]} for g,os in group_occurrences(occurrences).items() if len({str(o['mc']['original']) for o in os})>1][:30]
    pilots['non_xiesheng']=[r for r in records if r['fields']['type']['value'] and '諧聲' not in str(r['fields']['type']['value'])][:30]
    pilots['corrected_fanqie']=[r for r in records if r['fields']['corrected_fanqie']['value'] and r['fields']['corrected_fanqie']['value'] != (r.get('fanqie') or {}).get('value')][:30]
    report={'source_sha256':export['sha256'],'mc_validation':{'method':'historical Mand2MC empirical mapping consistency, deterministic every-fifth-row holdout; this is not conversion accuracy; identical forms can occur in both partitions', 'outcomes':dict(validation)},'audit':audit,'occurrences':len(occurrences),'unique_graphs':len({o['graph'] for o in occurrences}),'graph_coverage':{k:sum(o['graph_coverage'][k] for o in occurrences) for k in ('mand2mc','shengfu','baxter_sagart','hand_authored','canonical_generated')},'reading_status':dict(collections.Counter(o['mand2mc_reading_status'] for o in occurrences)), 'mc_conversion':dict(collections.Counter(r['mc_conversion']['status'] for r in records)), 'series_count':len(grouped),'series_unmatched':sum(g['relationship_flags']['unmatched'] for g in grouped),'dossiers_cross_referenced':len(dossierlinks),'limitations':['Rows with ambiguous graph notation are quarantined in full.', 'Series group identity is provisional: literal head and literal domain.', 'Absence in an observed subset is not evidence of contradiction.', 'Parsed category comparison is provisional and does not establish a lexical identification.', 'Hand-authored reading associations are provisional; complex TeX may not be parsed.']}
    questions=[{'id':'Q01','question':'What do the graph-list symbols, brackets and ideographic descriptions mean?', 'rows':[r['row'] for r in records if r['characters_parsed']['status']=='awaiting manuscript'],'status':'awaiting manuscript'}, {'id':'Q02','question':'How should numbered heads, secondary components and multiline domains define series boundaries?', 'status':'awaiting manuscript'}, {'id':'Q03','question':'What are the definitions and evidential implications of every classification?', 'status':'awaiting manuscript'}, {'id':'Q04','question':'How should the initial and rhyme analyses and reference OC form be interpreted?', 'status':'awaiting manuscript'}, {'id':'Q05','question':'What causes disagreements and missing head or secondary-component values between worksheets?', 'discrepancies':audit['discrepancies'], 'status':'awaiting manuscript'}, {'id':'Q06','question':'Which corrected fanqie are editorial corrections and what evidence supports them?', 'rows':[r['row'] for r in records if r['fields']['corrected_fanqie']['value']], 'status':'awaiting manuscript'}]
    manifest={k:export[k] for k in ('source','sha256','author','version_date','provenance','status')}
    for name,obj in [('source_manifest.json',manifest),('manuscript_questions.json',questions),('import_audit.json',audit),('records.json',records),('character_readings.json',occurrences),('series_crosswalk.json',grouped),('migration_dossier_crosswalk.json',dossierlinks),('pilot_dossiers.json',pilots),('coverage_report.json',report),('coverage_gaps.json',coverage_gaps(occurrences,grouped))]: write_json(output/name,obj)
    lines=['# Xiao 2026: private preliminary editorial report', '', 'Unpublished working evidence; do not distribute or promote automatically.', '', '## Import', '', f"- Substantive linked rows: {audit['linked_records']}; unique source rows: {audit['unique_linked_source_rows']}.", f"- Head-only rows: {len(audit['head_only_rows'])}; unresolved links: {len(audit['unresolved_links'])}.", f"- Differences by type: {json.dumps(audit['discrepancy_kinds'], ensure_ascii=False)}.", f"- Graph-list parsing statuses: {json.dumps(audit['graph_list_status'], ensure_ascii=False)}.", '', '## Coverage and comparison', '', f"- Parsed occurrences: {len(occurrences)}; distinct observed graphs: {report['unique_graphs']}.", f"- Occurrence-level graph coverage: {json.dumps(report['graph_coverage'], ensure_ascii=False)}.", f"- Mand2MC reading statuses: {json.dumps(report['reading_status'], ensure_ascii=False)}.", f"- MC conversion: {json.dumps(report['mc_conversion'], ensure_ascii=False)}; held-out validation: {json.dumps(dict(validation), ensure_ascii=False)}.", f"- Provisional head/domain groups: {len(grouped)}; unmatched against observed generated-book members: {report['series_unmatched']}.", f"- Existing migration dossiers cross-referenced: {len(dossierlinks)}.", '', 'Counts exclude quarantined graph constructions and may reflect incomplete parsing or source coverage. Nonmatching readings need investigation and are not automatically contradictions.', '', '## Editorial priorities', '', '1. Resolve the notation and head/domain definitions with the explanatory manuscript.', '2. Review exact source records in pilot_dossiers.json against each existing series hierarchy, beginning with 古, 庚/康/唐, 虍 and 可.', '3. Check ambiguous or unsupported MC forms and the original and corrected fanqie before asserting reading matches.', '4. Review the existing migration dossiers and distinguish gaps in coverage from analytical mergers, splits or reassignments.', '5. Validate an independently sourced, reading-specific Guangyun gloss link before enrichment.', '', 'These are evidence bundles, not completed editorial decisions. Consult coverage_report.json, import_audit.json and manuscript_questions.json for identifiers and qualifications.', '']
    report_path=output/'editorial_report.md'
    report_path.write_text('\n'.join(lines),encoding='utf-8'); report_path.chmod(0o600)
    print('Private crosswalk files written; inspect editorial_report.md and import_audit.json for results.')


def group_occurrences(items):
    d=collections.defaultdict(list)
    for item in items: d[item['graph']].append(item)
    return d


if __name__=='__main__': main()
