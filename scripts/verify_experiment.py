"""Scientific integrity checks on completed artefacts, not synthetic performance."""
from pathlib import Path
import collections,hashlib,json,math,sys
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
episodes=read('data/episodes.json');ids=[e['episode_id'] for e in episodes]
assert len(ids)==len(set(ids)), 'Duplicate episode IDs'
scripts=read('data/scripts.json');by_split=collections.defaultdict(set)
for s in scripts:by_split[s['split']].add(s['clause'])
assert not (by_split['train'] & (by_split['dev'] | by_split['test']))
assert not (by_split['dev'] & by_split['test'])
bykey={e['audio_key']:e for e in episodes}
for key,e in bykey.items():
    f=read('results/features/'+key+'.json')
    assert f['audio_sha256']==hashlib.sha256((ROOT/e['audio']).read_bytes()).hexdigest(), key
    assert f['frames'],key
    assert abs(f['frames'][-1]['t']-e['duration'])<1e-4,key
    assert all(b['t']>a['t'] for a,b in zip(f['frames'],f['frames'][1:])),key
rows=read('results/episodes_results.json')
counts=collections.Counter(r['episode_id'] for r in rows)
assert set(counts)==set(ids),'Missing/extra result episodes'
assert len(set(counts.values()))==1,'Unequal evaluated conditions'
for r in rows:
    if r['command'] is not None:assert abs(r['stop']-r['command']-r['buffer_ms']/1000)<1e-6
    if r['policy']=='privileged_action':
        assert r['action_success'],'Privileged action ceiling violated configured deadline'
    if r['content']=='prefix_reference' and not r['target_present']:
        assert not r['admitted_text'],'Absent target text leaked'
metadata=read('literature/verified_metadata.json')
assert len(metadata)==11 and all(m.get('title') and m.get('authors') for m in metadata.values())
report=dict(status='PASS',episodes=len(episodes),unique_audio_files=len(bykey),result_rows=len(rows),variants_per_episode=next(iter(counts.values())),bibliographic_records=len(metadata),checks=['unique IDs','disjoint exact templates','audio-cache agreement','monotonic prefix times','complete result coverage','fixed-tail consistency','privileged-action ceiling','absent-target oracle','official bibliographic fields'])
if (ROOT/'results/external_results.json').exists():
    external=read('data/external_episodes.json');erows=read('results/external_results.json')
    assert len(external)==54 and len(erows)==270
    for e in external:
        feat=read('results/features/'+e['audio_key']+'.json')
        assert feat['audio_sha256']==hashlib.sha256((ROOT/e['audio']).read_bytes()).hexdigest()
    assert set(r['episode_id'] for r in erows)==set(e['episode_id'] for e in external)
    hrows=read('results/hangover_results.json');assert len(hrows)==2800
    baseline={(r['episode_id'],r['policy']):r for r in rows+erows if r['content']=='speaker' and r['policy'] in ['lexical','learned'] and r['buffer_ms']==80}
    for r in hrows:
        if r['horizon_ms']==0:
            b=baseline[(r['episode_id'],r['policy'])]
            assert all(r[k]==b[k] for k in ['command','action_success','slot_correct','admitted_text'])
    report.update(external_episodes=54,external_rows=270,hangover_rows=2800)
    report['checks']+=['external audio-cache agreement','external complete coverage','hangover zero-horizon equivalence']
(ROOT/'results/integrity_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
