# Dicionário com as 22 consultas do TPC-H (versões padrão com substituições simples aplicadas)
# As substituições padrão foram feitas com valores fixos para facilitar o teste de benchmark.

QUERIES = {
    1: """
        SELECT l_returnflag, l_linestatus, sum(l_quantity) as sum_qty,
        sum(l_extendedprice) as sum_base_price,
        sum(l_extendedprice * (1 - l_discount)) as sum_disc_price,
        sum(l_extendedprice * (1 - l_discount) * (1 + l_tax)) as sum_charge,
        avg(l_quantity) as avg_qty, avg(l_extendedprice) as avg_price,
        avg(l_discount) as avg_disc, count(*) as count_order
        FROM lineitem
        WHERE l_shipdate <= '1998-09-02'
        GROUP BY l_returnflag, l_linestatus
        ORDER BY l_returnflag, l_linestatus
    """,
    2: """
        SELECT * FROM (
        SELECT s_acctbal, s_name, n_name, p_partkey, p_mfgr,
        s_address, s_phone, s_comment
        FROM part, supplier, partsupp, nation, region
        WHERE p_partkey = ps_partkey AND s_suppkey = ps_suppkey
        AND p_size = 15 AND p_type LIKE '%BRASS'
        AND s_nationkey = n_nationkey AND n_regionkey = r_regionkey
        AND r_name = 'EUROPE' AND ps_supplycost = (
            SELECT min(ps_supplycost) FROM partsupp, supplier, nation, region
            WHERE p_partkey = ps_partkey AND s_suppkey = ps_suppkey
            AND s_nationkey = n_nationkey AND n_regionkey = r_regionkey
            AND r_name = 'EUROPE'
        )
        ORDER BY s_acctbal desc, n_name, s_name, p_partkey
        ) sub WHERE ROWNUM <= 100
    """, # Nota: ROWNUM ou LIMIT devem ser traduzidos no benchmark
    3: """
        SELECT * FROM (
        SELECT l_orderkey, sum(l_extendedprice * (1 - l_discount)) as revenue,
        o_orderdate, o_shippriority
        FROM customer, orders, lineitem
        WHERE c_mktsegment = 'BUILDING' AND c_custkey = o_custkey
        AND l_orderkey = o_orderkey AND o_orderdate < '1995-03-15'
        AND l_shipdate > '1995-03-15'
        GROUP BY l_orderkey, o_orderdate, o_shippriority
        ORDER BY revenue desc, o_orderdate
        ) sub WHERE ROWNUM <= 10
    """,
    4: """
        SELECT o_orderpriority, count(*) as order_count
        FROM orders
        WHERE o_orderdate >= '1993-07-01' AND o_orderdate < '1993-10-01'
        AND exists (
            SELECT * FROM lineitem
            WHERE l_orderkey = o_orderkey AND l_commitdate < l_receiptdate
        )
        GROUP BY o_orderpriority
        ORDER BY o_orderpriority
    """,
    5: """
        SELECT n_name, sum(l_extendedprice * (1 - l_discount)) as revenue
        FROM customer, orders, lineitem, supplier, nation, region
        WHERE c_custkey = o_custkey AND l_orderkey = o_orderkey
        AND l_suppkey = s_suppkey AND c_nationkey = s_nationkey
        AND s_nationkey = n_nationkey AND n_regionkey = r_regionkey
        AND r_name = 'ASIA' AND o_orderdate >= '1994-01-01'
        AND o_orderdate < '1995-01-01'
        GROUP BY n_name
        ORDER BY revenue desc
    """,
    6: """
        SELECT sum(l_extendedprice * l_discount) as revenue
        FROM lineitem
        WHERE l_shipdate >= '1994-01-01' AND l_shipdate < '1995-01-01'
        AND l_discount between 0.05 AND 0.07 AND l_quantity < 24
    """,
    7: """
        SELECT supp_nation, cust_nation, l_year, sum(volume) as revenue
        FROM (
            SELECT n1.n_name as supp_nation, n2.n_name as cust_nation,
            EXTRACT(year FROM l_shipdate) as l_year,
            l_extendedprice * (1 - l_discount) as volume
            FROM supplier, lineitem, orders, customer, nation n1, nation n2
            WHERE s_suppkey = l_suppkey AND o_orderkey = l_orderkey
            AND c_custkey = o_custkey AND s_nationkey = n1.n_nationkey
            AND c_nationkey = n2.n_nationkey
            AND ((n1.n_name = 'FRANCE' AND n2.n_name = 'GERMANY')
              OR (n1.n_name = 'GERMANY' AND n2.n_name = 'FRANCE'))
            AND l_shipdate between '1995-01-01' AND '1996-12-31'
        ) shipping
        GROUP BY supp_nation, cust_nation, l_year
        ORDER BY supp_nation, cust_nation, l_year
    """,
    8: """
        SELECT o_year, sum(case when nation = 'BRAZIL' then volume else 0 end) / sum(volume) as mkt_share
        FROM (
            SELECT EXTRACT(year FROM o_orderdate) as o_year,
            l_extendedprice * (1 - l_discount) as volume, n2.n_name as nation
            FROM part, supplier, lineitem, orders, customer, nation n1, nation n2, region
            WHERE p_partkey = l_partkey AND s_suppkey = l_suppkey
            AND l_orderkey = o_orderkey AND o_custkey = c_custkey
            AND c_nationkey = n1.n_nationkey AND n1.n_regionkey = r_regionkey
            AND r_name = 'AMERICA' AND s_nationkey = n2.n_nationkey
            AND o_orderdate between '1995-01-01' AND '1996-12-31'
            AND p_type = 'ECONOMY ANODIZED STEEL'
        ) all_nations
        GROUP BY o_year
        ORDER BY o_year
    """,
    9: """
        SELECT nation, o_year, sum(amount) as sum_profit
        FROM (
            SELECT n_name as nation, EXTRACT(year FROM o_orderdate) as o_year,
            l_extendedprice * (1 - l_discount) - ps_supplycost * l_quantity as amount
            FROM part, supplier, lineitem, partsupp, orders, nation
            WHERE s_suppkey = l_suppkey AND ps_suppkey = l_suppkey
            AND ps_partkey = l_partkey AND p_partkey = l_partkey
            AND o_orderkey = l_orderkey AND s_nationkey = n_nationkey
            AND p_name like '%green%'
        ) profit
        GROUP BY nation, o_year
        ORDER BY nation, o_year desc
    """,
    10: """
        SELECT * FROM (
        SELECT c_custkey, c_name, sum(l_extendedprice * (1 - l_discount)) as revenue,
        c_acctbal, n_name, c_address, c_phone, c_comment
        FROM customer, orders, lineitem, nation
        WHERE c_custkey = o_custkey AND l_orderkey = o_orderkey
        AND o_orderdate >= '1993-10-01' AND o_orderdate < '1994-01-01'
        AND l_returnflag = 'R' AND c_nationkey = n_nationkey
        GROUP BY c_custkey, c_name, c_acctbal, c_phone, n_name, c_address, c_comment
        ORDER BY revenue desc
        ) sub WHERE ROWNUM <= 20
    """,
    11: """
        SELECT ps_partkey, sum(ps_supplycost * ps_availqty) as value
        FROM partsupp, supplier, nation
        WHERE ps_suppkey = s_suppkey AND s_nationkey = n_nationkey
        AND n_name = 'GERMANY'
        GROUP BY ps_partkey having
        sum(ps_supplycost * ps_availqty) > (
            SELECT sum(ps_supplycost * ps_availqty) * 0.0001000000
            FROM partsupp, supplier, nation
            WHERE ps_suppkey = s_suppkey AND s_nationkey = n_nationkey
            AND n_name = 'GERMANY'
        )
        ORDER BY value desc
    """,
    12: """
        SELECT l_shipmode,
        sum(case when o_orderpriority = '1-URGENT' or o_orderpriority = '2-HIGH' then 1 else 0 end) as high_line_count,
        sum(case when o_orderpriority <> '1-URGENT' and o_orderpriority <> '2-HIGH' then 1 else 0 end) as low_line_count
        FROM orders, lineitem
        WHERE o_orderkey = l_orderkey
        AND l_shipmode in ('MAIL', 'SHIP')
        AND l_commitdate < l_receiptdate
        AND l_shipdate < l_commitdate
        AND l_receiptdate >= '1994-01-01' AND l_receiptdate < '1995-01-01'
        GROUP BY l_shipmode
        ORDER BY l_shipmode
    """,
    13: """
        SELECT c_count, count(*) as custdist
        FROM (
            SELECT c_custkey, count(o_orderkey) as c_count
            FROM customer left outer join orders on
            c_custkey = o_custkey and o_comment not like '%special%requests%'
            GROUP BY c_custkey
        ) c_orders
        GROUP BY c_count
        ORDER BY custdist desc, c_count desc
    """,
    14: """
        SELECT 100.00 * sum(case when p_type like 'PROMO%' then l_extendedprice * (1 - l_discount) else 0 end) / sum(l_extendedprice * (1 - l_discount)) as promo_revenue
        FROM lineitem, part
        WHERE l_partkey = p_partkey
        AND l_shipdate >= '1995-09-01' AND l_shipdate < '1995-10-01'
    """,
    15: """
        WITH revenue0 AS (
            SELECT l_suppkey AS supplier_no,
            sum(l_extendedprice * (1 - l_discount)) AS total_revenue
            FROM lineitem
            WHERE l_shipdate >= '1996-01-01' AND l_shipdate < '1996-04-01'
            GROUP BY l_suppkey
        )
        SELECT s_suppkey, s_name, s_address, s_phone, total_revenue
        FROM supplier, revenue0
        WHERE s_suppkey = supplier_no
        AND total_revenue = (SELECT max(total_revenue) FROM revenue0)
        ORDER BY s_suppkey
    """,
    16: """
        SELECT p_brand, p_type, p_size, count(distinct ps_suppkey) as supplier_cnt
        FROM partsupp, part
        WHERE p_partkey = ps_partkey AND p_brand <> 'Brand#45'
        AND p_type not like 'MEDIUM POLISHED%'
        AND p_size in (49, 14, 23, 45, 19, 3, 36, 9)
        AND ps_suppkey not in (
            SELECT s_suppkey FROM supplier WHERE s_comment like '%Customer%Complaints%'
        )
        GROUP BY p_brand, p_type, p_size
        ORDER BY supplier_cnt desc, p_brand, p_type, p_size
    """,
    17: """
        WITH avg_qty AS (
            SELECT l_partkey AS aq_partkey, 0.2 * avg(l_quantity) AS threshold
            FROM lineitem
            GROUP BY l_partkey
        )
        SELECT sum(li.l_extendedprice) / 7.0 as avg_yearly
        FROM lineitem li
        JOIN part ON part.p_partkey = li.l_partkey
        JOIN avg_qty ON avg_qty.aq_partkey = li.l_partkey
        WHERE part.p_brand = 'Brand#23'
        AND part.p_container = 'MED BOX'
        AND li.l_quantity < avg_qty.threshold
    """,
    18: """
        SELECT * FROM (
        SELECT c_name, c_custkey, o_orderkey, o_orderdate, o_totalprice, sum(l_quantity)
        FROM customer, orders, lineitem
        WHERE o_orderkey in (
            SELECT l_orderkey FROM lineitem GROUP BY l_orderkey having sum(l_quantity) > 300
        )
        AND c_custkey = o_custkey AND o_orderkey = l_orderkey
        GROUP BY c_name, c_custkey, o_orderkey, o_orderdate, o_totalprice
        ORDER BY o_totalprice desc, o_orderdate
        ) sub WHERE ROWNUM <= 100
    """,
    19: """
        SELECT sum(l_extendedprice* (1 - l_discount)) as revenue
        FROM lineitem, part
        WHERE (
            p_partkey = l_partkey AND p_brand = 'Brand#12' AND p_container in ('SM CASE', 'SM BOX', 'SM PACK', 'SM PKG') AND l_quantity >= 1 AND l_quantity <= 1 + 10 AND p_size between 1 AND 5 AND l_shipmode in ('AIR', 'AIR REG') AND l_shipinstruct = 'DELIVER IN PERSON'
        ) OR (
            p_partkey = l_partkey AND p_brand = 'Brand#23' AND p_container in ('MED BAG', 'MED BOX', 'MED PKG', 'MED PACK') AND l_quantity >= 10 AND l_quantity <= 10 + 10 AND p_size between 1 AND 10 AND l_shipmode in ('AIR', 'AIR REG') AND l_shipinstruct = 'DELIVER IN PERSON'
        ) OR (
            p_partkey = l_partkey AND p_brand = 'Brand#34' AND p_container in ('LG CASE', 'LG BOX', 'LG PACK', 'LG PKG') AND l_quantity >= 20 AND l_quantity <= 20 + 10 AND p_size between 1 AND 15 AND l_shipmode in ('AIR', 'AIR REG') AND l_shipinstruct = 'DELIVER IN PERSON'
        )
    """,
    20: """
        WITH lineitem_agg AS (
            SELECT l_partkey, l_suppkey, 0.5 * sum(l_quantity) AS sum_qty
            FROM lineitem
            WHERE l_shipdate >= '1994-01-01' AND l_shipdate < '1995-01-01'
            GROUP BY l_partkey, l_suppkey
        )
        SELECT s_name, s_address
        FROM supplier, nation
        WHERE s_suppkey in (
            SELECT ps_suppkey
            FROM partsupp
            JOIN lineitem_agg ON lineitem_agg.l_partkey = ps_partkey AND lineitem_agg.l_suppkey = ps_suppkey
            WHERE ps_partkey in (
                SELECT p_partkey FROM part WHERE p_name like 'forest%'
            )
            AND ps_availqty > lineitem_agg.sum_qty
        )
        AND s_nationkey = n_nationkey AND n_name = 'CANADA'
        ORDER BY s_name
    """,
    21: """
        SELECT * FROM (
        SELECT s_name, count(*) as numwait
        FROM supplier, lineitem l1, orders, nation
        WHERE s_suppkey = l1.l_suppkey AND o_orderkey = l1.l_orderkey
        AND o_orderstatus = 'F' AND l1.l_receiptdate > l1.l_commitdate
        AND exists (
            SELECT * FROM lineitem l2 WHERE l2.l_orderkey = l1.l_orderkey AND l2.l_suppkey <> l1.l_suppkey
        )
        AND not exists (
            SELECT * FROM lineitem l3 WHERE l3.l_orderkey = l1.l_orderkey AND l3.l_suppkey <> l1.l_suppkey AND l3.l_receiptdate > l3.l_commitdate
        )
        AND s_nationkey = n_nationkey AND n_name = 'SAUDI ARABIA'
        GROUP BY s_name
        ORDER BY numwait desc, s_name
        ) sub WHERE ROWNUM <= 100
    """,
    22: """
        SELECT cntrycode, count(*) as numcust, sum(c_acctbal) as totacctbal
        FROM (
            SELECT SUBSTRING(c_phone FROM 1 FOR 2) as cntrycode, c_acctbal
            FROM customer
            WHERE SUBSTRING(c_phone FROM 1 FOR 2) in ('13', '31', '23', '29', '30', '18', '17')
            AND c_acctbal > (
                SELECT avg(c_acctbal) FROM customer
                WHERE c_acctbal > 0.00
                AND SUBSTRING(c_phone FROM 1 FOR 2) in ('13', '31', '23', '29', '30', '18', '17')
            )
            AND not exists (
                SELECT * FROM orders WHERE o_custkey = c_custkey
            )
        ) custsale
        GROUP BY cntrycode
        ORDER BY cntrycode
    """
}

import re

def translate_query(query, db_type):
    if db_type == 'postgres':
        # Trata ROWNUM: extrai inner query e adiciona LIMIT ao final
        def pg_rownum(m):
            inner = m.group(1).strip()
            limit = m.group(2).strip()
            return f"{inner}\n        LIMIT {limit}"
        query = re.sub(
            r'SELECT \* FROM \(\s*(.*?)\s*\)\s*sub\s+WHERE\s+ROWNUM\s*<=\s*(\d+)',
            pg_rownum, query, flags=re.DOTALL
        )
        return query

    elif db_type == 'sqlserver':
        # EXTRACT(year FROM col) → YEAR(col)
        query = re.sub(r'EXTRACT\(year FROM ([^)]+)\)', r'YEAR(\1)', query)
        query = query.replace('SUBSTRING(c_phone FROM 1 FOR 2)', 'SUBSTRING(c_phone, 1, 2)')
        # Trata ROWNUM: adiciona TOP N após o primeiro SELECT
        def ss_rownum(m):
            inner = m.group(1).strip()
            limit = m.group(2).strip()
            inner = re.sub(r'^SELECT ', f'SELECT TOP {limit} ', inner, count=1)
            return inner
        query = re.sub(
            r'SELECT \* FROM \(\s*(.*?)\s*\)\s*sub\s+WHERE\s+ROWNUM\s*<=\s*(\d+)',
            ss_rownum, query, flags=re.DOTALL
        )
        return query

    elif db_type == 'oracle':
        query = query.replace('SUBSTRING(c_phone FROM 1 FOR 2)', 'SUBSTR(c_phone, 1, 2)')
        # Converte literais de data 'YYYY-MM-DD' para TO_DATE(..., 'YYYY-MM-DD')
        # O Oracle não aceita strings ISO no formato padrão sem conversão explícita
        query = re.sub(
            r"'(\d{4}-\d{2}-\d{2})'",
            r"TO_DATE('\1', 'YYYY-MM-DD')",
            query
        )
        return query

    return query
