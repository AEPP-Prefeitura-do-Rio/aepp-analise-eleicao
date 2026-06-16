import pandas as pd
import geojson
import folium
import streamlit as st
from streamlit_folium import folium_static
import numpy as np
import branca.colormap as cm
import utils
import cria_barra_gradiente

def ajeita_geojson(data_geojson):
    for feature in data_geojson['features']:
        feature['properties']['name_muni'] = feature['properties']['name_muni'].strip()
    return data_geojson

def votos_tooltip(df, cod_municipio):
    texto = ""

    # Se só tiver um ano e um cargo
    if not isinstance(st.session_state.ano, list) and st.session_state.cargo != "Todos":
        df_recorte = df[df['id_municipio'] == cod_municipio].reset_index(drop=True)
        texto += f"Votos Totais: {utils.formata_num(df_recorte.loc[0, 'votos'])}"
   
    # Se tivermos mais de um ano, mas só um cargo
    elif isinstance(st.session_state.ano, list) and st.session_state.cargo != "Todos":
        for ano in st.session_state.ano:
            df_recorte = df[(df["ano"] == ano) & (df['id_municipio'] == cod_municipio)].reset_index(drop=True)
            if len(df_recorte) > 0:
                texto += f"Votos Totais em {ano}: {utils.formata_num(df_recorte.loc[0, 'votos'])}<br>"
    
    # Se tivermos só um ano, mas mais de um cargo
    elif not isinstance(st.session_state.ano, list) and st.session_state.cargo == "Todos":
        for cargo in df["cargo"].unique():
            df_recorte = df[(df["cargo"] == cargo) & (df['id_municipio'] == cod_municipio)].reset_index(drop=True)
            if len(df_recorte) > 0:
                texto += f"Votos Totais para {cargo}: {utils.formata_num(df_recorte.loc[0, 'votos'])}<br>"
    
    # Múltiplos anos, múltiplos cargos
    elif isinstance(st.session_state.ano, list) and st.session_state.cargo == "Todos":
        for ano in st.session_state.ano:
            for cargo in df["cargo"].unique():
                df_recorte = df[(df["cargo"] == cargo) & (df["ano"] == ano) & (df['id_municipio'] == cod_municipio)].reset_index(drop=True)
                if len(df_recorte) > 0:
                    texto += f"Votos Totais em {ano} para {cargo}: {utils.formata_num(df_recorte.loc[0, 'votos'])}<br>"

    return texto

def votos_e_votos_suave(df):
    df_suave = df.copy()

    # Se tivermos apenas um ano, porém múltiplos cargos
    if not isinstance(st.session_state.ano, list) and st.session_state.cargo == "Todos":
        # Soma os resultados de todos os cargos
        df_suave = df_suave.groupby(['id_municipio'])['votos'].sum().reset_index()

    # Se tivermos múltiplos anos, porém apenas um cargo
    elif isinstance(st.session_state.ano, list) and st.session_state.cargo != "Todos":
        # Faz a média dos resultados entre os anos
        df_suave = df_suave.groupby(['id_municipio'])['votos'].mean().reset_index()
    
    # Se tivermos múltiplos anos e múltiplos cargos
    elif isinstance(st.session_state.ano, list) and st.session_state.cargo == "Todos":
        # Soma os resultados de todos os cargos
        df_suave = df_suave.groupby(['id_municipio', "ano"])['votos'].sum().reset_index()

        # Faz a média dos resultados entre os anos
        df_suave = df_suave.groupby(['id_municipio'])['votos'].mean().reset_index()

    # Suaviza os votos
    df_suave["votos_suave"] = df_suave['votos'].apply(lambda x: np.log2(x + 1))
    
    # Pega máximo e mínimo depois da suavização
    maximo_suave = int(max(df_suave["votos_suave"].tolist()))
    minimo_suave = int(min(df_suave["votos_suave"].tolist()))

    return df_suave, maximo_suave, minimo_suave

def cores(df_suave, feature, minimo_suave, maximo_suave, paleta):
    # Pega o código do município
    cod_municipio = feature['properties']['code_muni']

    # Se o código do município estiver nos códigos de municípios do df_suave
    if cod_municipio in df_suave['id_municipio'].unique():
        # Recorta o df_suave para o município
        df_recorte = df_suave[df_suave['id_municipio'] == cod_municipio].reset_index(drop=True)

        votos_suave = df_recorte["votos_suave"].tolist()[0]

        linear = cm.LinearColormap(paleta, vmin=minimo_suave, vmax=maximo_suave)
        cor = linear(votos_suave)
        return cor
    else:
        return 'Black'

def display_map(df, data_geo_json, paleta, largura):
    zoom = 8 if largura >= 1000 else 7

    # PC
    if largura >= 1920:
        location = [-22, -42.5]
    # Laptop (no meu deu 1600)
    elif largura >= 1000:
        location = [-22, -42.75]
    # Celular
    else:
        location = [-22, -43]
    
    m = folium.Map(location=location, zoom_start=zoom, scrollWheelZoom=True, tiles='CartoDB positron')

    df_suave, maximo_suave, minimo_suave = votos_e_votos_suave(df)

    camada = folium.GeoJson(
        data_geo_json,
        style_function=lambda feature: {
            'fillColor': cores(df_suave, feature, minimo_suave, maximo_suave, paleta),
            'color': 'black',
            'weight': 1,
            'fillOpacity': 0.6,
        }
    ).add_to(m)

    for feature in camada.data['features']: #type: ignore
        cod_municipio = feature['properties']['code_muni']
        nome_municipio = feature['properties']['name_muni']

        feature['properties']['nome_municipio'] = f"Município: {nome_municipio}" if cod_municipio in df['id_municipio'].unique() else ''
        feature['properties']['votos_totais'] = votos_tooltip(df, cod_municipio) if cod_municipio in df['id_municipio'].unique() else ''
        # Se pa colocar logo o candidato ou partido mais votado

    # Tamanho da fonte do tooltip
    if largura >= 1000:
        tam_fonte_tooltip = "14"
    else:
        tam_fonte_tooltip = "11"
    
    camada.add_child(
        folium.features.GeoJsonTooltip(['nome_municipio', 'votos_totais'], labels=False, style=f"font-size: {tam_fonte_tooltip}px;"), #type: ignore
    )

    if largura >= 1000:
        colormap = cm.LinearColormap(
            colors=paleta,
            caption="Menos votos --------------------------------------------------------------------------------------- Mais votos" if largura >= 1000 else "Menos votos ------------------------------------------------------------------------------- Mais votos",
            tick_labels=[]#[float((df_suave['votos'].max() * mult)/len(paleta)) for mult in range(1, len(paleta) + 1)]
            )
        
        colormap.add_to(m)

    try:
        if largura >= 1000:
            width=1920
            height=600
        else:
            width=largura
            height=largura

        # Display the map
        st_map = folium_static(m, width=width, height=height)
    
        if largura < 1000:
            # Example usage of the simplified bar with labels on the x-axis
            fig1 = cria_barra_gradiente.create_gradient_bar_figure(
                max_value=100.0,
                bar_height=1,
                title="",
                left_label="Menos votos",
                right_label="Mais votos"
            )
            st.plotly_chart(fig1, use_container_width=True)

    except Exception as e:
        st.warning("Houve um problema ao renderizar o mapa. Tente novamente.")
        st.stop()

    # codigo_municipio = "Todos"
    # nome_do_municipio = "Todos"
    # if st_map.get('last_active_drawing'):
    #     codigo_municipio = st_map['last_active_drawing']['properties']['code_muni']
    #     nome_do_municipio = st_map['last_active_drawing']['properties']['nome_municipio'].replace("Município: ", "")

    # return codigo_municipio, nome_do_municipio

@st.cache_resource
def le_dados():
    with open('data/intermediarios/geojson/municipios_erj.geojson', 'r', encoding='utf-8') as file:
        data_geojson = geojson.load(file)

    # Ajeita o geoJSON para que os nomes dos bairros não tenham espaços no final
    data_geojson = ajeita_geojson(data_geojson)

    return data_geojson

def mostra_mapa(df_soma_votos, largura):
    data_geojson = le_dados()
    paleta = ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51", "#e63946"]
    display_map(df_soma_votos, data_geojson, paleta, largura)