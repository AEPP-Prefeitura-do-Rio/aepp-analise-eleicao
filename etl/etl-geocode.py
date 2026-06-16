import os
import time
import pandas as pd

from dotenv import load_dotenv
from geopy.geocoders import GoogleV3

def get_ez_address(path: str, full_address_col: str = 'endereco_completo') -> pd.DataFrame:
    """
    Read the XLSX file with the addresses from the electoral zones (EZ). 
    It also creates the columns 'endereco_completo', 'latitude' and 'longitude'. The first one concatenates all the key columns to form the full address
    """
    
    df = (
        pd.read_excel(path, skiprows=1, usecols="A:D")
        .query('NOME.str.contains("ZONA")', engine='python')
    )

    df['zona_eleitoral'] = df.NOME.str.extract(r'ZONA - ([0-9]{3,})').astype(int)
    
    df[full_address_col] = df.ENDERECO + ', ' + df.BAIRRO + ',' + df.MUNICIPIO + ', RJ, Brasil'

    df['latitude'] = None
    df['longitude'] = None
    
    return df

def generate_coordinates(geolocator: GoogleV3, 
                         df: pd.DataFrame,
                         address_col: str) -> pd.DataFrame:
    """
    Fetches latitude and longitude for each address in the DataFrame
    """
    for i, row in df.iterrows():
        try:
            location = geolocator.geocode(row[address_col], timeout=10)
            if location:
                df.at[i, 'latitude'] = location.latitude
                df.at[i, 'longitude'] = location.longitude
            else:
                print(f'Location not found for: {row[address_col]}')
        except Exception as e:
            print(f'Error fetching coordinates for {row[address_col]}: {e}')
        
        time.sleep(0.1)
        
    return df

def save_df(df: pd.DataFrame, output_path: str, csv: bool = False) -> None:
    """Saves the DataFrame to a CSV/XLSX file."""
    
    if csv:
        df.to_csv(output_path + '.csv', index=False, encoding='utf-8')
    else:
        df.to_excel(output_path + '.xlsx', index=False, engine='openpyxl')
        

def main():    
    # Setting up the Google Maps API
    load_dotenv()
    
    maps_api_key = os.getenv('GOOGLE_API_KEY')
    
    if not maps_api_key:
        raise ValueError('Google Maps API key not found. Please set the GOOGLE_API_KEY environment variable')
    
    geolocator = GoogleV3(api_key=maps_api_key)
    
    file_path = 'data/input/Listagem de Todas as Centrais de Atendimento e Zonas Eleitorais.xlsx'
    
    output_path = 'data/output/Lat-long - Zonas Eleitorais ERJ'
    
    df_ez_address = get_ez_address(path=file_path)
    
    df_ez_address = generate_coordinates(geolocator,
                                         df_ez_address,
                                         address_col='endereco_completo')
    
    save_df(df_ez_address,
            output_path = output_path)
    
if __name__ == "__main__":
    main()