# Dockerfile para Streamlit

# Usa uma imagem base oficial do Python
FROM python:3.10-slim-bookworm

# Define o diretório de trabalho dentro do contêiner
WORKDIR /app

# Copia o arquivo de requisitos
COPY requirements.txt .

# Instala as dependências (incluindo streamlit)
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante dos arquivos da aplicação (seu dash_basico.py, etc.)
COPY . .

# Expõe a porta que o Streamlit usa por padrão
EXPOSE 8501

# Define o comando para rodar a aplicação Streamlit
CMD ["streamlit", "run", "dash_basico.py", "--server.port", "8501", "--server.address", "0.0.0.0"]