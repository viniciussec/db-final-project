# Benchmark TPC-H: PostgreSQL vs SQL Server vs Oracle

Este projeto realiza testes de carga e desempenho nos bancos de dados PostgreSQL, SQL Server e Oracle Database utilizando o benchmark padrão TPC-H (Scale Factor 1 = ~1GB).

## Pré-requisitos
- Docker e Docker Compose instalados.
- Python 3.8+ e `pip` instalados.
- `git` e `make` (compilador C) instalados no sistema para compilar o dbgen.

## Passo a Passo de Execução

### 1. Subir os Bancos de Dados
Inicie os containers na sua máquina com o Docker Compose:
```bash
docker-compose up -d
```
Aguarde alguns minutos até que todos os bancos (principalmente Oracle e SQL Server) estejam totalmente inicializados.

### 2. Preparar Ambiente Python
Instale as dependências:
```bash
pip3 install -r requirements.txt
```

### 3. Gerar os Dados (TPC-H dbgen)
Execute o script para clonar o repositório do dbgen, compilá-lo e gerar ~1GB de dados:
```bash
./setup_dbgen.sh
```
*Isso vai gerar vários arquivos `.tbl` na pasta `tpch-dbgen/`.*

### 4. Criar o Schema e Carregar os Dados
Este script criará as tabelas nos três bancos e fará a ingestão (bulk load) dos arquivos `.tbl`.
```bash
python3 load_data.py
```
*Aviso: Este processo pode demorar algum tempo dependendo do seu hardware, pois 1GB de dados está sendo inserido em 3 bancos de dados diferentes.*

### 5. Executar o Benchmark
Este é o script principal. Ele executará as 22 queries do TPC-H em cada um dos bancos, com 20 iterações por query, medindo o tempo de execução.
```bash
python3 benchmark.py
```
*Ao final, um arquivo CSV será gerado na pasta `results/`.*

### 6. Gerar os Relatórios
Gere gráficos comparativos para analisar o desempenho relativo entre os 3 SGBDs:
```bash
python3 report.py
```
*Os gráficos (PNG) serão salvos na pasta `results/`.*
