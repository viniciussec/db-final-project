"""
Carrega apenas as tabelas 'orders' e 'lineitem' no Oracle.
Corrige o erro ORA-01861 convertendo explicitamente as colunas DATE
com TO_DATE(:col, 'YYYY-MM-DD').
"""

import os
import time
import oracledb

ORACLE_DSN = "tpch/tpch_password@localhost:1521/FREEPDB1"
DATA_DIR = './tpch-dbgen'

# ---------------------------------------------------------------------------
# Definição dos INSERTs com TO_DATE nas colunas de data
# ---------------------------------------------------------------------------

# orders: coluna de data é a 5ª (índice 4) → o_orderdate
# INSERT INTO orders VALUES (:1,:2,:3,:4, TO_DATE(:5,'YYYY-MM-DD'), :6,:7,:8,:9)
ORDERS_INSERT = (
    "INSERT INTO orders VALUES ("
    ":1, :2, :3, :4, "
    "TO_DATE(:5, 'YYYY-MM-DD'), "
    ":6, :7, :8, :9"
    ")"
)

# lineitem: colunas de data são a 11ª, 12ª e 13ª (índices 10, 11, 12)
# l_shipdate, l_commitdate, l_receiptdate
LINEITEM_INSERT = (
    "INSERT INTO lineitem VALUES ("
    ":1, :2, :3, :4, :5, :6, :7, :8, :9, :10, "
    "TO_DATE(:11, 'YYYY-MM-DD'), "
    "TO_DATE(:12, 'YYYY-MM-DD'), "
    "TO_DATE(:13, 'YYYY-MM-DD'), "
    ":14, :15, :16"
    ")"
)

# ---------------------------------------------------------------------------

def load_table(conn, table: str, file_path: str, insert_sql: str, batch_size: int = 5000):
    print(f"Oracle: Carregando {table}...")
    start = time.time()
    cursor = conn.cursor()

    rows = []
    with open(file_path, 'r') as f:
        for line in f:
            data = line.strip('\n').split('|')[:-1]
            if not data:
                continue
            rows.append(tuple(data))

            if len(rows) >= batch_size:
                cursor.executemany(insert_sql, rows)
                conn.commit()
                rows = []

    if rows:
        cursor.executemany(insert_sql, rows)
        conn.commit()

    elapsed = time.time() - start
    print(f"Oracle: {table} carregada em {elapsed:.2f} segundos.")


def truncate_tables(conn):
    """Trunca lineitem primeiro (depende de orders), depois orders."""
    cursor = conn.cursor()
    for table in ['lineitem', 'orders']:
        try:
            cursor.execute(f"TRUNCATE TABLE {table}")
            print(f"Oracle: {table} truncada.")
        except Exception as e:
            print(f"Oracle: aviso ao truncar {table}: {e}")
    conn.commit()


def main():
    print("=== Carga Oracle: orders + lineitem ===")
    try:
        conn = oracledb.connect(ORACLE_DSN)
    except Exception as e:
        print(f"Erro ao conectar no Oracle: {e}")
        return

    truncate_tables(conn)

    # Carregar orders
    orders_path = os.path.join(DATA_DIR, 'orders.tbl')
    if os.path.exists(orders_path):
        load_table(conn, 'orders', orders_path, ORDERS_INSERT)
    else:
        print(f"Arquivo não encontrado: {orders_path}")

    # Carregar lineitem
    lineitem_path = os.path.join(DATA_DIR, 'lineitem.tbl')
    if os.path.exists(lineitem_path):
        load_table(conn, 'lineitem', lineitem_path, LINEITEM_INSERT)
    else:
        print(f"Arquivo não encontrado: {lineitem_path}")

    conn.close()
    print("=== Carga concluída ===")


if __name__ == '__main__':
    main()
