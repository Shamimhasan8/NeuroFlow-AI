"""NeuroFlow AI • Independent synthetic scheduling sandbox."""
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from engine import generate, greedy, solve, outage, clock, stamp, differences, metrics
from validate import audit, accept

st.set_page_config(page_title='NeuroFlow AI | Study planner',page_icon='🗓️',layout='wide')
st.markdown("""<style>
[data-testid=stAppViewContainer],.stApp{background:#f5f8fb;color:#123047}
[data-testid=stSidebar]{background:#e7f0f4}
[data-testid=stMainBlockContainer]{padding:3.7rem 4% 3rem;max-width:1460px}
[data-testid=stMetric]{background:white;border:1px solid #dce6ea;padding:12px 16px;border-radius:14px}
[data-testid=stMetricValue]{font-weight:700;letter-spacing:-1px}
[data-testid=stVerticalBlockBorderWrapper]{background:white}
.nf{background:linear-gradient(105deg,#102e47,#13505b);color:white;padding:24px 28px;border-radius:18px;margin-bottom:4px}
.nf small,.brand{letter-spacing:2px;font-weight:700;color:#8fe3ce}
.nf h1{color:white;font-size:2rem;padding:6px 0}.nf span{color:#d2ebec}
.brand{color:#006a64;font-size:14px}.branding{font-size:25px;font-weight:750;letter-spacing:-1px;margin:0 0 10px}
button[data-baseweb=tab]{font-weight:650}
</style>""",unsafe_allow_html=True)
s=st.session_state

@st.cache_data(show_spinner=False)
def base(n,seed,rest):
    d=generate(n,seed,rest)
    return d,greedy(d)

def table(d,plan):
    rows=[]
    for key,booking in sorted(plan.items(),key=lambda x:x[1]['start']):
        pid,k=key.split('-')
        t=booking['start']
        day,start=divmod(t,d['slots'])
        state='Open'
        if key in d['locks']:
            state='Completed' if t+booking['length']<=d['now'] else 'Fixed'
        rows.append(dict(Participant=pid,Day=day+1,Exam=k,Start=clock(start),
                         End=clock(start+booking['length']),Minutes=30*booking['length'],
                         Resources=' + '.join(d['tasks'][k]['needs']),State=state))
    return pd.DataFrame(rows)

with st.sidebar:
    st.markdown('<div class="branding">◈ &nbsp; NeuroFlow AI</div><div class="brand">STUDY WORKSPACE</div>',unsafe_allow_html=True)
    st.caption('Independent research prototype')
    n=st.selectbox('Participants',[4,6,8,10,12],index=2)
    seed=st.selectbox('Synthetic cohort',[7,19,41])
    rest=st.select_slider('Minimum rest (minutes)',[0,30,60],value=30)//30
    mode=st.radio('Planning objective',['Patient','Resource'],horizontal=True)
    st.caption('Patient prioritizes fewer trips and shorter gaps. Resource targets earlier completion and fewer active resource days.')
    weight=st.slider('Cost per moved booking',0,500,250,25)
    st.caption('Applied during cancellation repair only. Changing cohort or rest resets the session plan.')
    if st.button('Reset scenario',width='stretch'):
        s.pop('case',None)
    st.divider()
    st.caption('Synthetic data only · 5 study days · 08:00–15:00 · 30-minute grid. No clinical decisions or real bookings.')

case=(n,seed,rest)
if s.get('case')!=case:
    data,first=base(*case)
    if first['plan'] is None:
        st.warning(first['note'])
        if st.button('Find a feasible starting plan'):
            first=solve(data,'Patient',limit=.35)
            if not first['plan']:
                st.error(first['status']+' · '+first['note'])
                st.stop()
        else:
            st.stop()
    s.update(case=case,data=data,initial=first['plan'],active=first['plan'],draft=None,
             history=[],label='Starting schedule',status=first['status'],last=None)

st.markdown('<div class="nf"><small>RESEARCH OPERATIONS &nbsp; / &nbsp; SYNTHETIC STUDY</small><h1>Appointment planner</h1><span>Less waiting. Less travelling. Better research.</span></div>',unsafe_allow_html=True)
a,b,c=st.columns([1,1.2,1.15])
opt=a.button('Optimize schedule',type='primary',disabled=bool(s.draft) or 'outage' in s.data,width='stretch')
cancel=b.button('Simulate scanner outage',disabled=bool(s.draft) or 'outage' in s.data,width='stretch')
if c.button('Discard proposal',disabled=not s.draft,width='stretch'):
    s.draft=None
    st.rerun()
if opt or cancel:
    with st.spinner('Searching and checking every booking…'):
        target=outage(s.data,s.active) if cancel else s.data
        result=solve(target,'Repair' if cancel else mode,s.active if cancel else None,.35,weight)
        if result['plan'] is None:
            st.error(result['status']+' · '+result['note']+' Current schedule unchanged.')
        else:
            s.draft=dict(data=target,plan=result['plan'],status=result['status'],seconds=result['seconds'],
                         label='Outage repair' if cancel else mode+' optimization')
            st.rerun()
draft=s.draft
d=draft['data'] if draft else s.data
plan=draft['plan'] if draft else s.active
status=draft['status'] if draft else s.status
label=draft['label'] if draft else s.label
errors=audit(d,plan)
if errors:
    st.error(str(errors))
    st.stop()
old=s.active if draft else s.initial
old_data=s.data if draft else generate(*case)
before,after=metrics(old_data,old),metrics(d,plan,old)
if 'outage' in d:
    event=d['outage']
    st.warning(f"Scanner offline for 60 min on {stamp(d,event['start'])}. Affected booking {event['key']}. {len(d['locks'])} protected bookings, including {event['fixed']}.")
if draft:
    left,right=st.columns([3,1])
    left.info(f"Review only · {after['changed']} of {len(plan)} bookings move. The approved plan is unchanged.")
    if right.button('Approve changes',type='primary',width='stretch'):
        approved=accept(d,plan,True)
        s.history.append(dict(action=label,changes=differences(d,s.active,approved)))
        s.update(active=approved,data=d,label=label,status=status,draft=None)
        st.rerun()
st.markdown(f"**{label}** &nbsp; · &nbsp; {status} &nbsp; · &nbsp; :green[✓ {len(plan)} bookings validated]"+(f" &nbsp; · &nbsp; {draft['seconds']:.2f} s" if draft else ''))
for col,(key,title,unit) in zip(st.columns(4),[('visits','Hospital visits',''),('waiting','Same-day gaps',' min'),('travel','Round-trip travel',' min'),('misses','Preference misses','')]):
    delta=after[key]-before[key]
    col.metric(title,f"{after[key]:,}{unit}",f'{delta:+}{unit}' if delta else None,delta_color='inverse')
st.caption('Changes compared with '+('the current plan.' if draft else 'the starting plan.')+' Gaps include required rest. Travel uses fictional round-trip estimates.')
df=table(d,plan)
timeline,compare,capacity,validation,export,report=st.tabs(['Timeline','Compare','Resources','Validation','Export','Study results'])
with timeline:
    x,y=st.columns([2,1])
    who=x.selectbox('Participant',['All participants',*d['people']])
    day=y.selectbox('Study day',['All days',*range(1,d['days']+1)])
    view=df.copy()
    if who!='All participants':
        view=view[view.Participant==who]
        person=d['people'][who]
        st.caption(f"{who} · {person['travel']} min per round trip · Prefers "+('late' if person['preferred'] else 'early')+f" starts · Daily activity cap {person['cap']*30} min")
    if day!='All days':
        view=view[view.Day==day]
    if view.empty:
        st.info('No bookings in this selection.')
    else:
        fig=go.Figure()
        def hour(t):
            return int(t[:2])+int(t[-2:])/60
        names=lambda rows: ['D'+str(row.Day)+'  /  '+row.Participant for row in rows.itertuples()]
        for k,color in zip(d['tasks'],['#176c9b','#6750a4','#008373']):
            part=view[view.Exam==k]
            fig.add_bar(y=names(part),x=part.Minutes/60,base=[hour(t) for t in part.Start],orientation='h',
                        marker_color=color,name=k,width=.67,text=part.Start,textposition='inside',
                        insidetextfont_color='white',customdata=part[['Start','End','Resources','State']],
                        hovertemplate='%{y} · '+k+'<br>%{customdata[0]}–%{customdata[1]}<br>%{customdata[2]} · %{customdata[3]}<extra></extra>')
        fig.update_layout(height=max(245,38*len(set(names(view)))+90),barmode='overlay',
                          plot_bgcolor='white',paper_bgcolor='white',font_color='#203d53',margin=dict(l=5,r=10,t=44,b=12),
                          legend=dict(orientation='h',y=1.14),yaxis=dict(categoryorder='array',categoryarray=sorted(set(names(view))),autorange='reversed'),
                          xaxis=dict(range=[8,15],dtick=1,ticksuffix=':00',gridcolor='#dce8ed'))
        st.plotly_chart(fig,width='stretch',config={'displayModeBar':False})
        st.dataframe(view,hide_index=True,width='stretch')
with compare:
    st.subheader('What changed?')
    st.dataframe(pd.DataFrame([{'Measure':title,'Before':before[k],'After':after[k],'Difference':round(after[k]-before[k],2)}
        for k,title in [('visits','Visits'),('waiting','Gaps (min)'),('travel','Travel (min)'),('misses','Preference misses'),
                        ('active_days','Active resource days'),('finish','Completion block'),('utilization','Capacity used (%)')]]),hide_index=True,width='stretch')
    st.caption('Completion block counts 30-minute working periods from Day 1. Lower is earlier. More active days can mean less concentrated work.')
    if after['changed']:
        st.dataframe(differences(d,old,plan),hide_index=True,width='stretch')
    else:
        st.info('Optimize to compare a proposal with the current schedule.')
    for i,record in enumerate(s.history):
        with st.expander(f"Approval {i+1} · {record['action']}"):
            st.write(record['changes'])
with capacity:
    st.subheader('Resource availability')
    selected=st.selectbox('Resource day',range(1,d['days']+1))
    slots=range((selected-1)*d['slots'],selected*d['slots'])
    z=[]
    for r,available in d['resources'].items():
        busy={t for k,v in plan.items() if r in d['tasks'][k.split('-')[1]]['needs'] for t in range(v['start'],v['start']+v['length'])}
        z.append([0 if t not in available else 2 if t in busy else 1 for t in slots])
    heat=go.Figure(go.Heatmap(z=z,x=[clock(t%d['slots']) for t in slots],y=list(d['resources']),
          colorscale=[[0,'#475b70'],[.5,'#d6f2eb'],[1,'#007869']],zmin=0,zmax=2,xgap=3,ygap=3,
          text=[['Closed' if i==0 else 'Free' if i==1 else 'Booked' for i in row] for row in z],
          hovertemplate='%{y} · %{x} · %{text}<extra></extra>',showscale=False))
    heat.update_layout(height=280,margin=dict(l=1,r=4,t=8,b=5))
    st.plotly_chart(heat,width='stretch')
    st.caption('Slate = closed · Pale mint = free · Teal = booked. Hover for exact status.')
    st.write(f"Full horizon utilization **{after['utilization']}%** across staff and equipment.")
with validation:
    st.success(f'{len(plan)} of {len(d["tasks"])*n} required appointments · 0 violations')
    st.write('The validator reads the output independently of CP-SAT. It checks duration, coverage, operating hours, participant availability, staff and equipment collisions, rest, prerequisites, daily limits, incompatibilities and locked starts.')
    st.caption('Synthetic feasibility only. No clinical prerequisites have been verified.')
    if d['locks']:
        st.dataframe(df[df.State!='Open'],hide_index=True)
with export:
    st.subheader('Current schedule')
    if draft:
        st.info('Approve or discard the proposal before exporting.')
    else:
        st.download_button('Download CSV',df.to_csv(index=False),'neuroflow.csv','text/csv')
        html='<meta charset="utf-8"><title>NeuroFlow schedule</title><style>body{font:14px Arial}td,th{padding:6px}table{border-collapse:collapse}</style><h1>NeuroFlow AI · Synthetic schedule</h1><p>Research demonstration only. Use Print to save a PDF.</p>'+df.to_html(index=False)
        st.download_button('Printable schedule',html,'schedule.html','text/html')
with report:
    st.subheader('Benchmark · 9 synthetic cohorts')
    runs=pd.read_csv(Path(__file__).with_name('results.csv'))
    st.caption('A = greedy · B = resource · C = patient · D = repair. Means use returned plans only. The disruption comparison starts from C.')
    st.dataframe(runs.groupby(['stage','method']).agg(valid=('visits','count'),visits=('visits','mean'),gaps_min=('waiting','mean'),travel_min=('travel','mean'),moves=('changed','mean'),seconds=('seconds','mean')).round(2).reset_index(),hide_index=True)
    st.write('Fewer visits came with later completion on average. Preserving bookings after a closure reduced disruption but increased travel compared with an unconstrained change count.')
    st.download_button('Download experiment results',runs.to_csv(index=False),'results.csv','text/csv')

