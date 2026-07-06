import pymssql
import time
conn = pymssql.connect(server='localhost', user='sa', password='Tpch_Password123!', database='master', autocommit=True)
cur = conn.cursor()
try:
    cur.execute("DELETE FROM region")
except:
    pass

rows = []
with open('./tpch-dbgen/region.tbl', 'r') as f:
    for line in f:
        data = line.strip('\n').split('|')[:-1]
        if data:
            rows.extend(data)

placeholders = ",".join(["(%s,%s,%s)"] * (len(rows)//3))
start = time.time()
cur.execute(f"INSERT INTO region VALUES {placeholders}", tuple(rows))
print(f"Time: {time.time()-start}")
