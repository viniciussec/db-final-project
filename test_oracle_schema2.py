import oracledb
conn = oracledb.connect("tpch/tpch_password@localhost:1521/FREEPDB1")
cur = conn.cursor()
with open('sql/schema.sql', 'r') as f:
    schema_sql = f.read()
commands = schema_sql.split(';')
for cmd in commands:
    cmd = cmd.strip()
    if not cmd: continue
    try:
        cur.execute(cmd)
        print("Success for:", cmd[:20])
    except Exception as e:
        print("Error:", e, "on:", cmd[:20])
