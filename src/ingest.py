import os
import requests
import time
import pandas as pd
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv()  

# konfigurasi
DB_USER = os.getenv("DB_USER", "admin")
DB_PASSWORD = os.getenv("DB_PASSWORD", "adminpassword")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "5433")
DB_NAME = os.getenv("DB_NAME", "komoditas_db")
DB_SSLMODE = os.getenv("DB_SSLMODE", "prefer")
NINJAS_KEY = os.getenv("NINJAS_KEY")

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME,
    query={"sslmode": DB_SSLMODE},
)

# komoditas yang dilacak (slug API Ninjas). Semua berdenominasi USD.
COMMODITY_SLUGS = ["gold", "silver", "crude_oil", "brent_crude_oil"]


def now_utc_str():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def fetch_crypto_data():
    """Mengambil harga kripto dari CoinGecko"""
    print("Fetching data kripto dari CoinGecko...")
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": "bitcoin,ethereum,tether,solana,binancecoin",
        "vs_currencies": "idr,usd",
        "include_24hr_change": "true",
        "include_last_updated_at": "true"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    ingested_at = now_utc_str()
    records = []
    for asset, val in data.items():
        records.append({
            "asset_id": asset,
            "price_idr": val.get("idr"),
            "price_usd": val.get("usd"),
            "change_24h_idr": val.get("idr_24h_change"),
            "last_updated_timestamp": val.get("last_updated_at"),
            "ingested_at": ingested_at
        })

    return pd.DataFrame(records)


def _fetch_commodity_once():
    """Satu kali panggilan ke API Ninjas, lalu validasi hasilnya."""
    response = requests.get(
        "https://api.api-ninjas.com/v1/commoditysnapshot",
        headers={"X-Api-Key": NINJAS_KEY},
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()

    ingested_at = now_utc_str()
    records = []
    for item in data:
        if item.get("value") not in COMMODITY_SLUGS:
            continue
        if item.get("currency_unit") != "USD":
            raise ValueError(
                f"Satuan mata uang tak terduga untuk {item.get('value')}: {item.get('currency_unit')}"
            )
        records.append({
            "asset_id": item["value"],
            "name": item.get("name"),
            "category": item.get("category"),
            "exchange": item.get("exchange"),
            "unit": item.get("unit"),
            "currency_unit": item.get("currency_unit"),
            "price": item.get("price"),
            "change_24h": item.get("change_24h"),
            "volume": item.get("volume"),
            "last_updated_timestamp": item.get("updated"),
            "ingested_at": ingested_at,
        })

    missing = set(COMMODITY_SLUGS) - {r["asset_id"] for r in records}
    return records, missing


def fetch_commodity_data(delays=(5, 15, 30)):
    """Mengambil snapshot komoditas dari API Ninjas, dengan retry kalau respons tidak lengkap."""
    if not NINJAS_KEY:
        raise RuntimeError("NINJAS_KEY belum di-set (cek .env atau GitHub Secrets).")

    print("Fetching data komoditas dari API Ninjas...")
    attempts = len(delays) + 1
    for attempt in range(1, attempts + 1):
        try:
            records, missing = _fetch_commodity_once()
            if not missing:
                return pd.DataFrame(records)
            reason = f"komoditas tidak ditemukan: {sorted(missing)}"
        except (requests.ConnectionError, requests.Timeout) as exc:
            reason = f"{type(exc).__name__}"
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else None
            if status is not None and 400 <= status < 500 and status != 429:
                raise  # key salah atau kuota habis: retry tidak akan membantu
            reason = f"HTTP {status}"

        if attempt == attempts:
            raise RuntimeError(f"Ingestion komoditas gagal setelah {attempts} percobaan ({reason}).")
        wait = delays[attempt - 1]
        print(f"Percobaan {attempt}/{attempts} gagal ({reason}). Coba lagi dalam {wait} detik...")
        time.sleep(wait)


def load_to_bronze(df, table_name):
    """Menyimpan data mentah ke PostgreSQL (Bronze Layer)"""
    print("Connecting ke PostgreSQL...")
    engine = create_engine(DATABASE_URL)

    df.to_sql(table_name, con=engine, if_exists="append", index=False)
    print(f"Berhasil mengunggah {len(df)} baris data ke tabel '{table_name}'.")


if __name__ == "__main__":
    try:
        load_to_bronze(fetch_crypto_data(), "bronze_harga_pasar")
        load_to_bronze(fetch_commodity_data(), "bronze_harga_komoditas")
        print("Ingestion selesai.")
    except Exception as e:
        print(f"Terjadi error: {e}")
        raise