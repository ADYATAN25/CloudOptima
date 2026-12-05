import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from aws_catalog import REGIONS, BASELINE
from engine import demo,validate,optimize,forecast,anomalies,CATALOG
st.set_page_config(page_title='CloudOptima',page_icon='☁️',layout='wide')
st.markdown("""<style>
.stApp {background:#0a1322;color:#e6eefb;}
[data-testid="stSidebar"] {background:#101e32;border-right:1px solid #24364c;}
[data-testid="stHeader"] {background:#0a1322;}
.block-container {padding-top:2.5rem;max-width:1500px;}
[data-testid="stMetric"] {background:linear-gradient(145deg,#172a40,#111e30);border:1px solid #2b415b;border-radius:14px;padding:16px;min-height:105px;}
[data-testid="stMetricLabel"] {color:#a9bfd6;}
[data-testid="stMetricValue"] {color:#e9f5ff;font-size:1.8rem;}
[data-testid="stTabs"] [role="tab"] {padding:12px 15px;font-weight:600;}
[data-testid="stTabs"] [role="tablist"] {gap:5px;border-bottom:1px solid #294057;}
[data-testid="stDataFrame"] {border:1px solid #294057;border-radius:10px;overflow:hidden;}
[data-testid="stDownloadButton"] button {border:1px solid #2d829b;background:#15364a;color:#bcefff;border-radius:9px;}
.hero {padding:24px 28px;background:linear-gradient(115deg,#142d46,#102238 70%);border:1px solid #31506a;border-radius:18px;margin-bottom:18px;}
.hero h1 {font-size:2.6rem;margin:0;padding:0;color:#f1f7ff;letter-spacing:-1px;}
.hero p {color:#a9c7dd;margin:8px 0 0;}
.eyebrow {font-size:.75rem;letter-spacing:2px;color:#67e8f9;font-weight:700;}
</style>""",unsafe_allow_html=True)
st.markdown('<div class="hero"><div class="eyebrow">CLOUD INTELLIGENCE / FINOPS / V2.1</div><h1>☁ CloudOptima</h1><p>EC2 capacity planning · Predictive analytics · Compute cost optimization</p></div>',unsafe_allow_html=True)

def chart(fig):
    fig.update_layout(paper_bgcolor='#101e30',plot_bgcolor='#101e30',font=dict(color='#d5e5f5',family='Arial'),margin=dict(l=35,r=25,t=60,b=35),legend=dict(orientation='h',y=-0.22),hoverlabel=dict(bgcolor='#20364d'),colorway=['#38bdf8','#2dd4bf','#a78bfa','#fbbf24','#fb7185','#818cf8','#a3e635','#f97316'])
    fig.update_xaxes(gridcolor='#24364c',zerolinecolor='#344b65')
    fig.update_yaxes(gridcolor='#24364c',zerolinecolor='#344b65')
    st.plotly_chart(fig,use_container_width=True,theme=None)

with st.sidebar:
    st.markdown('### ⚙ Workspace'); st.caption('Configure your workload scenario'); region=st.selectbox('Region / pricing scenario',list(REGIONS)); factor=REGIONS[region]; upload=st.file_uploader('Upload hourly usage CSV',type='csv'); hours=st.number_input('Monthly running hours',1,744,730); target=st.slider('Target maximum utilization (%)',50,90,75)/100
    st.download_button('Download sample CSV',demo().to_csv(index=False),'sample.csv'); st.caption('No AWS connection. T3 reference rates; other rates and regional factors illustrative.')
try: d=validate(pd.read_csv(upload) if upload else demo())
except Exception as e: st.error(str(e)); st.stop()
st.info('Uploaded workload' if upload else 'Demo mode • synthetic hourly workload • AWS EC2 catalogue')
r=optimize(d,hours,target,factor); a,b,c,e=st.columns(4); a.metric('Instances',len(r)); b.metric('Monthly compute',f'${r["Current USD"].sum():,.2f}'); c.metric('Projected compute',f'${r["Projected USD"].sum():,.2f}'); e.metric('Net savings estimate',f'${r["Net savings USD"].sum():,.2f}')
x,y,z=st.columns(3); x.metric('Gross savings',f'${r["Net savings USD"].clip(lower=0).sum():,.2f}'); y.metric('Added capacity cost',f'${-r["Net savings USD"].clip(upper=0).sum():,.2f}'); z.metric('Net cost impact',f'${-r["Net savings USD"].sum():,.2f}'); st.caption('Compute only • regional scenarios are hypothetical • no live AWS billing'); tabs=st.tabs(['Overview','Right-sizing','ML forecast','Anomalies','Reports','EC2 catalogue','What-if'])
with tabs[0]:
    st.subheader('Infrastructure overview')
    st.caption('Explore historical resource demand across your instance fleet.')
    chart(px.line(d,x='timestamp',y='cpu',color='instance',title='CPU utilization (%)',template='plotly_dark'))
    chart(px.bar(r,x='Instance',y=['CPU p95','RAM p95'],barmode='group',template='plotly_dark',title='95th percentile utilization'))
    metric=st.selectbox('Additional utilization metric',['memory','disk','network']); chart(px.line(d,x='timestamp',y=metric,color='instance',template='plotly_dark',title=metric+' utilization (%)'))
with tabs[1]:
    st.subheader('Capacity recommendations'); st.dataframe(r.style.map(lambda v: {'Downsize':'color: #34d399','Upsize':'color: #fbbf24','Keep':'color: #94a3b8'}.get(v,''),subset=['Action']),use_container_width=True,hide_index=True); st.caption('CPU and RAM p95 determine sizing. Disk, network, workload constraints and migration costs require manual review.'); chart(px.bar(r,x='Instance',y=['Current USD','Projected USD'],barmode='group',template='plotly_dark'))
with tabs[2]:
    st.subheader('Predictive capacity planning')
    st.caption('Random Forest regression · CPU utilization forecast')
    name=st.selectbox('Instance to forecast',d.instance.unique()); horizon=st.slider('Forecast hours',6,72,24); g=d[d.instance==name]
    try:
        f,m=forecast(g,horizon); fig=go.Figure(); fig.add_scatter(x=g.timestamp,y=g.cpu,name='Historical',line=dict(color='#38bdf8')); fig.add_scatter(x=f.timestamp,y=f.cpu,name='Forecast',line=dict(dash='dash',color='#2dd4bf',width=3)); fig.update_layout(template='plotly_dark',yaxis_title='CPU %'); chart(fig)
        for col,(k,v) in zip(st.columns(4),m.items()): col.metric(k,f'{v:.3f}')
        st.caption('Chronological 80/20 holdout; calendar features only. Model refit on full history for forecast. Not a guarantee of future demand.')
    except ValueError as ex: st.warning(str(ex))
with tabs[3]:
    st.subheader('Workload anomaly detection')
    st.caption('Isolation Forest · Unusual resource usage patterns')
    name2=st.selectbox('Instance to inspect',d.instance.unique()); frac=st.slider('Expected anomaly fraction',.01,.10,.03)
    try:
        z=anomalies(d[d.instance==name2],frac); a1,a2,a3=st.columns(3); a1.metric('Observations',len(z)); a2.metric('Flagged observations',int(z.flag.sum())); a3.metric('Flagged share',f'{z.flag.mean():.1%}'); chart(px.scatter(z,x='timestamp',y='cpu',color=z.flag.map({True:'Anomaly',False:'Normal'}),color_discrete_map={'Anomaly':'#fb7185','Normal':'#38bdf8'},hover_data=['memory','disk','network','score'],template='plotly_dark')); st.dataframe(z[z.flag],hide_index=True); st.caption('Unsupervised flags are candidates for investigation, not confirmed incidents.')
    except ValueError as ex: st.warning(str(ex))
with tabs[4]:
    st.subheader('Export optimization report')
    st.download_button('Download recommendations CSV',r.assign(region_scenario=region,monthly_hours=hours,target_utilization=target).to_csv(index=False),'recommendations.csv'); st.dataframe(pd.DataFrame.from_dict(CATALOG,orient='index',columns=['vCPU','RAM GiB','Illustrative USD/hour'])); st.write('Estimates exclude storage, networking, taxes, discounts and migration costs. No automatic infrastructure changes.')

with tabs[5]:
    st.subheader('AWS EC2 instance catalogue')
    st.caption('T3 Linux/Unix N. Virginia reference rates from AWS; M5/C5/R5 rates are illustrative. Regional multipliers are hypothetical, not actual regional quotes.')
    catalog=pd.DataFrame.from_dict(CATALOG,orient='index',columns=['vCPU','RAM GiB','Reference USD/hour'])
    catalog['Scenario USD/hour']=catalog['Reference USD/hour']*factor
    catalog['Monthly USD']=catalog['Scenario USD/hour']*hours
    catalog['T3 baseline CPU %']=[BASELINE.get(k,float('nan'))*100 for k in catalog.index]
    st.dataframe(catalog,use_container_width=True)
    picks=st.multiselect('Compare instance types',list(CATALOG),default=['t3.medium','m5.large','c5.large'])
    if picks: chart(px.bar(catalog.loc[picks],y='Monthly USD',template='plotly_dark'))
    st.markdown('[AWS T3 specifications and pricing](https://aws.amazon.com/ec2/instance-types/t3/) · [AWS instance availability](https://docs.aws.amazon.com/ec2/latest/instancetypes/ec2-instance-regions.html)')
    st.caption('T3 burst credits, CPU performance differences, storage, network and migration constraints need separate review.')
with tabs[6]:
    st.subheader('What-if cost analysis')
    scenario_hours=st.slider('Scenario monthly hours',1,744,500)
    scenario_target=st.slider('Scenario target utilization (%)',50,90,85)/100
    scenario_region=st.selectbox('Scenario region',list(REGIONS),key='scenario_region')
    sr=optimize(d,scenario_hours,scenario_target,REGIONS[scenario_region])
    a,b=st.columns(2); a.metric('Current plan projected cost',f'${r["Projected USD"].sum():,.2f}'); b.metric('What-if projected cost',f'${sr["Projected USD"].sum():,.2f}')
    st.metric('Scenario cost difference',f'${r["Projected USD"].sum()-sr["Projected USD"].sum():,.2f}'); st.caption('Difference combines running hours, utilization target and hypothetical regional pricing.'); st.dataframe(sr,hide_index=True,use_container_width=True)
