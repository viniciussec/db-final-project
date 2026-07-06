import psycopg2
import pymssql
import oracledb
import time
import pandas as pd
import numpy as np
import os
from tqdm import tqdm
from tpch_queries import QUERIES, translate_query

# Configurações de Conexão
DB_CONFIGS = {
    'postgres': {
        'dsn': "dbname='tpch' user='tpch' password='tpch_password' host='localhost' port='5432'",
    },
    'sqlserver': {
        'kwargs': {'server': 'localhost', 'user': 'sa', 'password': 'Tpch_Password123!', 'database': 'master'},
    },
    'oracle': {
        'dsn': "tpch/tpch_password@localhost:1521/FREEPDB1",
    }
}

ITERATIONS = 20

def run_benchmark(db_type, conn, cursor):
    print(f"\\nIniciando benchmark para: {db_type.upper()}")
    results = []
    
    for q_num, query_text in QUERIES.items():
        sql = translate_query(query_text, db_type)
        times = []
        
        print(f"Executando Query {q_num}...")
        for i in tqdm(range(ITERATIONS), desc=f"Q{q_num}", leave=False):
            start = time.time()
            try:
                cursor.execute(sql)
                # Fetchall is needed to actually consume the cursor in some DBs
                _ = cursor.fetchall() 
                end = time.time()
                times.append(end - start)
            except Exception as e:
                # Se falhar, faz rollback para não travar a próxima execução
                try:
                    conn.rollback()
                except:
                    pass
                print(f"Erro na Query {q_num} iteração {i+1} ({db_type}): {e}")
                times.append(None)
                
        # Calcula as métricas se não houve falhas totais
        valid_times = [t for t in times if t is not None]
        if valid_times:
            results.append({
                'db_type': db_type,
                'query_num': q_num,
                'min_time': np.min(valid_times),
                'max_time': np.max(valid_times),
                'avg_time': np.mean(valid_times),
                'median_time': np.median(valid_times),
                'success_rate': len(valid_times) / ITERATIONS * 100
            })
        else:
             results.append({
                'db_type': db_type,
                'query_num': q_num,
                'min_time': None, 'max_time': None, 'avg_time': None, 'median_time': None,
                'success_rate': 0.0
            })
             
    return results

def main():
    os.makedirs('results', exist_ok=True)
    all_results = []
    
    # Postgres
    try:
        conn = psycopg2.connect(DB_CONFIGS['postgres']['dsn'])
        cursor = conn.cursor()
        # Define timeout de 5 minutos por query para evitar travamentos
        cursor.execute("SET statement_timeout = '300000'")
        res = run_benchmark('postgres', conn, cursor)
        all_results.extend(res)
        conn.close()
    except Exception as e:
        print(f"Falha ao conectar/executar Postgres: {e}")

    # SQL Server
    try:
        conn = pymssql.connect(autocommit=True, **DB_CONFIGS['sqlserver']['kwargs'])
        cursor = conn.cursor()
        res = run_benchmark('sqlserver', conn, cursor)
        all_results.extend(res)
        conn.close()
    except Exception as e:
        print(f"Falha ao conectar/executar SQL Server: {e}")

    # Oracle
    try:
        conn = oracledb.connect(DB_CONFIGS['oracle']['dsn'])
        cursor = conn.cursor()
        res = run_benchmark('oracle', conn, cursor)
        all_results.extend(res)
        conn.close()
    except Exception as e:
        print(f"Falha ao conectar/executar Oracle: {e}")

    if all_results:
        df = pd.DataFrame(all_results)
        output_file = f"results/benchmark_results_{int(time.time())}.csv"
        df.to_csv(output_file, index=False)
        print(f"\\nResultados salvos em {output_file}")
    else:
        print("Nenhum resultado foi gerado.")

if __name__ == '__main__':
    main()
