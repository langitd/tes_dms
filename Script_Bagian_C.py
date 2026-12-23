
import pandas as pd

# C1 - Baca CSV
d1 = pd.read_csv("dms1_sales.csv")
d2 = pd.read_csv("dmsnew_sales.csv")

# C2 - Bersihkan DMS New
d2 = d2.drop_duplicates()
d2 = d2[d2["status"] == "POSTED"]
print("dmsnew bersih:", len(d2), "baris")

# C3 - Gabungkan per invoice_no + sku (anti ganda)
d1_sum = d1.groupby(["invoice_no", "sku"], as_index=False)["net_amount"].sum()
d2_sum = d2.groupby(["invoice_no", "sku"], as_index=False)["net_amount"].sum()

df = pd.merge(d1_sum, d2_sum, on=["invoice_no", "sku"], how="outer", suffixes=("_1", "_2"))

# C4 - Beri label berdasarkan keberadaan data dulu, baru bandingkan nilai
def cek_label(r):
    ada_1 = pd.notna(r["net_amount_1"])
    ada_2 = pd.notna(r["net_amount_2"])
    if ada_1 and not ada_2:
        return "MISSING_IN_DMS_NEW"
    if ada_2 and not ada_1:
        return "MISSING_IN_DMS1"
    if r["net_amount_1"] == r["net_amount_2"]:
        return "MATCH"
    return "AMOUNT_DIFF"

df["label"] = df.apply(cek_label, axis=1)

# Hitung selisih (DMS New - DMS 1), kosong dianggap 0
n1 = df["net_amount_1"].fillna(0)
n2 = df["net_amount_2"].fillna(0)
df["selisih"] = n2 - n1
df["abs_selisih"] = df["selisih"].abs()

# C5 - Ringkasan 4 label
urutan = ["MATCH", "AMOUNT_DIFF", "MISSING_IN_DMS_NEW", "MISSING_IN_DMS1"]
rekap = df.groupby("label")[["selisih", "abs_selisih"]].agg(
    jumlah=("selisih", "count"),
    total_selisih=("selisih", "sum"),
    total_abs=("abs_selisih", "sum"),
).reindex(urutan, fill_value=0)

print(rekap.reset_index().to_string(index=False))