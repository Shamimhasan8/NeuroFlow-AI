"""Independent audit. No imports from the solver or its domain builder."""
from collections import defaultdict
from itertools import combinations

def audit(data, plan):
    errors = []
    days, width = data['days'], data['slots']
    bookings = defaultdict(list)
    expected = {p+'-'+k for p in data['people'] for k in data['tasks']}
    for key in sorted(expected - set(plan)):
        errors.append('Missing '+key)
    for key in sorted(set(plan) - expected):
        errors.append('Unexpected '+key)
    for pid, person in data['people'].items():
        times, counts = {}, defaultdict(int)
        for kind, task in data['tasks'].items():
            key = pid+'-'+kind
            if key not in plan:
                continue
            row = plan[key]
            if not isinstance(row, dict) or any(type(row.get(k)) is not int for k in ('start','length')):
                errors.append('Malformed '+key)
                continue
            start, length = row['start'], row['length']
            if length != task['length'] or length < 1:
                errors.append('Duration '+key)
                continue
            stop = start + length
            day, at = divmod(start, width)
            if day < 0 or day >= days or at+length > width:
                errors.append('Outside day '+key)
                continue
            counts[day] += length
            times[kind] = (start,stop,day)
            if key in data['locks']:
                if data['locks'][key] != start:
                    errors.append('Locked '+key)
            elif start < data['now']:
                errors.append('Past '+key)
            if not set(range(start,stop)).issubset(person['open']):
                errors.append('Unavailable '+key)
            for resource in task['needs']:
                if not set(range(start,stop)).issubset(data['resources'][resource]):
                    errors.append('Closed '+resource+' '+key)
                for other, lo, hi in bookings[resource]:
                    if start < hi and lo < stop:
                        errors.append('Resource conflict '+other+' '+key)
                bookings[resource].append((key,start,stop))
        if any(v > person['cap'] for v in counts.values()):
            errors.append('Daily limit '+pid)
        for a,b in combinations(times,2):
            x,y = sorted([times[a],times[b]])
            if x[1] > y[0]:
                errors.append('Participant conflict '+pid)
            elif x[2] == y[2] and y[0]-x[1] < data['rest']:
                errors.append('Rest '+pid)
        for a,b in data['order']:
            if a in times and b in times and times[a][1] > times[b][0]:
                errors.append('Dependency '+pid)
        for a,b in person['separate']:
            if a in times and b in times and times[a][2] == times[b][2]:
                errors.append('Incompatible '+pid)
    return errors

def accept(data, plan, approved=False):
    if approved is not True:
        raise PermissionError('Coordinator approval required')
    errors = audit(data,plan)
    if errors:
        raise ValueError(errors)
    return {k:dict(v) for k,v in plan.items()}

