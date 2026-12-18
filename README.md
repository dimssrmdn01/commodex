<div align="center">
  <img src="assets/banner.svg" alt="Commodex Banner" width="100%">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=26&pause=1000&color=FFD866&center=true&vCenter=true&width=700&lines=COMMODEX;Medallion+Data+Pipeline;Bronze+%E2%86%92+Silver+%E2%86%92+Gold;Python+%C2%B7+PostgreSQL+%C2%B7+dbt+%C2%B7+Streamlit" alt="Typing SVG" />
</div>

<div align="center">

[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit-0f172a?style=for-the-badge&logo=streamlit&logoColor=FFD866)](https://commodex-thomas.streamlit.app/)
[![dbt docs](https://img.shields.io/badge/dbt_docs-Lineage-0f172a?style=for-the-badge&logo=dbt&logoColor=FF694A)](https://dimssrmdn01.github.io/commodex/)
[![Pipeline](https://img.shields.io/github/actions/workflow/status/dimssrmdn01/commodex/pipeline.yml?style=for-the-badge&label=Pipeline&logo=githubactions&logoColor=2DD4BF&labelColor=0f172a)](https://github.com/dimssrmdn01/commodex/actions/workflows/pipeline.yml)
![Python](https://img.shields.io/badge/Python-3.11-0f172a?style=for-the-badge&logo=python&logoColor=2DD4BF)
![dbt](https://img.shields.io/badge/dbt-1.12-0f172a?style=for-the-badge&logo=dbt&logoColor=FF694A)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-0f172a?style=for-the-badge&logo=postgresql&logoColor=60A5FA)
![License](https://img.shields.io/badge/License-MIT-0f172a?style=for-the-badge&logoColor=2DD4BF)

</div>

## About The Project

**Commodex** adalah pipeline *end-to-end analytics engineering* yang menerapkan **Medallion Architecture** (Bronze → Silver → Gold). Data harga kripto diambil dari [CoinGecko API](https://www.coingecko.com/en/api) dan harga komoditas dari [API Ninjas](https://api-ninjas.com/), dibersihkan dan dimodelkan dengan dbt, divalidasi dengan data quality test, disimpan di PostgreSQL cloud (Neon), lalu ditampilkan lewat [dashboard Streamlit](https://commodex-thomas.streamlit.app/). Seluruh alurnya berjalan otomatis lewat GitHub Actions.

**Key highlights:**
- **Layered by design.** Bronze menyimpan data mentah apa adanya, Silver membersihkan dan mendeduplikasi, Gold menyajikan agregasi siap analisis.
- **Multi-source.** Dua sumber dengan skema berbeda (kripto dalam IDR dan USD, komoditas dalam USD dengan satuan per aset) dimodelkan di jalur paralel.
- **Tested, not assumed.** 17 tes dbt (`not_null`, `accepted_values`, `unique_combination_of_columns`) dijalankan di setiap eksekusi.
- **Documented.** Deskripsi model dan lineage graph dipublikasikan otomatis ke [dbt docs](https://dimssrmdn01.github.io/commodex/).
- **Persistent history.** Setiap run menambah snapshot baru ke Neon, sehingga histori harga terakumulasi dari waktu ke waktu.
- **Observable.** Tab Pipeline health di dashboard menampilkan jumlah baris per layer, duplikat yang dibuang, dan waktu ingestion terakhir (saat ini untuk data kripto).
- **Fail-fast CI.** Jika ingestion gagal, pipeline langsung berhenti dan workflow berstatus merah.
- **Secure by default.** Kredensial dan API key dibaca dari GitHub Secrets dan environment variable. Dashboard memakai user database read-only.
- **Reproducible.** Satu `docker compose up` untuk database lokal, versi dbt dikunci di `requirements.txt`.

**Aset yang dilacak:**
- **Kripto:** Bitcoin, Ethereum, Tether, Solana, BNB (harga IDR dan USD).
- **Komoditas:** emas, perak, minyak mentah, minyak Brent (harga USD, kontrak berjangka).

<div align="center">
  <a href="https://commodex-thomas.streamlit.app/">
    <img src="assets/dashboard.png" alt="Commodex dashboard" width="90%">
  </a>
</div>

## Architecture

````mermaid
flowchart TD
    A1[CoinGecko API] -->|Python + pandas| B1[(Bronze<br/>bronze_harga_pasar)]
    A2[API Ninjas] -->|Python + pandas| B2[(Bronze<br/>bronze_harga_komoditas)]
    B1 -->|dbt staging| C1[(Silver<br/>stg_harga_pasar)]
    B2 -->|dbt staging| C2[(Silver<br/>stg_harga_komoditas)]
    C1 -->|dbt mart| D1[(Gold<br/>fct_harga_harian)]
    C2 -->|dbt mart| D2[(Gold<br/>fct_harga_komoditas_harian)]
    D1 --> E[dbt tests]
    D2 --> E
    C1 --> H[Streamlit dashboard]
    C2 --> H
    D1 --> H
    D2 --> H
    F[GitHub Actions<br/>push · cron 6 jam · manual] -.->|orchestrates| A1
    F -.->|orchestrates| A2
    G[(Neon PostgreSQL)] --- B1
    G --- B2
    G --- C1
    G --- C2
    G --- D1
    G --- D2
````

## Data Layers

| Layer | Tipe | Objek | Deskripsi |
| :--- | :--- | :--- | :--- |
| Bronze | Table | `bronze_harga_pasar` | Snapshot mentah CoinGecko (append-only) + `ingested_at` |
| Bronze | Table | `bronze_harga_komoditas` | Snapshot mentah API Ninjas (append-only), termasuk `unit`, `category`, dan `volume` |
| Silver | View | `stg_harga_pasar` | Casting numerik, epoch → timestamp, deduplikasi per `asset_id` + `last_updated_timestamp` |
| Silver | View | `stg_harga_komoditas` | Casting numerik, epoch → timestamp, persentase perubahan 24 jam dihitung dari selisih harga, deduplikasi per `asset_id` + `last_updated_timestamp` |
| Gold | Table | `fct_harga_harian` | Per aset kripto per hari: rata-rata harga IDR/USD, perubahan 24 jam maksimum, jumlah datapoint |
| Gold | Table | `fct_harga_komoditas_harian` | Per komoditas per hari: rata-rata harga USD, satuan, perubahan 24 jam maksimum, jumlah datapoint |

Dokumentasi model dan lineage graph tersedia di **[dbt docs](https://dimssrmdn01.github.io/commodex/)**, dan diperbarui otomatis setiap ada perubahan di folder `dbt/`.

<div align="center">
  <a href="https://dimssrmdn01.github.io/commodex/">
    <img src="assets/lineage.png" alt="dbt lineage graph" width="85%">
  </a>
</div>

## Data Quality Tests

| Model | Kolom | Tes |
| :--- | :--- | :--- |
| `stg_harga_pasar` | `asset_id` | `not_null`, `accepted_values` |
| `stg_harga_pasar` | `last_updated_at` | `not_null` |
| `stg_harga_komoditas` | `asset_id` | `not_null`, `accepted_values` |
| `stg_harga_komoditas` | `price_usd`, `last_updated_at` | `not_null` |
| `stg_harga_komoditas` | `asset_id` + `last_updated_at` | `unique_combination_of_columns` |
| `fct_harga_harian` | `asset_id`, `date_key`, `avg_price_idr` | `not_null` |
| `fct_harga_harian` | `asset_id` + `date_key` | `unique_combination_of_columns` |
| `fct_harga_komoditas_harian` | `asset_id` | `not_null`, `accepted_values` |
| `fct_harga_komoditas_harian` | `date_key`, `avg_price_usd` | `not_null` |
| `fct_harga_komoditas_harian` | `asset_id` + `date_key` | `unique_combination_of_columns` |

Total: 17 tes.

## Tech Stack

| Layer | Tools & Technologies |
| :--- | :--- |
| Ingestion | Python 3.11, requests, pandas, SQLAlchemy |
| Sumber data | CoinGecko API (kripto), API Ninjas (komoditas) |
| Storage | PostgreSQL: Neon (CI/produksi), Docker Compose (lokal) |
| Transformation | dbt-core 1.12.0, dbt-postgres 1.11.0, dbt_utils |
| Dashboard | Streamlit, Plotly, di-host di Streamlit Community Cloud |
| Dokumentasi | dbt docs, di-host di GitHub Pages |
| CI/CD | GitHub Actions (push ke `main`, cron tiap 6 jam, manual) |

## CI/CD

Workflow `.github/workflows/pipeline.yml` berjalan pada tiga kondisi: push ke `main`, jadwal tiap 6 jam (`0 */6 * * *`, UTC), dan manual (`workflow_dispatch`). Urutannya:

1. Install dependencies
2. Ingest data dari CoinGecko dan API Ninjas ke Bronze
3. `dbt deps`: unduh package `dbt_utils`
4. `dbt run`: bangun Silver dan Gold
5. `dbt test`: jalankan 17 data quality test

Pipeline menulis ke database Neon, dengan kredensial dan API key dari GitHub Secrets. Jika ingestion gagal, step berikutnya tidak dijalankan dan workflow berstatus merah. Workflow sengaja tidak berjalan pada pull request, supaya PR tidak menulis ke database produksi.

Workflow terpisah `.github/workflows/docs.yml` membangun dbt docs dan mempublikasikannya ke GitHub Pages setiap ada perubahan di folder `dbt/`.

<div align="center">
  <img src="assets/ci-success.png" alt="GitHub Actions run berhasil" width="85%">
</div>

## Dashboard

**[Buka demo langsung](https://commodex-thomas.streamlit.app/)**. Dashboard membaca layer Bronze, Silver, dan Gold dari Neon lewat user database **read-only**, jadi tidak bisa mengubah data.

Di sidebar, pilih **Jenis aset** (Kripto atau Komoditas), lalu aset yang diinginkan. Pilihan mata uang IDR/USD hanya tersedia untuk kripto, karena komoditas hanya berharga USD.

| Bagian | Isi |
| :--- | :--- |
| Ticker | Harga, perubahan 24 jam, dan sparkline untuk kelima aset kripto |
| Harga | Grafik harga per aset dari layer Silver (kripto dalam IDR atau USD, komoditas dalam USD) |
| Ringkasan harian | Tabel Gold per aset: `fct_harga_harian` (kripto) atau `fct_harga_komoditas_harian` (komoditas) |
| Semua aset | Snapshot terbaru semua aset dari jenis yang dipilih |
| Pipeline health | Jumlah baris per layer, duplikat yang dibuang, waktu ingestion terakhir, run per hari (data kripto) |

Untuk menjalankan lokal, buat `.streamlit/secrets.toml` (sudah ada di `.gitignore`):

````toml
[db]
host = "ep-xxxx.ap-southeast-1.aws.neon.tech"
port = 5432
user = "commodex_reader"
password = "..."
name = "neondb"
sslmode = "require"
````

````bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
````

## Project Structure

````text
commodex/
├── .github/workflows/
│   ├── pipeline.yml                 # ingest, dbt run, dbt test
│   └── docs.yml                     # dbt docs ke GitHub Pages
├── .streamlit/config.toml           # tema dashboard
├── assets/                          # banner dan screenshot
├── dashboard/                       # app.py, komoditas.py, styling.py, requirements.txt
├── dbt/                             # models, tests, profiles.yml, packages.yml
├── src/ingest.py                    # ingestion kripto dan komoditas ke Bronze
├── docker-compose.yml               # PostgreSQL lokal
├── requirements.txt
├── LICENSE
└── README.md
````

## Getting Started

**Prerequisites:** Python 3.11, Docker, dan API key gratis dari [API Ninjas](https://api-ninjas.com/).

**1. Clone dan setup environment**
````bash
git clone https://github.com/dimssrmdn01/commodex.git
cd commodex
python -m venv venv
source venv/bin/activate   # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
````

**2. Jalankan PostgreSQL lokal**
````bash
docker compose up -d
````

**3. Siapkan API key**

Buat file `.env` di root proyek (sudah ada di `.gitignore`) dan isi key dari API Ninjas:

````text
NINJAS_KEY=isi_key_kamu
````

**4. Ingest dan transformasi**
````bash
python src/ingest.py
cd dbt
dbt deps --profiles-dir .
dbt run --profiles-dir .
dbt test --profiles-dir .
````

### Menggunakan database cloud (opsional)

Tambahkan nilai dari database cloud, misalnya Neon, ke file `.env` yang sama:

````text
DB_HOST=ep-xxxx.ap-southeast-1.aws.neon.tech
DB_PORT=5432
DB_USER=neondb_owner
DB_PASSWORD=...
DB_NAME=neondb
DB_SSLMODE=require
NINJAS_KEY=...
````

`ingest.py` membaca `.env` otomatis, tetapi dbt tidak. Muat variabelnya ke terminal sebelum menjalankan dbt:

````powershell
# PowerShell
Get-Content .env | ForEach-Object { if ($_ -match '^\s*([^#=]+)=(.*)$') { Set-Item -Path "Env:$($matches[1].Trim())" -Value $matches[2].Trim() } }
````

````bash
# bash / zsh
set -a; source .env; set +a
````

## Configuration

Koneksi database dan API key dibaca dari environment variable berikut. Tanpa konfigurasi database, default-nya mengarah ke PostgreSQL lokal dari Docker Compose. `NINJAS_KEY` wajib diisi, karena ingestion komoditas berhenti dengan error kalau key kosong.

| Variable | Keterangan |
| :--- | :--- |
| `DB_HOST` | Host database |
| `DB_PORT` | Port database |
| `DB_USER` | Username |
| `DB_PASSWORD` | Password |
| `DB_NAME` | Nama database |
| `DB_SSLMODE` | Mode SSL (`require` untuk Neon) |
| `NINJAS_KEY` | API key API Ninjas (komoditas) |

Untuk CI, daftarkan ketujuh variable tersebut sebagai **Repository secrets** di *Settings → Secrets and variables → Actions*.

## Example Query

````sql
-- Kripto
SELECT asset_id, date_key, avg_price_usd, max_change_24h_pct, total_datapoints
FROM public.fct_harga_harian
ORDER BY date_key DESC, asset_id;

-- Komoditas
SELECT asset_id, date_key, unit, avg_price_usd, max_change_24h_pct, total_datapoints
FROM public.fct_harga_komoditas_harian
ORDER BY date_key DESC, asset_id;
````

## Known Limitations

- Ingestion berupa snapshot per eksekusi (batch), bukan streaming. Pipeline berjalan tiap 6 jam.
- Komoditas yang dilacak: emas, perak, minyak mentah, dan minyak Brent, semuanya berdenominasi USD. Harganya berupa kontrak berjangka (futures), bukan harga spot.
- Data komoditas berbasis sesi perdagangan (penutupan sekitar 22:00 UTC). Pasar tutup di akhir pekan, jadi ada hari tanpa data. Histori awal juga punya celah, karena pipeline baru berjalan tiap 6 jam setelah komoditas ditambahkan.
- Satuan `change_24h` dari API Ninjas tidak dijelaskan di dokumentasinya. Pipeline memperlakukannya sebagai selisih harga dan menghitung persentasenya sendiri, tetapi asumsi itu belum diverifikasi ke sumber lain.
- Setiap push ke `main` juga menjalankan ingestion, sehingga Bronze menerima snapshot tambahan di luar jadwal. Deduplikasi di Silver menjaga data tetap bersih.
- Bronze bersifat append-only, sehingga run ulang pada hari yang sama menambah baris snapshot baru.
- Respons API Ninjas pernah sesekali kosong, yang membuat run gagal (fail-fast). Re-run biasanya cukup.
- Tab Pipeline health dan ticker di dashboard saat ini baru mencakup data kripto.
- Dashboard di paket gratis Streamlit Community Cloud bisa "tidur" saat lama tidak dikunjungi, dan data di-cache 10 menit.

## Roadmap

- [x] Database cloud persisten (Neon) + GitHub Secrets untuk akumulasi histori
- [x] Dashboard (Streamlit) di atas layer Gold
- [x] Deploy dashboard ke Streamlit Community Cloud + link demo
- [x] Ticker per aset dan tab Pipeline health
- [x] dbt docs + lineage graph via GitHub Pages
- [x] Sumber komoditas riil (emas, perak, minyak mentah, Brent) lewat API Ninjas
- [x] Dashboard menyatukan kripto dan komoditas lewat filter jenis aset
- [x] Retry otomatis (backoff 5, 15, 30 detik) untuk respons kosong dari API Ninjas
- [x] Komoditas di ticker dan tab Pipeline health
- [ ] Tab Perbandingan (grafik base 100 dan korelasi antar aset)

## Author

Built by **Dimas Arya Ramadhan** - Undergraduate Data Science student at ITERA.

## License

MIT License.
