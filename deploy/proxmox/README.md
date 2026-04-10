# Proxmox Deployment Scaffold

Folder ini adalah kerangka deploy ERPNext ke Proxmox untuk domain `budijuarto.com`.

Rekomendasi singkat:
- Pakai VM Ubuntu LTS di Proxmox, bukan LXC, supaya Docker lebih minim kejutan.
- Untuk migrasi pertama dari environment lokal Anda yang sekarang, pakai image yang sama dulu dengan source saat ini agar restore lebih aman.
- Jika `budijuarto.com` sudah dipakai website publik, lebih aman pindah ke `erp.budijuarto.com`.

Isi folder:
- `docker-compose.prod.yml`: stack production ERPNext + Caddy reverse proxy
- `docker-compose.tunnel.yml`: stack production ERPNext + Cloudflare Tunnel
- `.env.production.example`: template environment production
- `.env.production`: env production yang sudah diisi untuk `budijuarto.com`
- `Caddyfile`: reverse proxy + HTTPS otomatis
- `RUNBOOK-CLOUDFLARE-TUNNEL.md`: jalur deploy tanpa buka port publik
- `scripts/bootstrap-ubuntu-docker.sh`: bootstrap Ubuntu VM agar siap Docker
- `scripts/export-local-backup.ps1`: backup archive dari stack lokal Windows yang sekarang
- `scripts/push-to-proxmox.ps1`: upload folder deploy dan backup ke VM Proxmox
- `scripts/backup-site.sh`: backup site dari server Linux target
- `scripts/restore-site.sh`: restore backup ke server Linux target

## Arsitektur

Komponen:
- `caddy`: terminasi HTTPS untuk domain
- `frontend`: nginx bawaan image ERPNext
- `backend`: frappe gunicorn
- `websocket`
- `scheduler`
- `queue-short`
- `queue-long`
- `db`
- `redis-cache`
- `redis-queue`

Alur:
- Internet -> `caddy` -> `frontend:8080` -> `backend:8000`

Alternatif saat ada double NAT / CGNAT:
- Cloudflare edge -> `cloudflared` -> `frontend:8080`

## Keputusan Penting Sebelum Deploy

1. Pilih strategi image.

Pilihan aman untuk migrasi pertama:
- pakai image yang sama seperti lokal sekarang, yaitu `frappe/erpnext:develop`

Pilihan lebih rapi untuk go-live jangka panjang:
- pin ke versi stabil yang sudah diuji di staging

Catatan:
- saat ini custom workspace, report, number card, dan data Anda hidup di database/site lokal
- jadi deploy production harus memakai salah satu dari dua jalur:
- restore backup site lokal
- atau deploy kosong lalu replay script setup/customization dan import data lagi

2. Tentukan domain final.

Pilihan:
- `budijuarto.com`
- `erp.budijuarto.com`

Jika root domain sudah dipakai landing page/website lain, jangan paksa ERP di root domain.

## Spesifikasi VM Proxmox

Minimal UAT:
- 4 vCPU
- 8 GB RAM
- 120 GB SSD

Minimal production kecil-menengah:
- 8 vCPU
- 16 GB RAM
- 200 GB SSD

OS:
- Ubuntu 24.04 LTS atau 22.04 LTS

Storage:
- pisahkan storage backup dari disk utama jika bisa

## Checklist Infrastruktur

Siapkan:
- A record domain ke IP publik VM
- port `80/tcp`, `443/tcp`, `22/tcp`
- snapshot Proxmox sebelum restore pertama
- kebijakan backup harian
- email aktif untuk Let's Encrypt

Kalau server berada di balik modem ISP / double NAT:
- pakai `Cloudflare Tunnel` dan ikuti `deploy/proxmox/RUNBOOK-CLOUDFLARE-TUNNEL.md`
- jalur ini tidak perlu port publik `80/443`

## File yang Harus Anda Isi

1. Copy environment:

```bash
cp deploy/proxmox/.env.production.example deploy/proxmox/.env.production
```

2. Edit file berikut:

- `deploy/proxmox/.env.production`

Wajib diisi:
- `DB_ROOT_PASSWORD`
- `ADMIN_PASSWORD`
- `SITE_NAME`
- `ERP_SITE_DOMAIN`
- `LETSENCRYPT_EMAIL`

## Deploy Awal di VM

Contoh root project di VM:

```bash
/opt/erpnext
```

Langkah:

```bash
cd /opt/erpnext
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml pull
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml up -d
```

Yang akan terjadi:
- container utama naik
- `configurator` akan menulis config bench
- `create-site` akan membuat site baru sesuai `SITE_NAME`
- `caddy` akan meminta sertifikat HTTPS

## Migrasi Dari Site Lokal yang Sekarang

Jalur yang paling cocok untuk kondisi Anda saat ini:
- buat backup dari site lokal `frontend`
- upload archive backup ke VM
- jalankan `scripts/restore-site.sh`

Isi backup yang harus ikut:
- database
- public files
- private files
- site config backup

Contoh membuat backup dari stack lokal yang sekarang:

```powershell
powershell -ExecutionPolicy Bypass -File deploy/proxmox/scripts/export-local-backup.ps1 -SiteName frontend
```

Output default akan masuk ke folder `deploy/proxmox/exports`.

Lalu pindahkan archive hasil export ke server Proxmox.

Restore di VM:

```bash
chmod +x deploy/proxmox/scripts/restore-site.sh
deploy/proxmox/scripts/restore-site.sh /path/to/frontend-export.tar.gz
```

## Validasi Setelah Restore

Cek:
- login `Administrator`
- `Sales Karyawan` workspace terbuka
- site menjawab `https://YOUR_DOMAIN/api/method/ping`
- file upload jalan
- scheduler aktif

Command cek cepat:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml ps
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml logs --tail 100 frontend
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml logs --tail 100 backend
```

## Operasional Harian

Start:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml up -d
```

Stop:

```bash
docker compose --env-file deploy/proxmox/.env.production -f deploy/proxmox/docker-compose.prod.yml down
```

Backup:

```bash
chmod +x deploy/proxmox/scripts/backup-site.sh
deploy/proxmox/scripts/backup-site.sh
```

## Catatan Penting

- Scaffold ini cocok untuk single-site.
- Kalau nanti Anda ingin multi-site, attachment besar, atau email relay produksi, stack-nya perlu ditambah lagi.
- Kalau targetnya benar-benar go-live bisnis, saya sarankan buat satu staging VM dulu sebelum domain final diarahkan.
