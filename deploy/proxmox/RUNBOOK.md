# Runbook Proxmox: `budijuarto.com`

Runbook ini mengasumsikan:
- target deploy adalah `budijuarto.com`
- single-site ERPNext
- source migrasi berasal dari stack lokal Anda saat ini
- image awal tetap `frappe/erpnext:develop` supaya restore paling aman

Kalau server production berada di balik double NAT / CGNAT dan port `80/443` sulit dibuka,
pakai jalur alternatif di `deploy/proxmox/RUNBOOK-CLOUDFLARE-TUNNEL.md`.

## File yang Sudah Siap

- env production: `deploy/proxmox/.env.production`
- compose production: `deploy/proxmox/docker-compose.prod.yml`
- reverse proxy: `deploy/proxmox/Caddyfile`
- bootstrap Ubuntu: `deploy/proxmox/scripts/bootstrap-ubuntu-docker.sh`
- backup server: `deploy/proxmox/scripts/backup-site.sh`
- restore server: `deploy/proxmox/scripts/restore-site.sh`
- export backup lokal Windows: `deploy/proxmox/scripts/export-local-backup.ps1`
- upload helper Windows: `deploy/proxmox/scripts/push-to-proxmox.ps1`

## Nilai yang Sudah Saya Isi

- domain: `budijuarto.com`
- site name: `budijuarto.com`
- timezone: `Asia/Jakarta`
- email sertifikat sementara: `admin@budijuarto.com`

Kalau email ACME final berbeda, edit baris `LETSENCRYPT_EMAIL` di `.env.production` sebelum go-live.

## Step 1: Siapkan DNS

Di provider DNS:
- buat `A record` `budijuarto.com` ke IP publik VM
- jika nanti pakai `www`, buat juga `A record` atau redirect terpisah

Validasi dari laptop:

```powershell
nslookup budijuarto.com
```

## Step 2: Buat VM di Proxmox

Rekomendasi:
- 8 vCPU
- 16 GB RAM
- 200 GB SSD
- Ubuntu 24.04 LTS
- bridge network ke internet publik

Setelah VM jadi:
- login via SSH sebagai user sudo
- snapshot VM dengan nama misalnya `fresh-os`

## Step 3: Bootstrap Ubuntu

Copy repo ini ke server, atau minimal folder `deploy/proxmox`.

Lalu di VM:

```bash
chmod +x deploy/proxmox/scripts/bootstrap-ubuntu-docker.sh
sudo deploy/proxmox/scripts/bootstrap-ubuntu-docker.sh
```

Setelah selesai:
- logout lalu login lagi jika ingin pakai grup docker tanpa `sudo`

Validasi:

```bash
docker --version
docker compose version
sudo ufw status
```

## Step 4: Taruh Project di Server

Contoh lokasi:

```bash
sudo mkdir -p /opt/erpnext
sudo chown -R $USER:$USER /opt/erpnext
```

Upload/copy workspace ke sana sampai struktur ini ada:

```text
/opt/erpnext/deploy/proxmox
```

Masuk ke folder:

```bash
cd /opt/erpnext
```

Kalau ingin upload langsung dari Windows lokal, helper yang sudah saya siapkan:

```powershell
powershell -ExecutionPolicy Bypass -File deploy/proxmox/scripts/push-to-proxmox.ps1 -HostName YOUR_SERVER_IP -UserName YOUR_SSH_USER
```

Kalau pakai private key:

```powershell
powershell -ExecutionPolicy Bypass -File deploy/proxmox/scripts/push-to-proxmox.ps1 -HostName YOUR_SERVER_IP -UserName YOUR_SSH_USER -KeyFile C:\Users\Lenovo\.ssh\id_ed25519
```

Script ini akan:
- membuat folder `/opt/erpnext/deploy` dan `/opt/erpnext/backups`
- upload folder `deploy/proxmox`
- upload backup archive terbaru dari `deploy/proxmox/exports`

## Step 5: Cek Env Production

File yang sudah saya siapkan:
- [`.env.production`](d:/erpnext/deploy/proxmox/.env.production)

Yang perlu Anda review sebelum start:
- `LETSENCRYPT_EMAIL`
- `DB_ROOT_PASSWORD`
- `ADMIN_PASSWORD`

Lihat isi:

```bash
cat deploy/proxmox/.env.production
```

## Step 6: Start Stack Pertama Kali

Jalankan:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml pull
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml up -d
```

Monitor:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml ps
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml logs --tail 100 caddy
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml logs --tail 100 create-site
```

Kondisi yang diharapkan:
- `create-site` selesai `Exited (0)`
- service lain `Up`

## Step 7: Siapkan Backup Dari Mesin Lokal Saat Ini

Di Windows lokal Anda, backup archive sudah bisa dibuat dengan:

```powershell
powershell -ExecutionPolicy Bypass -File deploy/proxmox/scripts/export-local-backup.ps1 -SiteName frontend
```

Saat ini saya juga sudah membuat satu archive lokal di:
- [`frontend-export-20260316-142135.tar.gz`](d:/erpnext/deploy/proxmox/exports/frontend-export-20260316-142135.tar.gz)

Upload file itu ke VM, misalnya ke:

```bash
/opt/erpnext/backups/frontend-export-20260316-142135.tar.gz
```

Kalau pakai `push-to-proxmox.ps1`, langkah upload backup ini sudah ikut dikerjakan otomatis.

## Step 8: Restore Backup ke Site Production

Di VM:

```bash
chmod +x deploy/proxmox/scripts/restore-site.sh
deploy/proxmox/scripts/restore-site.sh /opt/erpnext/backups/frontend-export-20260316-142135.tar.gz
```

Script ini akan:
- stop service non-esensial sementara
- copy file backup ke container backend
- restore database + public files + private files
- jalankan `migrate`
- start lagi `frontend`, `websocket`, `scheduler`, `queue-short`, `queue-long`

## Step 9: Verifikasi Setelah Restore

Cek health:

```bash
curl -I https://budijuarto.com
curl https://budijuarto.com/api/method/ping
```

Masuk ke UI:
- URL: `https://budijuarto.com/app`
- user: `Administrator`
- password: lihat `ADMIN_PASSWORD` di `.env.production`

Cek minimal:
- login berhasil
- workspace `Sales Karyawan` bisa dibuka
- data supplier/customer/item ada
- scheduler hidup

## Step 10: Snapshot Aman Setelah Berhasil

Begitu aplikasi sehat:
- buat snapshot Proxmox baru, misalnya `post-restore-ok`

## Step 11: Backup Harian

Di VM:

```bash
chmod +x deploy/proxmox/scripts/backup-site.sh
deploy/proxmox/scripts/backup-site.sh
```

Output backup akan masuk ke:

```text
deploy/proxmox/backups/
```

Saran:
- jalankan harian via cron
- sinkronkan hasil backup ke storage lain atau bucket object storage

## Troubleshooting Cepat

Contoh perintah SSH dari Windows:

```powershell
ssh YOUR_SSH_USER@YOUR_SERVER_IP
```

Kalau pakai port non-standar:

```powershell
ssh -p 2222 YOUR_SSH_USER@YOUR_SERVER_IP
```

Lihat status:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml ps
```

Lihat log frontend:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml logs --tail 200 frontend
```

Lihat log backend:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml logs --tail 200 backend
```

Lihat log Caddy:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml logs --tail 200 caddy
```

## Setelah Ini

Kalau deploy pertama sudah naik, langkah berikut yang paling masuk akal:
- pin image ke versi stabil yang diuji
- aktifkan monitoring
- tambah email relay SMTP production
- tambah offsite backup
- pindahkan dari root domain ke `erp.budijuarto.com` jika ternyata root domain ingin dipakai website company
