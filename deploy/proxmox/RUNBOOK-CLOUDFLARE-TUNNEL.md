# Runbook Cloudflare Tunnel: `budijuarto.com`

Runbook ini dipakai kalau server ERPNext ada di balik double NAT, CGNAT, atau modem ISP yang susah dibuka port `80/443`.

Untuk kondisi Anda sekarang, ini adalah jalur yang paling masuk akal.

## Yang Sudah Disiapkan

- compose tunnel: `deploy/proxmox/docker-compose.tunnel.yml`
- env production: `deploy/proxmox/.env.production`
- env template: `deploy/proxmox/.env.production.example`

Mode ini:
- tidak memakai `caddy`
- tidak butuh port publik `80/443`
- memakai `cloudflared` dari dalam Docker network yang sama
- mengarah ke ERPNext `frontend:8080`

## Konsep Singkat

Alur baru:

```text
Browser -> Cloudflare edge -> Cloudflare Tunnel -> cloudflared -> frontend:8080 -> backend:8000
```

Artinya:
- TLS publik ditangani Cloudflare
- server Anda cukup membuka koneksi keluar ke Cloudflare
- masalah port forward modem/router bisa dilewati

## Step 1: Buat Tunnel di Cloudflare

Di dashboard Cloudflare, buka salah satu jalur ini:
- `Zero Trust -> Networks -> Tunnels`
- atau `Networking -> Tunnels`

Lalu:
1. `Create a tunnel`
2. pilih `Cloudflared`
3. beri nama misalnya `erpnext-prod`
4. pilih environment `Docker`
5. salin `token` tunnel yang diberikan Cloudflare

Jangan jalankan command Docker dari Cloudflare dulu. Kita akan pakai compose yang sudah ada di repo ini.

## Step 2: Tambahkan Public Hostname

Masih di tunnel yang sama, tambah `Public Hostname`:

- `Subdomain`: kosong
- `Domain`: `budijuarto.com`
- `Path`: kosong
- `Type`: `HTTP`
- `URL`: `frontend:8080`

Catatan:
- `frontend:8080` ini sengaja memakai nama service Docker internal
- kalau `budijuarto.com` masih punya record `A` lama dari percobaan NAT sebelumnya, hapus dulu agar hostname tunnel bisa dipakai

## Step 3: Isi Token ke Env Production

Di VM, edit:

```bash
cd /home/budi/erpnext/proxmox
nano .env.production
```

Isi:

```bash
CLOUDFLARE_TUNNEL_TOKEN=PASTE_TOKEN_DARI_CLOUDFLARE
```

Biarkan variabel lain tetap seperti sekarang.

## Step 4: Ganti Stack dari Caddy ke Tunnel

Turunkan stack lama berbasis `caddy`:

```bash
cd /home/budi/erpnext/proxmox
docker compose --env-file .env.production -f docker-compose.prod.yml down
```

Naikkan stack tunnel:

```bash
docker compose --env-file .env.production -f docker-compose.tunnel.yml up -d
```

Cek status:

```bash
docker compose --env-file .env.production -f docker-compose.tunnel.yml ps
docker compose --env-file .env.production -f docker-compose.tunnel.yml logs --tail 200 cloudflared
```

Kondisi yang diharapkan:
- `cloudflared` status `Up`
- log menunjukkan tunnel connected/registered

## Step 5: Validasi

Dari laptop atau HP:

```bash
https://budijuarto.com/api/method/ping
```

Yang diharapkan:

```json
{"message":"pong"}
```

Lalu cek UI:
- `https://budijuarto.com/app`

## Step 6: Rapikan DNS Lama

Kalau tunnel sudah sehat:
- hapus record `A` root lama yang diarahkan ke `182.253.124.166` jika masih ada
- pastikan hostname `budijuarto.com` sekarang dikelola route tunnel Cloudflare

## Step 7: Aktifkan Scheduler Lagi

Saat restore sebelumnya, scheduler masih disabled.

Setelah site bisa diakses:

```bash
cd /home/budi/erpnext/proxmox
docker compose --env-file .env.production -f docker-compose.tunnel.yml exec -T backend bash -lc "bench --site budijuarto.com enable-scheduler"
```

## Step 8: Reapply Custom `Sales Karyawan`

Saat restore sebelumnya, migrate menghapus workspace custom `Sales Karyawan`.

Jadi setelah web production sehat, kita masih perlu apply ulang custom tersebut ke server production.

Cara paling cepat:

1. Upload script setup dari repo lokal ke VM:

```powershell
scp D:\erpnext\erpnext-src\samples\sales-karyawan\apply_sales_karyawan_customization.py budi@192.168.0.167:/home/budi/erpnext/
scp D:\erpnext\deploy\proxmox\scripts\reapply-sales-karyawan.sh budi@192.168.0.167:/home/budi/erpnext/proxmox/scripts/
```

2. Jalankan di VM:

```bash
cd /home/budi/erpnext/proxmox
chmod +x scripts/reapply-sales-karyawan.sh
./scripts/reapply-sales-karyawan.sh budijuarto.com /home/budi/erpnext/apply_sales_karyawan_customization.py
```

## Operasional Harian

Start:

```bash
docker compose --env-file .env.production -f docker-compose.tunnel.yml up -d
```

Stop:

```bash
docker compose --env-file .env.production -f docker-compose.tunnel.yml down
```

Lihat log tunnel:

```bash
docker compose --env-file .env.production -f docker-compose.tunnel.yml logs -f cloudflared
```

## Troubleshooting Cepat

Kalau `cloudflared` gagal start:
- cek apakah `CLOUDFLARE_TUNNEL_TOKEN` sudah terisi
- pastikan token bukan command penuh, tapi hanya nilai token-nya

Kalau tunnel `Up` tapi domain belum jalan:
- cek `Public Hostname` di dashboard tunnel mengarah ke `frontend:8080`
- cek tidak ada record DNS lama yang bentrok

Kalau login ERP berhasil tapi job tidak jalan:
- aktifkan scheduler dengan command di atas

## Referensi Resmi

- Cloudflare Tunnel with Docker: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/deployment-guides/docker/
- Create and run a tunnel from the dashboard: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/get-started/create-remote-tunnel/
- Route traffic via public hostname: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/routing-to-tunnel/dns/
