# Paket Dummy Data Import ERP Alat Kesehatan

## Isi Paket

- `01_item_group.csv`
- `02_supplier_group.csv`
- `03_customer_group.csv`
- `04_territory.csv`
- `05_price_list.csv`
- `06_supplier.csv`
- `07_customer.csv`
- `08_cost_center.csv`
- `09_warehouse.csv`
- `10_item.csv`
- `11_item_price.csv`
- `module-mapping-divisi.md`
- `customization-blueprint.md`

## Tujuan

Paket ini dipakai untuk:

1. demo/UAT ERPNext untuk distributor alat kesehatan
2. bahan import master data awal
3. acuan desain custom field dan workflow

## Asumsi Penting

1. Company dibuat dulu secara manual di ERPNext:
   - `Company`: `PT Budi Medika Nusantara`
   - `Abbr`: `BMN`

2. Setelah Company dibuat, ERPNext biasanya membentuk root bawaan:
   - Cost Center root: `PT Budi Medika Nusantara - BMN`
   - Warehouse root: `All Warehouses - BMN`

3. Jika nama company atau abbr Anda beda, ganti nilai berikut di CSV:
   - kolom `company`
   - `parent_cost_center`
   - `parent_warehouse`

## Urutan Import yang Disarankan

1. `01_item_group.csv`
2. `02_supplier_group.csv`
3. `03_customer_group.csv`
4. `04_territory.csv`
5. `05_price_list.csv`
6. `06_supplier.csv`
7. `07_customer.csv`
8. `08_cost_center.csv`
9. `09_warehouse.csv`
10. `10_item.csv`
11. `11_item_price.csv`

## Catatan

- Untuk transaksi pembelian/penjualan contoh, lihat file:
  - `../alat-kesehatan-dummy-data.md`
- Paket ini fokus pada master data inti. Transaksi seperti PO, SO, Delivery Note, Purchase Receipt, Sales Invoice lebih aman dibuat lewat UI saat demo.
- Untuk kebutuhan Indonesia seperti e-Faktur, e-Bupot, NPWP validasi, dan dokumen regulasi alkes, lihat `customization-blueprint.md`.
