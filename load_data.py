import os
import psycopg2
import psycopg2.extras
import pymssql
import oracledb
import time

# Configurações de Conexão
DB_CONFIGS = {
    'postgres': {
        'dsn': "dbname='tpch' user='tpch' password='tpch_password' host='localhost' port='5432'",
        'type': 'postgres'
    },
    'sqlserver': {
        'kwargs': {'server': 'localhost', 'user': 'sa', 'password': 'Tpch_Password123!', 'database': 'master'},
        'type': 'sqlserver'
    },
    'oracle': {
        'dsn': "tpch/tpch_password@localhost:1521/FREEPDB1", # O Gvenzl Oracle Free cria o FREEPDB1 por padrão
        'type': 'oracle'
    }
}

DATA_DIR = './tpch-dbgen'
SCHEMA_FILE = './sql/schema.sql'

TABLES = [
    'region', 'nation', 'part', 'supplier', 'partsupp', 'customer', 'orders', 'lineitem'
]

def execute_schema(cursor, db_type, schema_sql):
    commands = schema_sql.split(';')
    for cmd in commands:
        cmd = cmd.strip()
        if not cmd:
            continue
        try:
            cursor.execute(cmd)
        except Exception as e:
            try:
                cursor.connection.rollback()
            except:
                pass

def load_data_postgres(conn, table, file_path):
    print(f"Postgres: Carregando {table}...")
    start = time.time()
    
    batch_size = 50000
    rows = []
    
    with conn.cursor() as cur:
        with open(file_path, 'r') as f:
            for line in f:
                data = line.strip('\n').split('|')[:-1]
                if not data: continue
                rows.append(tuple(data))
                
                if len(rows) >= batch_size:
                    psycopg2.extras.execute_values(
                        cur, f"INSERT INTO {table} VALUES %s", rows
                    )
                    rows = []
            
            if rows:
                psycopg2.extras.execute_values(
                    cur, f"INSERT INTO {table} VALUES %s", rows
                )
    
    conn.commit()
    print(f"Postgres: {table} carregada em {time.time()-start:.2f} segundos.")

def load_data_sqlserver(conn, table, file_path):
    print(f"SQL Server: Carregando {table}...")
    start = time.time()
    cursor = conn.cursor()
    
    batch_size = 100
    rows = []
    
    with open(file_path, 'r') as f:
        for line in f:
            data = line.strip('\n').split('|')[:-1]
            if not data: continue
            rows.extend(data)
            
            if len(rows) // len(data) >= batch_size:
                cols_count = len(data)
                placeholders = ",".join(["(" + ",".join(["%s"]*cols_count) + ")"] * batch_size)
                cursor.execute(f"INSERT INTO {table} VALUES {placeholders}", tuple(rows))
                rows = []
                
        if rows:
            cols_count = len(data)
            rem_size = len(rows) // cols_count
            placeholders = ",".join(["(" + ",".join(["%s"]*cols_count) + ")"] * rem_size)
            cursor.execute(f"INSERT INTO {table} VALUES {placeholders}", tuple(rows))
            
    print(f"SQL Server: {table} carregada em {time.time()-start:.2f} segundos.")


def load_data_oracle(conn, table, file_path):
    print(f"Oracle: Carregando {table}...")
    start = time.time()
    cursor = conn.cursor()
    
    batch_size = 5000
    rows = []
    
    with open(file_path, 'r') as f:
        for line in f:
            data = line.strip('\n').split('|')[:-1]
            if not data: continue
            rows.append(tuple(data))
            
            if len(rows) >= batch_size:
                # Oracle bind variables are :1, :2, etc
                placeholders = ','.join([f":{i+1}" for i in range(len(rows[0]))])
                cursor.executemany(f"INSERT INTO {table} VALUES ({placeholders})", rows)
                rows = []
                
        if rows:
            placeholders = ','.join([f":{i+1}" for i in range(len(rows[0]))])
            cursor.executemany(f"INSERT INTO {table} VALUES ({placeholders})", rows)
            
    conn.commit()
    print(f"Oracle: {table} carregada em {time.time()-start:.2f} segundos.")

def main():
    print("Iniciando Carga de Dados TPC-H")
    with open(SCHEMA_FILE, 'r') as f:
        schema_sql = f.read()

    # PostgreSQL
    try:
        conn = psycopg2.connect(DB_CONFIGS['postgres']['dsn'])
        with conn.cursor() as cur:
            execute_schema(cur, 'postgres', schema_sql)
        conn.commit()
        
        # Limpar tabelas de uma vez com CASCADE
        with conn.cursor() as cur:
            tables_str = ", ".join(TABLES)
            try:
                cur.execute(f"TRUNCATE TABLE {tables_str} CASCADE")
            except Exception as e:
                conn.rollback()
        conn.commit()
        
        for table in TABLES:
            file_path = os.path.join(DATA_DIR, f"{table}.tbl")
            if os.path.exists(file_path):
                load_data_postgres(conn, table, file_path)
        conn.close()
    except Exception as e:
        print(f"Erro no PostgreSQL: {e}")

    # SQL Server
    try:
        conn = pymssql.connect(autocommit=True, **DB_CONFIGS['sqlserver']['kwargs'])
        cursor = conn.cursor()
        execute_schema(cursor, 'sqlserver', schema_sql)
        
        for table in reversed(TABLES):
            try:
                # SQL Server DELETE FROM pode ser lento sem índices, usando TRUNCATE onde possível ou DELETE otimizado
                # Mas para evitar travar, vamos apenas usar DELETE (menor volume que Postgres por não ter MVCC tão agressivo aqui)
                cursor.execute(f"DELETE FROM {table}")
            except:
                pass
                
        for table in TABLES:
            file_path = os.path.join(DATA_DIR, f"{table}.tbl")
            if os.path.exists(file_path):
                load_data_sqlserver(conn, table, file_path)
        conn.close()
    except Exception as e:
        print(f"Erro no SQL Server: {e}")

    # Oracle
    try:
        # Oracle client requires oracledb
        conn = oracledb.connect(DB_CONFIGS['oracle']['dsn'])
        cursor = conn.cursor()
        execute_schema(cursor, 'oracle', schema_sql)
        conn.commit()
        
        for table in reversed(TABLES):
            try:
                # Oracle suporta TRUNCATE CASCADE desde o 12c
                cursor.execute(f"TRUNCATE TABLE {table} CASCADE")
            except:
                pass
        conn.commit()
        
        for table in TABLES:
            file_path = os.path.join(DATA_DIR, f"{table}.tbl")
            if os.path.exists(file_path):
                load_data_oracle(conn, table, file_path)
        conn.close()
    except Exception as e:
        print(f"Erro no Oracle: {e}")

if __name__ == '__main__':
    main()
