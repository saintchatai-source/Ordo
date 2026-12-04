"""Shared structural checks for the research track's canonical count cells.

Collection verifies raw replay separately. Inference uses the same shape/phase
checks without depending on collection or opening files.
"""
FIELDS={'id','cluster','reverse','wording','a_count','n','attempted'}


def validate_cells(items, rows, phase, *, repeats=None):
    if phase not in ('profile','transfer') or not isinstance(items,list) or not isinstance(rows,list):
        raise ValueError('Planned items and observation rows must be lists for a known phase')
    planned={}
    for item in items:
        if (not isinstance(item,dict) or not isinstance(item.get('id'),str) or not item['id']
                or not isinstance(item.get('cluster'),str) or not item['cluster']
                or item.get('split') not in ('profile','transfer')):
            raise ValueError('Invalid planned item identity')
        if item['id'] in planned:
            raise ValueError('Duplicate planned item identity')
        planned[item['id']]=item
    selected={ident:item for ident,item in planned.items() if item.get('split')==phase}
    if not selected:
        raise ValueError('No planned '+phase+' items')
    expected={(ident,reverse,wording):item['cluster'] for ident,item in selected.items()
              for reverse in (False,True) for wording in (0,1)}
    seen=set()
    for row in rows:
        if not isinstance(row,dict) or set(row)!=FIELDS:
            raise ValueError('Malformed observation fields')
        if (not isinstance(row['id'],str) or type(row['reverse']) is not bool or type(row['wording']) is not int
                or any(type(row[k]) is not int for k in ('n','a_count','attempted'))):
            raise ValueError('Invalid response cell or counts')
        key=(row['id'],row['reverse'],row['wording'])
        if (key not in expected or key in seen or row['cluster']!=expected[key]
                or not 0<=row['a_count']<=row['n']<=row['attempted']
                or repeats is not None and row['attempted']>repeats):
            raise ValueError('Invalid response cell or counts')
        seen.add(key)
    if seen!=set(expected):
        raise ValueError('Missing planned response cells')
    return rows
