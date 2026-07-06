import oracledb
conn = oracledb.connect("tpch/tpch_password@localhost:1521/FREEPDB1")
cur = conn.cursor()
try:
    cur.execute("CREATE TABLE test (id INTEGER)")
    print("Created successfully")
except Exception as e:
    print("Error:", e)
