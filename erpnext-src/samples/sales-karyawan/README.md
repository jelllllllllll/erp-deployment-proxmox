# Sales Karyawan

Setup ini menambahkan modul ringan `Sales Karyawan` ke site ERPNext lokal.

Yang dibuat:
- master `Employee` dan `Sales Person` untuk tim sales
- target tahunan per `Sales Person`
- `Monthly Distribution` untuk pembagian target
- dummy `Sales Order` untuk simulasi performa
- report `Sales Karyawan Performance`
- dashboard chart `Top Sales Karyawan`
- number card KPI
- workspace `Sales Karyawan`
- desktop icon dan workspace sidebar

Dasar perhitungan:
- ranking performa memakai `Sales Team` pada `Sales Order`
- nilai penjualan dihitung dari `base_rounded_total * allocated_percentage / 100`
- target diambil dari child table `targets` pada `Sales Person`
- leaderboard bisa difilter per periode dan `Territory`

Akses setelah setup:
- workspace: `/app/sales-karyawan`
- report: `Sales Karyawan Performance`
- report target bawaan: `Sales Person Target Variance Based On Item Group`

File eksekusi:
- `samples/sales-karyawan/apply_sales_karyawan_customization.py`
