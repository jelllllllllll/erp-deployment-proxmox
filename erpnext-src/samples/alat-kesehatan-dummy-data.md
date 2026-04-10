# Dummy Data ERP Alat Kesehatan

## Profil Perusahaan

- Company: PT Budi Medika Nusantara
- Industry: Distributor alat kesehatan
- Currency: IDR
- Fiscal Year: 2026

## Struktur Divisi

| Divisi | Cost Center | Catatan |
| --- | --- | --- |
| Pembelian | PEMBELIAN - BMN | Pengadaan barang dagang |
| Penjualan | PENJUALAN - BMN | Sales B2B rumah sakit dan klinik |
| Gudang | GUDANG - BMN | Penerimaan, transfer, picking, retur |
| Legal & GA | LEGAL-GA - BMN | Aset kantor, kontrak vendor, operasional umum |
| Finance & Accounting / Tax | FIN-ACC-TAX - BMN | GL, AP, AR, pajak, closing |

## Gudang

| Warehouse | Jenis | Fungsi |
| --- | --- | --- |
| Gudang Pusat - BMN | Stores | Stok utama siap jual |
| Gudang QC - BMN | Stores | Barang baru datang, menunggu QC |
| Gudang Retur - BMN | Stores | Barang rusak/retur |
| Showroom - BMN | Stores | Demo unit |

## Supplier

| Supplier ID | Nama Supplier | Kota | Kategori |
| --- | --- | --- | --- |
| SUP-001 | PT Sinar Diagnostik | Jakarta | Importir alat diagnostik |
| SUP-002 | PT Medis Prima Consumable | Bandung | Consumable medis |
| SUP-003 | PT Sarana Lab Nusantara | Surabaya | Peralatan laboratorium |

## Customer

| Customer ID | Nama Customer | Kota | Tipe |
| --- | --- | --- | --- |
| CUST-001 | RS Sehat Sentosa | Jakarta | Rumah Sakit |
| CUST-002 | Klinik Budi Husada | Bekasi | Klinik |
| CUST-003 | Laboratorium CekLab | Tangerang | Lab |

## Item Master

| Item Code | Nama Item | Item Group | Stock | Batch | Serial | Expiry | Harga Jual |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ALKES-TERM-001 | Thermometer Infrared | Alat Diagnostik | Ya | Tidak | Ya | Tidak | 850000 |
| ALKES-TENS-001 | Tensimeter Digital | Alat Diagnostik | Ya | Tidak | Ya | Tidak | 475000 |
| ALKES-SYR-001 | Syringe 5 ml | Consumable | Ya | Ya | Tidak | Ya | 1800 |
| ALKES-MASK-001 | Masker Bedah Box 50 pcs | Consumable | Ya | Ya | Tidak | Ya | 28000 |
| ALKES-NEB-001 | Nebulizer Portable | Terapi | Ya | Tidak | Ya | Tidak | 1250000 |
| ALKES-GEL-001 | USG Gel 5 Liter | Consumable | Ya | Ya | Tidak | Ya | 145000 |

## Harga Beli

| Item Code | Supplier | UOM | Harga Beli |
| --- | --- | --- | --- |
| ALKES-TERM-001 | PT Sinar Diagnostik | Unit | 620000 |
| ALKES-TENS-001 | PT Sinar Diagnostik | Unit | 340000 |
| ALKES-SYR-001 | PT Medis Prima Consumable | Pcs | 950 |
| ALKES-MASK-001 | PT Medis Prima Consumable | Box | 18000 |
| ALKES-NEB-001 | PT Sinar Diagnostik | Unit | 890000 |
| ALKES-GEL-001 | PT Sarana Lab Nusantara | Jerigen | 92000 |

## Contoh Purchase Order

| PO No | Tanggal | Supplier | Item | Qty | Rate | Subtotal |
| --- | --- | --- | --- | --- | --- | --- |
| PO-2026-0001 | 2026-03-01 | PT Medis Prima Consumable | ALKES-SYR-001 | 10000 | 950 | 9500000 |
| PO-2026-0001 | 2026-03-01 | PT Medis Prima Consumable | ALKES-MASK-001 | 500 | 18000 | 9000000 |
| PO-2026-0002 | 2026-03-02 | PT Sinar Diagnostik | ALKES-TERM-001 | 50 | 620000 | 31000000 |
| PO-2026-0002 | 2026-03-02 | PT Sinar Diagnostik | ALKES-NEB-001 | 20 | 890000 | 17800000 |

## Contoh Batch dan Serial

| Item | Batch/Serial | Qty | Expiry | Warehouse |
| --- | --- | --- | --- | --- |
| ALKES-SYR-001 | BATCH-SYR-260301 | 10000 | 2028-02-28 | Gudang QC - BMN |
| ALKES-MASK-001 | BATCH-MSK-260301 | 500 | 2027-12-31 | Gudang QC - BMN |
| ALKES-TERM-001 | SN-TERM-260301-001 s/d 050 | 50 | - | Gudang QC - BMN |
| ALKES-NEB-001 | SN-NEB-260302-001 s/d 020 | 20 | - | Gudang QC - BMN |

## Contoh Sales Order

| SO No | Tanggal | Customer | Item | Qty | Rate | Subtotal |
| --- | --- | --- | --- | --- | --- | --- |
| SO-2026-0001 | 2026-03-05 | RS Sehat Sentosa | ALKES-SYR-001 | 3000 | 1800 | 5400000 |
| SO-2026-0001 | 2026-03-05 | RS Sehat Sentosa | ALKES-MASK-001 | 200 | 28000 | 5600000 |
| SO-2026-0002 | 2026-03-06 | Klinik Budi Husada | ALKES-TERM-001 | 10 | 850000 | 8500000 |
| SO-2026-0002 | 2026-03-06 | Klinik Budi Husada | ALKES-NEB-001 | 4 | 1250000 | 5000000 |

## Contoh Pajak

| Template | Jenis | Rate |
| --- | --- | --- |
| PPN Keluaran 11% | Sales Tax | 11% |
| PPN Masukan 11% | Purchase Tax | 11% |

## Contoh Asset Legal & GA

| Asset ID | Nama Asset | Divisi | Nilai Perolehan | Lokasi |
| --- | --- | --- | --- | --- |
| AST-001 | Laptop Legal Lenovo ThinkPad | Legal & GA | 18500000 | Kantor Pusat |
| AST-002 | Printer Finance Epson L6490 | Finance & Accounting / Tax | 7200000 | Kantor Pusat |
| AST-003 | Rak Gudang Heavy Duty | Gudang | 12500000 | Gudang Pusat |

## Contoh Beban Operasional

| Tanggal | Divisi | Jenis Beban | Nominal |
| --- | --- | --- | --- |
| 2026-03-03 | Legal & GA | ATK dan materai | 850000 |
| 2026-03-04 | Gudang | Ongkos kirim antar gudang | 1250000 |
| 2026-03-07 | Finance & Accounting / Tax | Jasa konsultan pajak | 3500000 |

## Skenario UAT Sederhana

1. Buat supplier, customer, item, warehouse, dan cost center.
2. Input PO lalu submit Purchase Receipt ke Gudang QC.
3. Lakukan Quality Inspection lalu transfer ke Gudang Pusat.
4. Buat SO, Delivery Note, dan Sales Invoice.
5. Posting pembayaran customer dan supplier.
6. Lihat laporan per divisi via Cost Center / Accounting Dimension.
