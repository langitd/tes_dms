import duckdb

con = duckdb.connect()

for nama in ["dms1_sales", "dmsnew_sales", "compliance_log", "outlet_master", "dmsnew_price_list"]:
    con.execute(f"CREATE VIEW {nama} AS SELECT * FROM read_csv_auto('{nama}.csv')")

sql_teks = open("Query_Bagian_B.sql", encoding="utf-8").read()

for i, query in enumerate(sql_teks.split(";"), start=1):
    if query.strip():
        print(f"\n--- HASIL {i} ---")
        print(con.execute(query).df().to_string(index=False))