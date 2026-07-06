import oracledb
conn = oracledb.connect("tpch/tpch_password@localhost:1521/FREEPDB1")
cur = conn.cursor()
try:
    cur.execute("SELECT COUNT(*) FROM nation")
    print("Oracle NATION count:", cur.fetchone()[0])
except Exception as e:
    print(e)
