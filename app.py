import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from engine import demo,validate,optimize,forecast,anomalies,CATALOG
st.set_page_config(page_title='CloudOptima',page_icon='☁️',layout='wide')
st.markdown('''<style>.stApp{background:#0b1220;color:#e5edf8}[data-testid="stSidebar"]{background:#142136}[data-testid="stMetric"]{background:#18263b;border:1px solid #30435e;border-radius:12px;padding:16px} h1,h2,h3{color:#e5edf8} </style>''',unsafe_allow_html=True)
st.title('☁️ CloudOptima'); st.caption('CLOUD INTELLIGENCE / RESOURCE OPTIMIZATION / FINOPS')
with st.sidebar:
    st.header('Workspace'); upload=st.file_uploader('Upload hourly usage CSV',type='csv'); hours=st.number_input('Monthly running hours',1,744,730); target=st.slider('Target maximum utilization (%)',50,90,75)/100
    st.download_button('Download sample CSV',demo().to_csv(index=False),'sample.csv'); st.caption('Illustrative compute-only pricing. No AWS connection.')
try: d=validate(pd.read_csv(upload) if upload else demo())
except Exception as e: st.error(str(e)); st.stop()
st.info('Uploaded workload' if upload else 'Demo mode • synthetic hourly workload • illustrative USD pricing')
r=optimize(d,hours,target); a,b,c,e=st.columns(4); a.metric('Instances',len(r)); b.metric('Monthly compute',f'${r["Current USD"].sum():,.2f}'); c.metric('Projected compute',f'${r["Projected USD"].sum():,.2f}'); e.metric('Net savings estimate',f'${r["Net savings USD"].sum():,.2f}')
tabs=st.tabs(['Overview','Right-sizing','ML forecast','Anomalies','Reports'])
with tabs[0]:
    st.plotly_chart(px.line(d,x='timestamp',y='cpu',color='instance',title='CPU utilization (%)',template='plotly_dark'),use_container_width=True)
    st.plotly_chart(px.bar(r,x='Instance',y=['CPU p95','RAM p95'],barmode='group',template='plotly_dark',title='95th percentile utilization'),use_container_width=True)
with tabs[1]:
    st.subheader('Capacity recommendations'); st.dataframe(r,use_container_width=True,hide_index=True); st.caption('CPU and RAM p95 determine sizing. Disk, network, workload constraints and migration costs require manual review.'); st.plotly_chart(px.bar(r,x='Instance',y=['Current USD','Projected USD'],barmode='group',template='plotly_dark'),use_container_width=True)
with tabs[2]:
    name=st.selectbox('Instance to forecast',d.instance.unique()); horizon=st.slider('Forecast hours',6,72,24); g=d[d.instance==name]
    try:
        f,m=forecast(g,horizon); fig=go.Figure(); fig.add_scatter(x=g.timestamp,y=g.cpu,name='Historical'); fig.add_scatter(x=f.timestamp,y=f.cpu,name='Forecast',line=dict(dash='dash')); fig.update_layout(template='plotly_dark',yaxis_title='CPU %'); st.plotly_chart(fig,use_container_width=True)
        for col,(k,v) in zip(st.columns(4),m.items()): col.metric(k,f'{v:.3f}')
        st.caption('Chronological 80/20 holdout; calendar features only. Model refit on full history for forecast. Not a guarantee of future demand.')
    except ValueError as ex: st.warning(str(ex))
with tabs[3]:
    name2=st.selectbox('Instance to inspect',d.instance.unique()); frac=st.slider('Expected anomaly fraction',.01,.10,.03)
    try:
        z=anomalies(d[d.instance==name2],frac); st.metric('Flagged observations',int(z.flag.sum())); st.plotly_chart(px.scatter(z,x='timestamp',y='cpu',color=z.flag.astype(str),hover_data=['memory','disk','network','score'],template='plotly_dark'),use_container_width=True); st.dataframe(z[z.flag],hide_index=True); st.caption('Unsupervised flags are candidates for investigation, not confirmed incidents.')
    except ValueError as ex: st.warning(str(ex))
with tabs[4]:
    st.download_button('Download recommendations CSV',r.to_csv(index=False),'recommendations.csv'); st.dataframe(pd.DataFrame.from_dict(CATALOG,orient='index',columns=['vCPU','RAM GiB','Illustrative USD/hour'])); st.write('Estimates exclude storage, networking, taxes, discounts and migration costs. No automatic infrastructure changes.')
