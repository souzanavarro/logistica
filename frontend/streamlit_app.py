import os
import streamlit as st
import pandas as pd
import requests
import pydeck as pdk
import plotly.express as px
from io import BytesIO

API_BASE = st.secrets.get('API_BASE', 'http://backend:8000/api')
MAPBOX_TOKEN = os.getenv('MAPBOX_TOKEN') or st.secrets.get('MAPBOX_TOKEN') or ''

st.set_page_config(page_title='Fleet BI — Mapbox', layout='wide')
st.title('Fleet BI — Mapbox GL + KPIs')
vehicle_id = st.sidebar.number_input('Vehicle ID', min_value=1, step=1, value=1)
use_match = st.sidebar.checkbox('Usar Map-Matching (OSRM)', value=False)

@st.cache_data(ttl=30)
def fetch_positions(vehicle_id):
    r = requests.get(f"{API_BASE}/positions/{vehicle_id}")
    r.raise_for_status()
    df = pd.DataFrame(r.json())
    if not df.empty:
        df['ts'] = pd.to_datetime(df['ts'])
    return df

positions = fetch_positions(vehicle_id)

layers=[]
if not positions.empty:
    path = positions[['lon','lat']].values
    if use_match and len(path) > 2:
        pts = [{"lon": float(lon), "lat": float(lat)} for (lon, lat) in path[::-1]]
        try:
            m = requests.post(f"{API_BASE}/routing/match", json={"points": pts}).json()
            if m and m.get('geometry'):
                coords = m['geometry']['coordinates']
                layers.append(pdk.Layer('PathLayer', data=[{'path':coords, 'name':'matched'}], get_width=6, get_color=[255,0,0], width_min_pixels=3))
                st.caption(f"Map-matching confidence: {m.get('confidence','-')}")
        except Exception as e:
            st.warning(f"Map-matching falhou: {e}")
    else:
        layers.append(pdk.Layer('PathLayer', data=[{'path':path, 'name':'traj'}], get_width=5, get_color=[29,161,242], width_min_pixels=2))
    last = positions.iloc[0]
    layers.append(pdk.Layer('ScatterplotLayer', data=[{'lon':last['lon'],'lat':last['lat']}], get_position='[lon, lat]', get_radius=60, get_color=[0,200,0]))

view_state = pdk.ViewState(latitude=-23.2, longitude=-47.1, zoom=10)
map_style='mapbox://styles/mapbox/streets-v12'
st.pydeck_chart(pdk.Deck(map_style=map_style, initial_view_state=view_state, layers=layers, mapbox_key=MAPBOX_TOKEN))

st.subheader('KPIs de Consumo e Custos')
try:
    stats = requests.get(f"{API_BASE}/fuel/stats/{vehicle_id}").json()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Total km', f"{stats.get('total_km',0):.1f}")
    c2.metric('Litros', f"{stats.get('liters',0):.1f}")
    km_l = stats.get('km_per_l')
    c3.metric('km/l', f"{km_l:.2f}" if km_l else '-')
    c4.metric('R$/km', f"{stats.get('cost_per_km',0):.2f}" if stats.get('cost_per_km') else '-')
except Exception as e:
    st.warning(f"Stats indisponíveis: {e}")

if not positions.empty:
    fig = px.line(positions.sort_values('ts'), x='ts', y='speed', title='Velocidade ao longo do tempo')
    st.plotly_chart(fig, use_container_width=True)

st.subheader('Exportar Relatório')
colA, colB = st.columns(2)
with colA:
    if st.button('Exportar Excel'):
        output = BytesIO()
        positions.to_excel(output, index=False, engine='openpyxl')
        st.download_button('Baixar Excel', data=output.getvalue(), file_name=f'vehicle_{vehicle_id}_positions.xlsx')
with colB:
    if st.button('Exportar PDF'):
        import fitz
        doc = fitz.open(); page = doc.new_page()
        text = f"Relatório de Posições - Veículo {vehicle_id}
Registros: {len(positions)}"
        page.insert_text((50, 50), text)
        pdf_bytes = doc.tobytes()
        st.download_button('Baixar PDF', data=pdf_bytes, file_name=f'vehicle_{vehicle_id}_report.pdf')
