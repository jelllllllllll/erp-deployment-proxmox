# Mapping Modul ERPNext per Divisi Budi

## 1. Pembelian

Modul utama:

- Supplier
- Supplier Quotation / RFQ
- Purchase Order
- Purchase Receipt
- Purchase Invoice
- Payment Entry

Kebutuhan alat kesehatan:

- vendor principal/importir
- kontrol harga beli per supplier
- QC barang masuk
- batch/expiry untuk consumable
- serial number untuk unit alat

## 2. Penjualan

Modul utama:

- Customer
- Quotation
- Sales Order
- Delivery Note
- Sales Invoice
- Payment Entry
- Pricing Rule / Price List

Kebutuhan alat kesehatan:

- harga berbeda per rumah sakit/klinik/distributor
- tender / penawaran proyek
- serial number per unit alat
- retur pelanggan

## 3. Gudang

Modul utama:

- Warehouse
- Item
- Batch
- Serial No
- Stock Entry
- Pick List
- Quality Inspection
- Stock Reconciliation

Kebutuhan alat kesehatan:

- gudang QC
- gudang retur
- expiry management
- FEFO/FIFO operasional
- pelacakan serial / batch sampai customer

## 4. Legal & GA

Sudah cukup untuk:

- Asset
- Maintenance
- Expense Claim
- Project / Task

Biasanya perlu custom untuk:

- register kontrak vendor/customer
- register dokumen legal
- izin edar / sertifikat
- approval dokumen legal

## 5. Finance & Accounting / Tax

Modul utama:

- Chart of Accounts
- Cost Center
- Accounting Dimension
- Journal Entry
- Purchase Invoice / Sales Invoice
- Payment Entry
- Bank Reconciliation
- Budget
- Tax Category / Tax Rule / Tax Template
- Tax Withholding

Untuk administrasi keuangan per bagian:

- pakai `Cost Center` per divisi
- kalau perlu lebih detail, tambah `Accounting Dimension` seperti `Divisi`, `Cabang`, `Brand`, `Principal`

## Rekomendasi Struktur 1 ERP Budi

Gunakan satu ERP dan pisahkan kontrol per divisi lewat:

- role & permission
- cost center
- warehouse
- accounting dimension
- approval workflow

Ini lebih baik daripada membuat ERP terpisah per divisi, karena:

- stok tetap terpusat
- AR/AP dan cashflow tetap konsolidasi
- laporan P&L per divisi masih bisa dipisah
