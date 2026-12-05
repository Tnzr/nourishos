from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
import math

OUT = Path(__file__).resolve().parents[1] / 'assets' / 'diagrams'
OUT.mkdir(parents=True, exist_ok=True)

COLORS = {
    'bg': '#F7F5ED', 'ink': '#17352B', 'muted': '#5E6D65', 'green': '#2E7D5B',
    'light': '#DDEEE3', 'lime': '#A8C256', 'orange': '#E69A3C', 'blue': '#44779E',
    'red': '#BF644C', 'white': '#FFFFFF', 'line': '#7C9187', 'dark': '#102820'
}

def canvas(title, subtitle):
    fig, ax = plt.subplots(figsize=(16, 9), dpi=140)
    fig.patch.set_facecolor(COLORS['bg']); ax.set_facecolor(COLORS['bg'])
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis('off')
    ax.text(0.6, 8.45, title, fontsize=25, fontweight='bold', color=COLORS['ink'], va='top')
    ax.text(0.6, 7.9, subtitle, fontsize=11.5, color=COLORS['muted'], va='top')
    ax.plot([0.6, 15.4], [7.65, 7.65], color=COLORS['lime'], lw=3)
    return fig, ax

def box(ax, x, y, w, h, title, body='', fc='light', ec='green', fontsize=10.5):
    p = FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.03,rounding_size=0.13',fc=COLORS[fc],ec=COLORS[ec],lw=1.7)
    ax.add_patch(p)
    ax.text(x+w/2,y+h-0.22,title,ha='center',va='top',fontsize=fontsize+1,fontweight='bold',color=COLORS['ink'])
    if body:
        ax.text(x+w/2,y+h-0.62,body,ha='center',va='top',fontsize=fontsize-0.5,color=COLORS['muted'],linespacing=1.28)
    return (x,y,w,h)

def arrow(ax, a, b, color='line', rad=0):
    x1,y1,w1,h1=a; x2,y2,w2,h2=b
    start=(x1+w1,y1+h1/2); end=(x2,y2+h2/2)
    if abs((y1+h1/2)-(y2+h2/2))>1.5 or x2<x1:
        start=(x1+w1/2,y1); end=(x2+w2/2,y2+h2)
    arr=FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=15,lw=1.8,color=COLORS[color],connectionstyle=f'arc3,rad={rad}')
    ax.add_patch(arr)

def save(fig, name):
    fig.savefig(OUT/name,bbox_inches='tight',facecolor=COLORS['bg'])
    plt.close(fig)

def flow(name,title,subtitle,steps,colors=None,cols=None):
    fig,ax=canvas(title,subtitle)
    n=len(steps); cols=cols or n; rows=math.ceil(n/cols)
    w=13.9/cols; h=1.9 if rows==1 else 1.35
    positions=[]
    for i,(t,b) in enumerate(steps):
        row=i//cols; col=i%cols
        x=0.8+col*(w+0.35); y=(4.55 if rows==1 else 5.85)-row*2.35
        c=(colors or ['light','light','light','light','light','light'])[i%len(colors or [])] if colors else 'light'
        positions.append(box(ax,x,y,w,h,t,b,fc=c))
    for i in range(n-1):
        if (i+1)%cols!=0: arrow(ax,positions[i],positions[i+1])
    save(fig,name)

# 1 system context
fig,ax=canvas('NourishOS System Context','Actors, evidence sources, intelligence platform, and action outputs')
center=box(ax,5.35,3.15,5.3,2.35,'NourishOS Core','Snowflake evidence model\nDerived indicators\nGemma action-plan generation',fc='white',ec='green',fontsize=12)
actors=[('Residents &\nCommunity Groups','access resources\norganize local action',1.0,5.5,'light'),('City / County\nPlanners','prioritize interventions\nexport development plans',1.0,2.1,'light'),('State & Economic\nDevelopment Officials','compare regions\nallocate investment',11.8,5.5,'light'),('Food Councils\n& Nonprofits','target programs\nbuild grant evidence',11.8,2.1,'light')]
for t,b,x,y,c in actors:
    node=box(ax,x,y,3.0,1.45,t,b,fc=c)
    arrow(ax,node,center,rad=0.08 if x<5 else -0.08)
outs=[('Public Data','USDA · Census · CDC · FEMA\nlocal food assets',5.75,0.35),('Action Outputs','maps · evidence packs\nplans · KPIs · exports',8.65,0.35)]
for t,b,x,y in outs: box(ax,x,y,2.7,1.15,t,b,fc='light',ec='orange')
ax.text(8,6.65,'Evidence in  →  intelligence out  →  coordinated action',ha='center',fontsize=13,color=COLORS['green'],fontweight='bold')
save(fig,'system-context.png')

# 2 data pipeline
flow('data-pipeline.png','NourishOS Data Pipeline','From fragmented public datasets to governed application features',
 [('Acquire','USDA\nCensus\nCDC\nFEMA'),('Register','source metadata\nvintage\nlicense/caveats'),('Load RAW','immutable extracts\nload audit'),('Stage','type · clean\njoin GEOIDs'),('Score','normalize\nweight\nvalidate'),('Serve','app views\ncached demo extracts')],colors=['light','light','white','white','light','white'],cols=6)

# 3 snowflake lineage as layered diagram
fig,ax=canvas('Snowflake Medallion Lineage','Schema separation keeps source evidence, transformations, features and app reads auditable')
layers=[('RAW','source extracts\nimmutable source columns',0),('STAGED','canonical observations\nGEOIDs · units · vintages',1),('FEATURES','geography mart\nnormalized scores',2),('APP','stable read views\nevidence-pack API',3),('META','sources · methodology\nload audit',4)]
for i,(t,b,idx) in enumerate(layers):
    x=0.8+i*3.0
    node=box(ax,x,3.7,2.55,2.15,t,b,fc='white' if i in (2,3) else 'light',ec='green' if i in (2,3) else 'blue',fontsize=11)
    if i<4: arrow(ax,node,(x+2.65,3.7,0.2,2.15))
ax.text(8,2.45,'Every derived score carries methodology_version + source lineage',ha='center',fontsize=13,color=COLORS['orange'],fontweight='bold')
save(fig,'snowflake-lineage.png')

# 4 indicator framework
fig,ax=canvas('Food Sovereignty Indicator Framework','Original indicators remain visible while derived signals synthesize decision-relevant patterns')
center=box(ax,5.7,3.35,4.6,1.8,'Food Sovereignty Score','transparent prototype composite\n0–100 normalized scale',fc='white',ec='green',fontsize=12)
items=[('Access','retail proximity\nvehicle/transit',1.0,5.65),('Affordability','poverty · meal cost\nbudget shortfall',4.1,5.65),('Health','diabetes · obesity\nhypertension',7.3,5.65),('Production','land · farms\nurban agriculture',10.6,5.65),('Infrastructure','aggregation\nprocessing · storage',12.9,3.3),('Resilience','hazards · vulnerability\nredundancy',1.0,3.3)]
for t,b,x,y in items:
    node=box(ax,x,y,2.55,1.35,t,b,fc='light')
    arrow(ax,node,center,rad=0.05)
ax.text(8,2.2,'Design rule: every score links back to raw observations, units, vintages and confidence flags',ha='center',fontsize=12.5,color=COLORS['muted'])
save(fig,'indicator-framework.png')

# 5 scoring pipeline
flow('scoring-pipeline.png','Derived Signal Scoring Pipeline','Deterministic, inspectable transformations before any AI narrative is generated',
 [('Raw observation','value + unit\nsource + year'),('Validate','range checks\nmissingness\nGEO join'),('Normalize','0–100 percentile\nwithin geography'),('Orient','need vs capacity\ndirection explicit'),('Weight','methodology YAML\nversioned inputs'),('Publish','score mart +\ndata completeness')],colors=['light','white','white','white','light','white'],cols=6)

# 6 evidence AI loop
fig,ax=canvas('Evidence-Bound Gemma Planning Loop','Gemma explains only the structured evidence pack; validation catches unsupported claims')
steps=[('Feature mart','governed indicators'),('Evidence pack','JSON + citations\nunits + vintages'),('Gemma planner','stakeholder-specific\nmultilingual narrative'),('Validator','numeric whitelist\nclaim/source checks'),('Human review','community + official\napproval workflow')]
positions=[]
for i,(t,b) in enumerate(steps):
    positions.append(box(ax,0.8+i*3.0,4.15,2.55,1.55,t,b,fc='white' if i==2 else 'light',ec='orange' if i==2 else 'green'))
for i in range(len(positions)-1): arrow(ax,positions[i],positions[i+1])
box(ax,4.7,1.55,6.6,1.05,'Guardrail','No invented numbers · uncertainty disclosed · association ≠ causation · data vintage visible',fc='light',ec='red',fontsize=11)
save(fig,'evidence-ai-loop.png')

# 7 user journey
flow('user-journey.png','Stakeholder User Journey','One evidence base supports different decisions without hiding the underlying data',
 [('Select geography','state · county\ntract search'),('Inspect map','original layers\nderived signals'),('Compare signals','needs · assets\nrisk · opportunity'),('Choose stakeholder','resident · nonprofit\ncity · state'),('Generate plan','phases · partners\nKPIs · risks'),('Export / act','grant evidence\npublic proposal')],colors=['light','light','white','white','light','white'],cols=6)

# 8 deployment architecture
fig,ax=canvas('Hackathon Deployment Architecture','Cost-conscious deployment with reliable demo fallback')
left=box(ax,0.8,4.4,3.25,1.55,'Client','Streamlit / browser\nmap-first UX',fc='white')
mid=box(ax,5.0,4.4,3.25,1.55,'Application Services','evidence API\nscoring cache\nexport renderer',fc='light')
right=box(ax,9.2,4.4,2.9,1.55,'Snowflake','RAW · STAGED\nFEATURES · APP',fc='white',ec='blue')
ai=box(ax,12.7,4.4,2.5,1.55,'Gemma','local / endpoint\nplan generation',fc='light',ec='orange')
for a,b in [(left,mid),(mid,right),(mid,ai)]: arrow(ax,a,b)
cache=box(ax,5.0,2.0,3.25,1.1,'Cached demo extract','same schema, offline fallback',fc='light',ec='orange')
arrow(ax,cache,mid,rad=0.2)
ax.text(8,0.95,'Cost posture: Snowflake trial/credits + small warehouse + cached demo mode + open-weight model where practical',ha='center',fontsize=11.5,color=COLORS['muted'])
save(fig,'deployment-architecture.png')

# 9 governance flow
flow('governance-flow.png','Governance, Ethics and Release Flow','Public-interest data products need transparent evidence, review and accountability',
 [('Data intake','license · source\nvintage · caveats'),('Methodology','weights versioned\nassumptions published'),('AI output','evidence-bound\nvalidator checked'),('Human review','community / expert\nfeedback loop'),('Release','label prototype\nconfidence + limitations'),('Monitor','drift · complaints\noutcome evaluation')],colors=['light','white','white','light','white','light'],cols=6)

# 10 validation loop
fig,ax=canvas('Validation and Evaluation Loop','Prototype credibility comes from repeatable technical checks plus community validation')
nodes=[('Unit tests','scoring logic\nschema contracts'),('Integration tests','Snowflake + app\nfallback mode'),('UX checks','map · legibility\ntask completion'),('Expert review','methodology\ninterpretation'),('Community feedback','usefulness\nlanguage · trust'),('Iteration','weights · data gaps\nproduct backlog')]
center=(8,4.1); radius=3.7; positions=[]
for i,(t,b) in enumerate(nodes):
    ang=math.pi/2-i*2*math.pi/len(nodes)
    x=center[0]+radius*math.cos(ang)-1.25; y=center[1]+radius*math.sin(ang)-0.55
    positions.append(box(ax,x,y,2.5,1.1,t,b,fc='light' if i%2 else 'white'))
for i in range(len(nodes)): arrow(ax,positions[i],positions[(i+1)%len(nodes)],rad=-0.12)
ax.text(8,4.1,'Validated\nLearning Loop',ha='center',va='center',fontsize=17,fontweight='bold',color=COLORS['green'])
save(fig,'validation-loop.png')

# 11 implementation roadmap timeline
fig,ax=canvas('Implementation Roadmap','From 3-hour hackathon MVP to policy-grade platform')
phases=[('Today\n0–3 hrs','demo vertical slice\nspecs + docs + video'),('Week 1\n0–7 days','real ingestion\nstable deploy\ncase study'),('Month 1\n2–4 weeks','Florida breadth\nadvisor review\npilot design'),('Quarter 1\n1–3 months','county pilots\nvalidated indicators\ngrant evidence'),('Months 3–6','multi-state expansion\nAPI + collaboration'),('Months 6–18','policy-grade validation\nprocurement\nimpact measurement')]
for i,(t,b) in enumerate(phases):
    x=0.8+i*2.55
    node=box(ax,x,3.65,2.25,1.65,t,b,fc='white' if i>1 else 'light',ec='orange' if i==0 else 'green',fontsize=10)
    if i<len(phases)-1: arrow(ax,node,(x+2.3,3.65,0.2,1.65))
ax.plot([1.0,15.0],[2.75,2.75],color=COLORS['line'],lw=2)
ax.text(8,1.7,'Milestone discipline: each phase has demoable evidence, validation artifacts and explicit data/methodology versioning',ha='center',fontsize=12,color=COLORS['muted'])
save(fig,'implementation-roadmap.png')

print('generated', len(list(OUT.glob('*.png'))), 'diagrams in', OUT)
