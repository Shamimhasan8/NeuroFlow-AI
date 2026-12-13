"""Synthetic, single-site research logistics. All units are 30-minute blocks."""
import random
from copy import deepcopy
from time import perf_counter
from ortools.sat.python import cp_model as cp
from validate import audit

def generate(n=5, seed=7, rest=1):
    rng = random.Random(seed)
    width, days = 14, 5
    slots = list(range(days*width))
    tasks = {'Intake':dict(length=1,needs=['Coordinator']),
             'Task':dict(length=2,needs=['Assessor','Room']),
             'Scan':dict(length=2,needs=['Operator','Scanner'])}
    resources = {r:[t for t in slots if t%width not in closed]
                 for r,closed in [('Coordinator',[7]),('Assessor',[5]),('Room',[]),
                                  ('Operator',[6]),('Scanner',[6])]}
    people = {}
    for i in range(n):
        skip = rng.randrange(1,days)
        offset = rng.randrange(3)
        people[f'P{i+1:02}'] = dict(open=[t for t in slots if t//width!=skip and t%width>=offset],
            travel=rng.choice([30,60,90,120]),preferred=rng.randrange(2),cap=5 if i%4!=3 else 4,
            separate=[['Intake','Scan']] if i%5==4 else [])
    return dict(days=days,slots=width,tasks=tasks,people=people,resources=resources,
                order=[['Intake','Task'],['Task','Scan']],rest=rest,locks={},now=0,seed=seed)

def domain(d,p,k):
    task=d['tasks'][k]
    key=p+'-'+k
    a=set(d['people'][p]['open'])
    for r in task['needs']:
        a.intersection_update(d['resources'][r])
    return [t for t in sorted(a) if (t == d['locks'][key] if key in d['locks'] else t>=d['now'])
            and t%d['slots']+task['length']<=d['slots']
            and all(t+i in a for i in range(task['length']))]

def outcome(d, plan, status, start, note=''):
    if plan is not None:
        issues=audit(d,plan)
        if issues:
            raise ValueError('Rejected invalid result: '+str(issues))
    return dict(plan=plan,status=status,seconds=round(perf_counter()-start,5),note=note)

def greedy(d):
    start=perf_counter()
    plan={}
    # Reserve completed and fixed intervals before filling the remaining chain.
    for key,t in d['locks'].items():
        plan[key]=dict(start=t,length=d['tasks'][key.split('-')[1]]['length'])
    for k,task in d['tasks'].items():
        for p in d['people']:
            key=p+'-'+k
            if key in plan:
                continue
            for t in domain(d,p,k):
                plan[key]=dict(start=t,length=task['length'])
                if all(e.startswith('Missing ') for e in audit(d,plan)):
                    break
            else:
                return outcome(d,None,'UNKNOWN',start,'Earliest-fit stalled at '+key+'. This is not a proof of infeasibility.')
    if audit(d,plan):
        return outcome(d,None,'UNKNOWN',start,'Conflicting reservations')
    return outcome(d,plan,'FEASIBLE',start)

def solve(d, mode='Patient', old=None, limit=1.5, change_weight=250):
    if mode not in ('Resource','Patient','Repair'):
        raise ValueError(mode)
    start=perf_counter()
    m=cp.CpModel()
    W,D=d['slots'],d['days']
    horizon=D*W
    people=d['people']
    resources={r:[] for r in d['resources']}
    starts,ends,burden,changes,open_days={},[],[],[],{}
    for p,person in people.items():
        days,at,flags={}, {}, {}
        for k,task in d['tasks'].items():
            key=p+'-'+k
            options=domain(d,p,k)
            if not options:
                return outcome(d,None,'INFEASIBLE',start,key+' has no available start after hours, resource and lock checks.')
            s=starts[key]=m.new_int_var_from_domain(cp.Domain.from_values(options),key)
            duration=task['length']
            it=m.new_fixed_size_interval_var(s,duration,key)
            ends.append(s+duration)
            days[k]=m.new_int_var(0,D-1,'day')
            at[k]=m.new_int_var(0,W-1,'time')
            m.add(s==days[k]*W+at[k])
            miss=m.new_bool_var('preference')
            m.add(at[k]>=W//2).only_enforce_if(miss if not person['preferred'] else ~miss)
            m.add(at[k]<W//2).only_enforce_if(~miss if not person['preferred'] else miss)
            burden.append(3*miss)
            for r in task['needs']:
                resources[r].append(it)
            for day in range(D):
                f=flags[k,day]=m.new_bool_var('on_day')
                m.add(days[k]==day).only_enforce_if(f)
                m.add(days[k]!=day).only_enforce_if(~f)
                for r in task['needs']:
                    open_days.setdefault((r,day),[]).append(f)
            if old and key in old:
                moved=m.new_bool_var('changed')
                m.add(s!=old[key]['start']).only_enforce_if(moved)
                m.add(s==old[key]['start']).only_enforce_if(~moved)
                changes.append(moved)
                if old[key]['start'] in options:
                    m.add_hint(s,old[key]['start'])
        for day in range(D):
            m.add(sum(task['length']*flags[k,day] for k,task in d['tasks'].items())<=person['cap'])
        for a,b in person['separate']:
            m.add(days[a]!=days[b])
        # The scenario defines a complete sequential route. Only adjacent gaps count.
        for a,b in d['order']:
            end=starts[p+'-'+a]+d['tasks'][a]['length']
            gap=starts[p+'-'+b]-end
            m.add(gap>=0)
            same=m.new_bool_var('same_day')
            m.add(days[a]==days[b]).only_enforce_if(same)
            m.add(days[a]!=days[b]).only_enforce_if(~same)
            wait=m.new_int_var(0,W,'gap')
            m.add(wait==gap).only_enforce_if(same)
            m.add(wait>=d['rest']).only_enforce_if(same)
            m.add(wait==0).only_enforce_if(~same)
            burden.extend([(60+person['travel']//3)*(1-same),5*wait])
    for intervals in resources.values():
        m.add_no_overlap(intervals)
    active=[]
    for group in open_days.values():
        used=m.new_bool_var('used')
        m.add_max_equality(used,group)
        active.append(used)
    last=m.new_int_var(0,horizon,'finish')
    m.add_max_equality(last,ends)
    m.minimize(last+sum(active)+(0 if mode=='Resource' else sum(burden))+
               (change_weight*sum(changes) if mode=='Repair' else 0))
    solver=cp.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.random_seed=42
    solver.parameters.max_deterministic_time=limit
    solver.parameters.max_time_in_seconds=12
    status=solver.solve(m)
    label=solver.status_name(status)
    if status not in (cp.OPTIMAL,cp.FEASIBLE):
        msg={'INFEASIBLE':'No joint assignment satisfies all windows, capacity, ordering and locks.',
             'UNKNOWN':'Search stopped without an incumbent. Feasibility remains unknown.'}
        return outcome(d,None,label,start,msg.get(label,'Model rejected'))
    plan={k:dict(start=solver.value(v),length=d['tasks'][k.split('-')[1]]['length']) for k,v in starts.items()}
    return outcome(d,plan,label,start)

def metrics(d,plan,old=None):
    if audit(d,plan):
        raise ValueError('Metrics require a validated plan')
    W=d['slots']
    visits=wait=travel=miss=busy=0
    used=set()
    for pid,person in d['people'].items():
        groups={}
        for k,task in d['tasks'].items():
            a=plan[pid+'-'+k]
            t=a['start']
            groups.setdefault(t//W,[]).append((t,t+a['length']))
            miss+=int((t%W>=W//2)!=person['preferred'])
            busy+=a['length']*len(task['needs'])
            used.update((r,t//W) for r in task['needs'])
        visits+=len(groups)
        travel+=person['travel']*len(groups)
        for rows in groups.values():
            rows.sort()
            wait+=sum(b[0]-a[1] for a,b in zip(rows,rows[1:]))*30
    return dict(visits=visits,waiting=wait,travel=travel,misses=miss,active_days=len(used),
                utilization=round(100*busy/sum(map(len,d['resources'].values())),2),
                finish=max(a['start']+a['length'] for a in plan.values()),
                changed=sum(plan[k]!=v for k,v in (old or {}).items()))

def outage(data,old):
    d=deepcopy(data)
    scans=sorted((v['start'],k) for k,v in old.items() if k.endswith('-Scan'))
    t,key=scans[len(scans)//2]
    d['now']=min(v['start']+v['length'] for v in old.values())
    d['locks']={k:v['start'] for k,v in old.items() if v['start']<d['now']}
    fixed=next((k for k in sorted(old) if k not in d['locks'] and not k.endswith('-Scan')),None)
    if fixed:
        d['locks'][fixed]=old[fixed]['start']
    d['resources']['Scanner']=[s for s in d['resources']['Scanner'] if not t<=s<t+old[key]['length']]
    d['outage']=dict(start=t,key=key,fixed=fixed)
    return d

def clock(t):
    return f'{8+t//2:02}:{30*(t%2):02}'

def stamp(d,t):
    return f"Day {1+t//d['slots']} · {clock(t%d['slots'])}"

def differences(d,old,plan):
    return [dict(Booking=k,Before=stamp(d,old[k]['start']),After=stamp(d,v['start']),
            Reason=('Scanner closure' if k==d.get('outage',{}).get('key') else 'Joint schedule adjustment'))
            for k,v in plan.items() if v!=old[k]]

