import streamlit as st
import pandas as pd
import polars as pl
import mapa_choropleth
import numpy as np
import utils
from unidecode import unidecode
from streamlit_js_eval import streamlit_js_eval
# import time
# import cProfile
# import pstats
# import io

MAX_LINHAS = 1000

# # Function to profile the code
# def profile_code(f):
#     def wrapper(*args, **kwargs):
#         if st.session_state["perfilamento_ativo"]:
#             pr = cProfile.Profile()
#             pr.enable()  # Start profiling
#             resultado = f(*args, **kwargs)  # Run the main execution
#             pr.disable()  # Stop profiling

#             # Output the profiling results to the console
#             s = io.StringIO()
#             ps = pstats.Stats(pr, stream=s).sort_stats(pstats.SortKey.TIME)
#             ps.print_stats()  # You can adjust the output here

#             st.text(s.getvalue())
#             return resultado
#         else:
#             return f(*args, **kwargs)
#     return wrapper

# Deixa a página wide
st.set_page_config(page_title="Análise de Resultados de Eleições RJ", page_icon=":email:", layout="wide")

# Inicializar estado de sessão
def inicia_session_state():
    # Variáveis normais
    if "ano" not in st.session_state:
        st.session_state.ano = "Todos"
    if "turno" not in st.session_state:
        st.session_state.turno = 1
    if "municipio" not in st.session_state:
        st.session_state.municipio = "Todos Separados"
    if "zona" not in st.session_state:
        st.session_state.zona = "Todas Separadas"
    if "cargo" not in st.session_state:
        st.session_state.cargo = "Todos"
    if "termo_buscado" not in st.session_state:
        st.session_state.termo_buscado = None
    if "tem_esse_cara" not in st.session_state:
        st.session_state.tem_esse_cara = None
    if "partido" not in st.session_state:
        st.session_state.partido = "Todos"
    
    # Flag global via session_state
    st.session_state.setdefault("perfilamento_ativo", False)

# Carrega os dados
@st.cache_data
def load_data():
    df = pl.read_parquet("data/intermediarios/parquet/resultado_eleitoral_erj.parquet").to_pandas()
    df_loc = pl.read_parquet("data/intermediarios/parquet/lat_long_zonas_eleitorais_erj.parquet").to_pandas()
    return df, df_loc

def trata_dados(df, df_loc):
    df["cargo"] = df["cargo"].str.title()
    df["resultado"] = df["resultado"].str.title()
    df["turno"] = pd.to_numeric(df["turno"], errors="coerce")
    return df, df_loc

def renomea_colunas(df, nome_coluna_porcentagem):
    muda_colunas = {
        "ano": "Ano",
        "turno": "Turno",
        "id_municipio": "ID Município",
        "nome_municipio": "Nome do Município",
        "zona_eleitoral": "Zona Eleitoral",
        "cargo": "Cargo",
        "sigla_partido": "Partido",
        "nome_candidato": "Nome do Candidato",
        "nome_urna": "Nome na Urna",
        "votos": "Votos",
        "resultado": "Resultado",
        "BAIRRO": "Bairro",
        "MUNICIPIO": "Município",
        "perc_votos": nome_coluna_porcentagem
    }

    # Muda só as colunas presentes no df
    muda_colunas_real = {}
    for key, value in muda_colunas.items():
        if key in df.columns:
            muda_colunas_real[key] = value

    df = df.rename(columns=muda_colunas_real)
    return df

def pega_local_zona(df, lista_zonas, com_municipio=False):
    lista_final = []
    for zona in lista_zonas:
        local = ""
        local += list(df[df["zona_eleitoral"] == zona]["BAIRRO"])[0]
        if com_municipio == True:
            local += " - "
            local += list(df[df["zona_eleitoral"] == zona]["MUNICIPIO"])[0]
        lista_final.append(f"{str(zona)} ({local})")
    
    return lista_final

def elenca_anos(lista_anos):
    texto = str(lista_anos[0])
    for i in range(1, len(lista_anos)):
        if i < len(lista_anos) - 1:
            texto += f", {str(lista_anos[i])}"
        else:
            texto += f" e {str(lista_anos[i])}"
    
    return texto

def cria_titulo(mapa=False):
    if mapa == False:
        if st.session_state.partido == "Todos":
            titulo = "### **Candidatos mais votados"
        else:
            titulo = f"### **Candidatos do {st.session_state.partido} mais votados"
    else:
        if st.session_state.partido == "Todos":
            titulo = "### **Votos"
        else:
            titulo = f"### **Votos para candidatos do {st.session_state.partido}"

    if st.session_state.cargo == "Todos":
        titulo += f" para qualquer cargo"
    else:
        titulo += f" para o cargo de {st.session_state.cargo}"

    if st.session_state.turno == "Todos":
        titulo += f" em quaisquer turnos"
    else:
        titulo += f" no {st.session_state.turno}º turno"
    
    if isinstance(st.session_state.ano, list):
        titulo += f" das eleições de {elenca_anos(st.session_state.ano)}"
    else:
        titulo += f" da eleição de {st.session_state.ano}"
    
    if st.session_state.municipio != "Todos Agregados":
        if mapa == False:
            if st.session_state.zona == "Todas Agregadas":
                titulo += f" n"
            elif st.session_state.zona == "Todas Separadas":
                titulo += f" em todas as zonas eleitorais d"
            else:
                titulo += f" na zona eleitoral nº {st.session_state.zona} d"
        else:
            titulo += f" n"

    # if st.session_state.municipio.split()[0] == "Todos" and not isinstance(st.session_state.zona, str):
    #     pass
    if st.session_state.municipio == "Todos Agregados":
        titulo += f" no estado do RJ"
    elif st.session_state.municipio == "Todos Separados":
        titulo += f"os municípios do estado do RJ"
    else:
        titulo += f"o município {st.session_state.municipio}"

    titulo += ":**"
    return titulo

def mostra_titulo(mapa=False):
    # Mostra título
    st.markdown(cria_titulo(mapa), unsafe_allow_html=True)

    # Mostra subtítulo (se houver)
    termo_buscado = st.session_state.termo_buscado
    if isinstance(termo_buscado, str) and len(termo_buscado) > 0:
        st.markdown(f"#### Termo buscado: \"{termo_buscado}\"", unsafe_allow_html=True)

def escolhe_filtros(df, df_loc):
    df_filtrado = df.copy()
    
    # Busca por candidato
    st.session_state.termo_buscado = st.sidebar.text_input("Buscar candidato")

    # 1. Ano
    anos = sorted(df_filtrado["ano"].unique())
    ano = st.sidebar.selectbox("Ano da eleição", ["Todos"] + anos, index=len(anos)-1)
    if ano == "Todos":
        st.session_state.ano = list(sorted(df_filtrado["ano"].unique()))
    else:
        st.session_state.ano = ano
        df_filtrado = df_filtrado[df_filtrado["ano"] == st.session_state.ano]

    # 2. Turno
    turnos = sorted(df_filtrado["turno"].unique())
    st.session_state.turno = st.sidebar.selectbox("Turno", turnos, index=0)
    df_filtrado = df_filtrado[df_filtrado["turno"] == st.session_state.turno]

    # 3. Município
    munis = sorted(df_filtrado["nome_municipio"].unique())

    # Não deixar agregar em eleições municipais (ano com resto 4)
    if isinstance(st.session_state.ano, list) or (not isinstance(st.session_state.ano, int) and st.session_state.ano % 4 == 0):
        st.session_state.municipio = st.sidebar.selectbox("Município", ["Todos Separados"] + munis)
    else:
        st.session_state.municipio = st.sidebar.selectbox("Município", ["Todos Separados", "Todos Agregados"] + munis)

    # Se for escolhido um município, armazena o id do município e filtra só as zonas do município
    if st.session_state.municipio.split(" ")[0] != "Todos":
        df_filtrado = df_filtrado[df_filtrado["nome_municipio"] == st.session_state.municipio]

    # Só filtramos a zona se o município não for "Todos Agregados"
    if st.session_state.municipio != "Todos Agregados":

        # 4. Zona Eleitoral
        zonas = sorted(df_filtrado['zona_eleitoral'].unique())

        # Ordena as zonas e transforma em string
        lista_zonas = sorted(list(zonas))

        # Se tivermos um município já escolhido, pega só o bairro
        if st.session_state.municipio.split()[0] != "Todos":
            lista_zonas_com_local = pega_local_zona(df_loc, lista_zonas, com_municipio=False)
        
        # Se não tivermos um município já escolhido, pega o bairro e o município
        else:
            lista_zonas_com_local = pega_local_zona(df_loc, lista_zonas, com_municipio=True)

        zona_com_local = st.sidebar.selectbox("Zona Eleitoral", ["Todas Separadas", "Todas Agregadas"] + lista_zonas_com_local)
        if zona_com_local.split(" ")[0] != "Todas":
            # Pega só o número da zona e filtra o df
            st.session_state.zona = np.int64(zona_com_local.split(" (")[0])
            df_filtrado = df_filtrado[df_filtrado["zona_eleitoral"] == st.session_state.zona]

            # Se não tivermos um município escolhido, força para ser o da zona escolhida e filtra o df
            if st.session_state.municipio.split()[0] == "Todos":
                st.session_state.municipio = df_filtrado[df_filtrado["zona_eleitoral"] == st.session_state.zona]["nome_municipio"].reset_index(drop=True).tolist()[0]
                df_filtrado = df_filtrado[df_filtrado["nome_municipio"] == st.session_state.municipio]
        
        else:
            st.session_state.zona = zona_com_local

    # 5. Cargo
    cargos = sorted(df_filtrado["cargo"].unique())

    # default_idx = cargos.index("prefeito") if "prefeito" in cargos else 0
    st.session_state.cargo = st.sidebar.selectbox("Cargo", ["Todos"] + cargos) #, index=default_idx)
    if st.session_state.cargo != "Todos":
        df_filtrado = df_filtrado[df_filtrado["cargo"] == st.session_state.cargo]

    # 6. Partido
    partidos = sorted(df_filtrado["sigla_partido"].unique())

    st.session_state.partido = st.sidebar.selectbox("Partido", ["Todos"] + partidos)
    if st.session_state.partido != "Todos":
        df_filtrado = df_filtrado[df_filtrado["sigla_partido"] == st.session_state.partido]

# Calcula a porcentagem de votos conforme o contexto de filtro
def faz_porcentagem(df):
    chaves = ["cargo"]
    nome_coluna_porcentagem = "Percentual (%) de votos"

    if st.session_state.municipio == "Todos Agregados":
        nome_coluna_porcentagem += " no estado"

    # Municípios não agregados
    elif st.session_state.municipio != "Todos Agregados" and st.session_state.zona == "Todas Agregadas":
        # Se os municípios não estiverem agregados, mas as zonas agregadas, o total é o total de votos no município para aquele cargo
        chaves += ["nome_municipio"]
        nome_coluna_porcentagem += " no município"
        
    # Se as zonas estiverem separadas, aí filtra pela própria zona
    elif st.session_state.municipio != "Todos Agregados" and st.session_state.zona == "Todas Separadas":
        chaves += ["zona_eleitoral"]
        nome_coluna_porcentagem += " na zona"
    
    elif not isinstance(st.session_state.zona, str):
        nome_coluna_porcentagem += " na zona"
    
    if st.session_state.partido != "Todos":
        nome_coluna_porcentagem += f" dentre os candidatos do {st.session_state.partido}"
            
    df_total_votos = df.groupby(chaves)["votos"].sum().reset_index()

    # Junta o df de totais com o df
    df = df.merge(
        df_total_votos.rename(columns={"votos": "votos_totais"}),  # renomeia coluna para evitar conflito
        on=chaves,
        how="left"
    )

    # Calcula o percentual de votos
    df["perc_votos"] = df["votos"] / df["votos_totais"] * 100
    df["perc_votos"] = df["perc_votos"].apply(lambda x: float(round(x, 2)))

    return df, nome_coluna_porcentagem

# @profile_code
def filtra_e_mostra(df, df_loc):
    # start = time.time()
    colunas_mostradas = []
    df_filt = df.copy()

    # Filtra pelo turno
    df_filt = df_filt[df_filt["turno"] == st.session_state.turno].reset_index(drop=True)

    # Se o ano escolhido não for todos, filtra. Se for, tem que mostrar na tabela de que ano é o registro
    if not isinstance(st.session_state.ano, list):
        df_filt = df_filt.query("ano == @st.session_state.ano")
    else:
        colunas_mostradas.append("ano")

    # Se o cargo escolhido não for todos, filtra
    if st.session_state.cargo != "Todos":
        df_filt = df_filt.query("cargo == @st.session_state.cargo")
    else:
        colunas_mostradas.append("cargo")

    # Se o partido escolhido não for todos, filtra
    if st.session_state.partido != "Todos":
        df_filt = df_filt.query("sigla_partido == @st.session_state.partido")

    # Se houver um município escolhido, filtra
    if st.session_state.municipio.split()[0] != "Todos":
        df_filt = df_filt.query("nome_municipio == @st.session_state.municipio")

    # Se quiser agregar todos, soma os votos entre todos os municípios e zonas
    elif st.session_state.municipio == "Todos Agregados":
        df_filt = (
            df_filt
            .groupby([col for col in df_filt.columns if col not in ["id_municipio", "nome_municipio", "zona_eleitoral", "votos"]], as_index=False)["votos"]
            .sum()
        )

    # Se os municípios não forem agregados, filtra as zonas
    if st.session_state.municipio != "Todos Agregados":
        # Se houver uma zona escolhida, filtra
        if not isinstance(st.session_state.zona, str):
            df_filt = df_filt.query("`zona_eleitoral` == @st.session_state.zona")

        elif st.session_state.zona == "Todas Agregadas":
            df_filt = (
                df_filt
                .groupby([col for col in df_filt.columns if col not in ["zona_eleitoral", "votos"]], as_index=False)["votos"]
                .sum()
            )

        if st.session_state.zona != "Todas Agregadas":
            # Merge das duas bases
            df_votos_e_loc = df_loc.merge(df_filt, on="zona_eleitoral", how="inner")
            colunas_mostradas += ["nome_candidato", "nome_urna", "sigla_partido", "nome_municipio", "zona_eleitoral", "BAIRRO", "votos", "perc_votos", "resultado"]

        else:
            df_votos_e_loc = df_filt
            colunas_mostradas += ["nome_candidato", "nome_urna", "sigla_partido", "nome_municipio", "votos", "perc_votos", "resultado"]
    
    else:
        df_votos_e_loc = df_filt
        colunas_mostradas += ["nome_candidato", "nome_urna", "sigla_partido", "votos", "perc_votos", "resultado"]

    df_votos_e_loc, nome_coluna_porcentagem = faz_porcentagem(df_votos_e_loc)

    # Filtra o nome do candidato pelo termo buscado
    termo_buscado = st.session_state.termo_buscado
    if isinstance(termo_buscado, str) and len(termo_buscado) > 0:
        termo_buscado_sem_acento = unidecode(termo_buscado).lower()
        df_votos_e_loc = df_votos_e_loc[
            df_votos_e_loc["nome_candidato"].apply(lambda x: termo_buscado_sem_acento in unidecode(str(x)).lower()) |
            df_votos_e_loc["nome_urna"].apply(lambda x: termo_buscado_sem_acento in unidecode(str(x)).lower())
        ]

        # Se buscou e não tinha, tem_esse_cara = False
        if df_votos_e_loc.empty:
            st.session_state.tem_esse_cara = False
        # Se buscou e tinha, tem_esse_cara = True
        else:
            st.session_state.tem_esse_cara = True
    else:
        st.session_state.tem_esse_cara = None

    # Emite aviso se tiver mais que 10.000 linhas
    if len(df_votos_e_loc) > MAX_LINHAS:
        st.warning(f"Exibindo apenas as {utils.formata_num(MAX_LINHAS)} primeiras linhas.")

    # Por fim ordena e exibe
    tabela = renomea_colunas(df_votos_e_loc.sort_values("votos", ascending=False)[colunas_mostradas].reset_index(drop=True).head(MAX_LINHAS), nome_coluna_porcentagem)

    # Ajusta o índice para começar em 1
    tabela.index = tabela.index + 1
    
    # Formata a coluna 'votos' para exibição, mantendo o ordenamento com o styler
    # start = time.time()
    tabela_estilizada = tabela.style.format({'Votos': utils.formata_num, nome_coluna_porcentagem: utils.formata_pct})
    # st.write(f"Levou {time.time() - start} segundos para estilizar")

    # Mostra o título e subtítulo (se houver)
    mostra_titulo(mapa=False)

    # Mostra o df
    # start = time.time()
    st.write(tabela_estilizada)
    # st.write(f"Levou {time.time() - start} segundos para mostrar a tabela")

    # st.write(f"Tempo para filtrar e mostrar tabela: {(time.time() - start)} segundos")
    return df_votos_e_loc, tabela

def agrega_votos_por_municipio(df):
    agrupamento = ["id_municipio"]
    if isinstance(st.session_state.ano, list):
        agrupamento += ["ano"]
    if st.session_state.cargo == "Todos":
        agrupamento += ["cargo"]
    
    # Agrupa
    df = df.groupby(agrupamento, as_index=False)["votos"].sum()
    return df

def main(perfila=False):
    largura = streamlit_js_eval(js_expressions='screen.width', key = 'SCR') # 2 espaços desnecessários
    # st.write(largura) # COMENTAR

    tipo_cel = None
    user = streamlit_js_eval(js_expressions='window.navigator.userAgent', want_output = True, key = 'UA')
    if user != None:
        if "iPhone" in user:
            tipo_cel = "iphone"
        else:
            tipo_cel = "outro"
    
    # st.write(largura)
    # st.write(user)
    # st.write(tipo_cel)
    
    # Carrega os dados
    df, df_loc = load_data()

    # Trata os dados
    df, df_loc = trata_dados(df, df_loc)

    # Inicializa o session state
    inicia_session_state()

    if perfila == True:
        st.session_state["perfilamento_ativo"] = st.toggle("Ativar perfilamento", value=st.session_state.get("perfilamento_ativo", False))

    # Passa pelos filtros
    escolhe_filtros(df, df_loc)

    # Filtra tudo que foi escolhido e mostra a tabela
    df_total, tabela = filtra_e_mostra(df, df_loc)

    # Se o usuário quiser ver os municípios separados, e não tiver buscado um termo que não bate com o nome de nenhum candidato, mostra o mapa
    if st.session_state.municipio == "Todos Separados" and st.session_state.tem_esse_cara != False:
        # Mostra o título e subtítulo (se houver)
        mostra_titulo(mapa=True)

        # Agrega a soma de votos totais por município
        df_soma_votos = agrega_votos_por_municipio(df_total)

        # Mostra o mapa
        mapa_choropleth.mostra_mapa(df_soma_votos, largura)

        # Se houver termo buscado, mostra quais são os candidatos que entram, cujos votos o mapa está mostrando
        if st.session_state.tem_esse_cara == True:
            st.markdown(f"#### Candidatos com o termo buscado (cujos votos aparecem no mapa acima):", unsafe_allow_html=True)
            # Mostra combinações únicas de nome_candidato e nome_urna
            df_nomes = renomea_colunas(df_total[["nome_candidato", "nome_urna"]].drop_duplicates().reset_index(drop=True), None)
            df_nomes.index = df_nomes.index + 1
            st.dataframe(df_nomes)

    # Baixar resultados
    st.download_button(
        "📥 Baixar resultados",
        data=tabela.to_csv(index=False, sep=";"),
        file_name=f"resultados_{st.session_state.cargo}_{st.session_state.ano}_T{st.session_state.turno}.csv",
        mime="text/csv"
    )

if __name__ == "__main__":
    main(perfila=False)