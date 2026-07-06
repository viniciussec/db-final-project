import psycopg2
from tpch_queries import QUERIES, translate_query
conn = psycopg2.connect("dbname='tpch' user='tpch' password='tpch_password' host='localhost' port='5432'")
cur = conn.cursor()
sql = translate_query(QUERIES[1], 'postgres')
try:
    cur.execute(sql)
    print(cur.fetchall()[:2])
except Exception as e:
    print(e)
