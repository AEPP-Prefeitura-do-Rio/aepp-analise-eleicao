import streamlit as st
import pandas as pd
import pydeck as pdk

def display_map(df_votos, df_loc):
    df_total = df_loc.merge(df_votos, on="zona_eleitoral", how="inner")

    # Bubble chart no mapa
    # Define min and max radius in meters
    MIN_RADIUS = 1000
    MAX_RADIUS = 10000

    # Normalize votos to the range [MIN_RADIUS, MAX_RADIUS]
    votos_min = df_total["votos"].min()
    votos_max = df_total["votos"].max()
    def scale_radius(votos):
        if votos_max == votos_min:
            return (MIN_RADIUS + MAX_RADIUS) / 2
        return MIN_RADIUS + (votos - votos_min) * (MAX_RADIUS - MIN_RADIUS) / (votos_max - votos_min)

    df_total["scaled_radius"] = df_total["votos"].apply(scale_radius)

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df_total,
        get_position='[longitude, latitude]',
        get_radius="scaled_radius",
        get_fill_color=[255, 0, 0, 140],
        pickable=True,
        radius_scale=1,
        auto_highlight=True,
    )

    # Configuração da tooltip
    tooltip = {
        "html": "<b>Município:</b> {nome_municipio}<br/>"
                "<b>Zona Eleitoral:</b> {zona_eleitoral}<br/>"
                "<b>Votos:</b> {votos}",
        "style": {"backgroundColor": "steelblue", "color": "white"}
    }

    # Definindo a visualização inicial
    view_state = pdk.ViewState(
        latitude=df_total["latitude"].mean(),
        longitude=df_total["longitude"].mean(),
        zoom=6,
        pitch=0,
    )

    # Exibição do mapa
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip=tooltip)) # type: ignore
    st.write(df_total)

if __name__ == "__main__":
    # Título da página
    st.title("Mapa com Bubble Chart por Zona Eleitoral")
    # display_map(df_votos, df_loc)