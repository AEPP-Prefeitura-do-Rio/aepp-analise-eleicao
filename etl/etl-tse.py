import pandas as pd
import polars as pl
import basedosdados as bd

def get_from_bd(billing_id: str) -> pd.DataFrame:
    """Extracts data from the Basedosdados platform and returns a DataFrame."""
    query = """
     SELECT 
        -- Identificadores da votação
        votacao.id_eleicao,
        votacao.ano,
        votacao.turno,
        votacao.id_municipio,
        votacao.zona AS zona_eleitoral,
        votacao.cargo,
        
        -- Dados do candidato
        votacao.sigla_partido,
        votacao.titulo_eleitoral_candidato,
        candidatos.nome AS nome_candidato,
        candidatos.nome_urna,
        
        -- Resultados da votação
        votacao.votos,
        votacao.resultado,
        
    FROM `basedosdados.br_tse_eleicoes.resultados_candidato_municipio_zona` AS votacao
    LEFT JOIN `basedosdados.br_tse_eleicoes.candidatos` AS candidatos
    ON votacao.id_eleicao = candidatos.id_eleicao
    AND votacao.titulo_eleitoral_candidato = candidatos.titulo_eleitoral
    
    WHERE votacao.ano IN (2022, 2024)
    AND votacao.sigla_uf = 'RJ'
    """
    
    df = bd.read_sql(query, billing_project_id=billing_id)
    
    return df

def save_df(df: pd.DataFrame, file_path: str, csv: bool = False) -> None:
    """Saves the DataFrame to a CSV/XLSX file."""
    
    if csv:
        df.to_csv(file_path + '.csv', index=False, encoding='utf-8')
    else:
        df.to_excel(file_path + '.xlsx', index=False, engine='openpyxl')

def transforma_em_parquet():
    # Lê com polars
    colunas = ["ano", "turno", "id_municipio", "nome_municipio", "zona_eleitoral", "cargo", "sigla_partido", "nome_candidato", "nome_urna", "votos", "resultado"]

    df = pl.read_excel("data/intermediarios/xlsx/resultado_eleitoral_erj.xlsx", columns=colunas, schema_overrides={
        "ano": pl.Int64,
        "turno": pl.Int64,
        "id_municipio": pl.String,
        "zona_eleitoral": pl.Int64,
        "votos": pl.Int64
    })

    df_loc = pl.read_excel("data/intermediarios/xlsx/lat_long_zonas_eleitorais_erj.xlsx")

    # Salve em Parquet
    df.write_parquet("data/intermediarios/parquet/resultado_eleitoral_erj.parquet")
    df_loc.write_parquet("data/intermediarios/parquet/lat_long_zonas_eleitorais_erj.parquet")

def main():
    
    BILLING_ID = 'teste-tecnico-pcrj'
    file_path = 'data/intermediarios/Resultado Eleitoral - ERJ - 2022-2024'

    # Extract data from BD
    df = get_from_bd(BILLING_ID)
    
    # Save in output as a XLSX file
    save_df(df, file_path=file_path, csv=False)

if __name__ == '__main__':
    transforma_em_parquet()