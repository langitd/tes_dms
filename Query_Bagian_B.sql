-- B1: cari yang dobel
SELECT invoice_no, sku, qty, net_amount, status, COUNT(*) AS jml
FROM dmsnew_sales
GROUP BY invoice_no, sku, qty, net_amount, status
HAVING COUNT(*) > 1;

-- B2: yang ada di DMS 1 tapi belum POSTED di DMS New
SELECT d1.invoice_no, d1.sku, d1.invoice_date, d1.seller_id, d1.qty, d1.net_amount,
       cl.input_dmsnew, cl.catatan
FROM dms1_sales d1
LEFT JOIN compliance_log cl
  ON d1.seller_id = cl.seller_id AND cl.log_date = d1.invoice_date
WHERE NOT EXISTS (
  SELECT 1
  FROM dmsnew_sales d2
  WHERE d2.invoice_no = d1.invoice_no
    AND d2.sku = d1.sku
    AND d2.status = 'POSTED'
);

-- B3: qty sama tapi nominal beda (pakai GROUP BY biasa, tanpa DISTINCT)
SELECT d1.invoice_no, d1.sku, d1.qty,
       d1.net_amount AS nominal_dms1,
       d2.net_amount AS nominal_dmsnew,
       d2.net_amount - d1.net_amount AS selisih
FROM dms1_sales d1
JOIN dmsnew_sales d2
  ON d1.invoice_no = d2.invoice_no AND d1.sku = d2.sku
WHERE d2.status = 'POSTED'
  AND d1.qty = d2.qty
  AND d1.net_amount <> d2.net_amount
GROUP BY d1.invoice_no, d1.sku, d1.qty, d1.net_amount, d2.net_amount;

-- B4: perbaikan total per SKU tanggal 2026-11-03
SELECT sku, SUM(net_amount) AS total_amount
FROM dmsnew_sales
WHERE status = 'POSTED'
  AND invoice_date = DATE '2026-11-03'
GROUP BY sku;