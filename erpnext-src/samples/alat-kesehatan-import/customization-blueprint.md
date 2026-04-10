# Blueprint Customization Alat Kesehatan + Pajak Indonesia

## A. Custom Field yang Disarankan

### 1. Doctype: Item

| Fieldname | Label | Type | Tujuan |
| --- | --- | --- | --- |
| `kode_izin_edar` | Kode Izin Edar Kemenkes | Data | Nomor izin edar alat kesehatan |
| `principal_name` | Principal | Data | Pemilik merek / principal |
| `device_class` | Kelas Alkes | Select | Kelas A/B/C/D |
| `requires_calibration` | Wajib Kalibrasi | Check | Untuk alat tertentu |
| `calibration_interval_days` | Interval Kalibrasi | Int | Reminder kalibrasi |
| `requires_cold_chain` | Cold Chain | Check | Produk sensitif suhu |
| `min_storage_temp` | Suhu Min | Float | Kontrol suhu penyimpanan |
| `max_storage_temp` | Suhu Max | Float | Kontrol suhu penyimpanan |
| `is_sterile` | Sterile | Check | Penandaan produk steril |
| `regulatory_notes` | Catatan Regulasi | Small Text | Catatan audit/regulator |

### 2. Doctype: Supplier

| Fieldname | Label | Type | Tujuan |
| --- | --- | --- | --- |
| `npwp_supplier` | NPWP Supplier | Data | Data pajak vendor |
| `nib_number` | NIB | Data | Identitas badan usaha |
| `alkes_license_no` | Izin Penyalur Alkes | Data | Legal compliance vendor |
| `regulatory_pic` | PIC Regulatory | Data | Kontak regulatory |

### 3. Doctype: Customer

| Fieldname | Label | Type | Tujuan |
| --- | --- | --- | --- |
| `npwp_customer` | NPWP Customer | Data | Data pajak customer |
| `facility_type` | Jenis Faskes | Select | RS / Klinik / Lab / Distributor |
| `satusehat_org_id` | SATUSEHAT Org ID | Data | Opsional jika dibutuhkan |
| `requires_original_po` | Wajib PO Asli | Check | Kontrol dokumen |

### 4. Doctype: Batch

| Fieldname | Label | Type | Tujuan |
| --- | --- | --- | --- |
| `manufacturer_batch_no` | Batch Vendor | Data | Nomor batch asli vendor |
| `coa_document_no` | Dokumen COA | Data | Referensi certificate of analysis |

## B. Custom Doctype yang Disarankan

### 1. Regulatory Document

Tujuan:

- simpan izin edar
- sertifikat produk
- surat penunjukan distributor
- masa berlaku dokumen

Kolom utama:

- item
- supplier
- document_type
- document_number
- valid_from
- valid_upto
- attachment

### 2. Contract Register

Tujuan:

- kontrak customer / vendor
- masa berlaku
- PIC internal
- nilai kontrak

Kolom utama:

- party_type
- party
- contract_number
- start_date
- end_date
- contract_value
- attachment

## C. Workflow yang Disarankan

### Barang Masuk

1. Purchase Order
2. Purchase Receipt masuk ke `Gudang QC`
3. Quality Inspection
4. Jika lolos, transfer ke `Gudang Pusat`
5. Jika gagal, pindah ke `Gudang Retur`

### Penjualan Unit Alat

1. Sales Order
2. Picking serial number
3. Delivery Note
4. Sales Invoice
5. Warranty / maintenance tracking

## D. Pajak Indonesia

Secara standar ERPNext sudah punya:

- sales tax template
- purchase tax template
- tax category
- tax withholding

Yang biasanya tetap perlu custom/localization:

- e-Faktur
- e-Bupot
- format NPWP/NIK
- mapping PPN/PPH sesuai kebijakan internal
- export file pajak ke format DJP

## E. Rekomendasi Teknis

Mulai dari standar ERPNext dulu untuk:

- buying
- selling
- stock
- accounting
- assets

Lalu tambah custom bertahap untuk:

1. regulasi alat kesehatan
2. legal document register
3. pajak Indonesia
4. approval workflow tender/kontrak
