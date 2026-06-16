import streamlit as st
import pandas as pd
import polars as pl
import time
import numpy as np

# Carrega os dados
@st.cache_data
def load_data():
    start = time.time()
    colunas = ["ano", "turno", "id_municipio", "nome_municipio", "zona_eleitoral", "cargo", "sigla_partido", "nome_candidato", "nome_urna", "votos", "resultado"]

    df = pd.read_excel("data/intermediarios/resultado_eleitoral_erj.xlsx", usecols=colunas, dtype={
        "ano": int,
        "turno": int,
        "id_municipio": str,
        "zona_eleitoral": int,
        "votos": int
    })

    st.write(f"Tempo para carregar df dos votos: {time.time()-start}")
    start = time.time()

    df_loc = pd.read_excel("data/intermediarios/lat_long_zonas_eleitorais_erj.xlsx")

    st.write(f"Tempo para carregar df das localizações das zonas eleitorais: {time.time()-start}")

    return df, df_loc

# Carrega os dados
@st.cache_data
def load_data_pl():
    start = time.time()
    colunas = ["ano", "turno", "id_municipio", "nome_municipio", "zona_eleitoral", "cargo", "sigla_partido", "nome_candidato", "nome_urna", "votos", "resultado"]

    df = pl.read_excel("data/intermediarios/resultado_eleitoral_erj.xlsx", columns=colunas, schema_overrides={
        "ano": pl.Int64,
        "turno": pl.Int64,
        "id_municipio": pl.String,
        "zona_eleitoral": pl.Int64,
        "votos": pl.Int64
    })

    st.write(f"Tempo para carregar df dos votos: {time.time()-start}")
    start = time.time()

    df_loc = pl.read_excel("data/intermediarios/lat_long_zonas_eleitorais_erj.xlsx")

    st.write(f"Tempo para carregar df das localizações das zonas eleitorais: {time.time()-start}")

    return df, df_loc

# Carrega os dados
@st.cache_data
def load_data_parquet():
    start = time.time()

    df = pl.read_parquet("data/intermediarios/resultado_eleitoral_erj.parquet")

    st.write(f"Tempo para carregar df dos votos: {time.time()-start}")
    start = time.time()

    df_loc = pl.read_parquet("data/intermediarios/lat_long_zonas_eleitorais_erj.parquet")

    st.write(f"Tempo para carregar df das localizações das zonas eleitorais: {time.time()-start}")

    return df, df_loc

# df, df_loc = load_data()
# st.write(df)
# st.write(df_loc)

df_pl, df_loc_pl = load_data_pl()
st.write(df_pl)
st.write(df_loc_pl)

df_parquet, df_loc_parquet = load_data_parquet()
st.write(df_parquet)
st.write(df_loc_parquet)