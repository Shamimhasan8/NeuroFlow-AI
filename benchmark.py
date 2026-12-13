"""Run normal and disrupted scenarios under matched hard constraints."""
import csv, json
from pathlib import Path
from engine import generate, greedy, solve, metrics, outage
from validate import audit

def run():
    results=[]
    for size in [4,8,12]:
        for seed in [7,19,41]:
            data=generate(size,seed)
            def record(stage,mode,d,res,old=None):
                plan=res['plan']
                row=dict(size=size,seed=seed,stage=stage,method=mode,status=res['status'],
                         seconds=res['seconds'],violations=len(audit(d,plan)) if plan else None)
                if plan:
                    row.update(metrics(d,plan,old))
                results.append(row)
            record('normal','A',data,greedy(data))
            record('normal','B',data,solve(data,'Resource',limit=.35))
            c=solve(data,limit=.35)
            record('normal','C',data,c)
            old=c['plan']
            if old:
                d=outage(data,old)
                record('outage','A',d,greedy(d),old)
                for code,mode in [('B','Resource'),('C','Patient'),('D','Repair')]:
                    record('outage',code,d,solve(d,mode,old,.35),old)
    with open('results.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in results for k in r)))
        writer.writeheader()
        writer.writerows(results)
    Path('synthetic.json').write_text(json.dumps(generate(8),indent=2))
    import pandas as pd
    df=pd.DataFrame(results)
    print(df.groupby(['stage','method']).agg(dict(visits=['count','mean'],waiting='mean',travel='mean',utilization='mean',active_days='mean',misses='mean',finish='mean',seconds='mean',changed='mean',violations='sum')).round(2).to_string())
    print(df.groupby(['stage','method','status']).size())
    for field,title in [('waiting','Same-day gaps in minutes'),('visits','Participant visits'),('changed','Moved bookings after outage')]:
        subset=df[df.stage==('outage' if field=='changed' else 'normal')]
        svg=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="235" font-family="sans-serif" fill="#163349"><rect width="720" height="235" rx="16" fill="#f2f7fa"/>',f'<text x="24" y="32" font-size="18">{title} · mean by cohort size</text>']
        for i,(n,group) in enumerate(subset.groupby('size')):
            x=24+i*232
            svg.append(f'<text x="{x}" y="62">{n} participants</text>')
            for j,(label,val) in enumerate(group.groupby('method')[field].mean().items()):
                w=130*val/subset[field].max()
                y=78+34*j
                color=['#526784','#5c63aa','#00776d','#ae4e11'][j]
                svg.append(f'<text x="{x}" y="{y+15}">{label}</text><rect x="{x+22}" y="{y}" width="{w}" height="18" rx="3" fill="{color}"/><text x="{x+30+w}" y="{y+15}">{val:.1f}</text>')
        Path(field+'.svg').write_text(''.join(svg)+'</svg>',encoding='utf8')
if __name__=='__main__':
    run()
