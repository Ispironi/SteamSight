# -*- coding: utf-8 -*-
"""
Quick Expanded Data Collection - No Per-Game API Calls
======================================================
This script grabs ALL fields from the SteamSpy tag endpoint (which already 
includes many features the original script missed), then engineers new features.

This is FAST because it only makes ONE API call to get all 52K+ games.

OUTPUT: indie_oyun_verileri_expanded.csv

Original script only kept: name, developer, price, positive, negative, ccu, owners
This script ALSO keeps:    publisher, score_rank, userscore, average_forever,
                           average_2weeks, median_forever, median_2weeks,
                           initialprice, discount
And engineers:             average_owners, positive_ratio, total_reviews,
                           reviews_per_owner, is_discounted, price_tier,
                           ccu_per_owner, average_forever_hours, average_2weeks_hours,
                           median_forever_hours, median_2weeks_hours,
                           has_separate_publisher, is_free, price_discount_pct
"""

import requests
import pandas as pd
import numpy as np
import sys
from datetime import datetime


def main():
    # ─── Step 1: Fetch ALL fields from SteamSpy ─────────────────────────────
    print("[1/2] Fetching data from SteamSpy tag endpoint...")
    
    url = "https://steamspy.com/api.php?request=tag&tag=Indie"
    response = requests.get(url, timeout=60)
    
    if response.status_code != 200:
        print(f"ERROR: API returned status {response.status_code}")
        sys.exit(1)
    
    data = response.json()
    df = pd.DataFrame.from_dict(data, orient='index')
    
    print(f"   Fetched {len(df)} games")
    print(f"   Raw columns ({len(df.columns)}): {df.columns.tolist()}")
    
    # ─── Step 2: Feature Engineering ─────────────────────────────────────────
    print("\n[2/2] Engineering features...")
    
    # Convert numeric columns
    numeric_cols = ['positive', 'negative', 'userscore', 'ccu',
                    'average_forever', 'average_2weeks',
                    'median_forever', 'median_2weeks']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)
    
    # Price: convert from cents to dollars
    df['price'] = pd.to_numeric(df['price'], errors='coerce').fillna(0) / 100.0
    df['initialprice'] = pd.to_numeric(df['initialprice'], errors='coerce').fillna(0) / 100.0
    df['discount'] = pd.to_numeric(df['discount'], errors='coerce').fillna(0).astype(int)
    
    # ── Owners: convert range string to average numeric value ──
    def convert_owners(owners_str):
        if pd.isna(owners_str):
            return np.nan
        try:
            parts = str(owners_str).split('..')
            if len(parts) == 2:
                low = int(parts[0].replace(',', '').strip())
                high = int(parts[1].replace(',', '').strip())
                return (low + high) / 2.0
            return float(str(owners_str).replace(',', '').strip())
        except Exception:
            return np.nan
    
    df['average_owners'] = df['owners'].apply(convert_owners)
    
    # ── Review features ──
    df['total_reviews'] = df['positive'] + df['negative']
    df['positive_ratio'] = np.where(
        df['total_reviews'] > 0, 
        df['positive'] / df['total_reviews'], 
        np.nan
    )
    df['reviews_per_owner'] = np.where(
        df['average_owners'] > 0,
        df['total_reviews'] / df['average_owners'],
        0
    )
    
    # ── Price features ──
    df['is_free'] = (df['price'] == 0).astype(int)
    df['is_discounted'] = (df['discount'] > 0).astype(int)
    
    # Price discount percentage (how much cheaper is current vs initial)
    df['price_discount_pct'] = np.where(
        df['initialprice'] > 0,
        ((df['initialprice'] - df['price']) / df['initialprice']) * 100,
        0
    )
    
    df['price_tier'] = pd.cut(
        df['price'],
        bins=[-1, 0, 4.99, 9.99, 19.99, 29.99, 59.99, float('inf')],
        labels=['Free', 'Under5', '5to10', '10to20', '20to30', '30to60', 'Over60']
    )
    
    # ── Engagement / Retention features ──
    df['ccu_per_owner'] = np.where(
        df['average_owners'] > 0,
        df['ccu'] / df['average_owners'],
        0
    )
    
    # Playtime: convert from minutes to hours
    df['average_playtime_forever_hours'] = df['average_forever'] / 60.0
    df['average_playtime_2weeks_hours'] = df['average_2weeks'] / 60.0
    df['median_playtime_forever_hours'] = df['median_forever'] / 60.0
    df['median_playtime_2weeks_hours'] = df['median_2weeks'] / 60.0
    
    # Playtime engagement: ratio of 2-week playtime to total playtime (recency)
    df['playtime_recency_ratio'] = np.where(
        df['average_forever'] > 0,
        df['average_2weeks'] / df['average_forever'],
        0
    )
    
    # ── Publisher features ──
    df['has_separate_publisher'] = (
        df['publisher'].notna() &
        df['developer'].notna() &
        (df['publisher'] != df['developer']) &
        (df['publisher'] != '')
    ).astype(int)
    
    # ── Select and order columns ──
    # Identifiers
    id_cols = ['appid', 'name', 'developer', 'publisher']
    
    # Raw metrics (from SteamSpy)
    raw_metric_cols = [
        'price', 'initialprice', 'discount',
        'positive', 'negative', 'ccu',
        'owners', 'score_rank', 'userscore',
        'average_forever', 'average_2weeks',
        'median_forever', 'median_2weeks',
    ]
    
    # Engineered features
    eng_cols = [
        'average_owners', 'total_reviews', 'positive_ratio',
        'reviews_per_owner',
        'is_free', 'is_discounted', 'price_discount_pct', 'price_tier',
        'ccu_per_owner',
        'average_playtime_forever_hours', 'average_playtime_2weeks_hours',
        'median_playtime_forever_hours', 'median_playtime_2weeks_hours',
        'playtime_recency_ratio',
        'has_separate_publisher',
    ]
    
    all_cols = id_cols + raw_metric_cols + eng_cols
    df = df[all_cols]
    
    # ─── Save ────────────────────────────────────────────────────────────────
    output = "indie_oyun_verileri_expanded.csv"
    df.to_csv(output, index=False, encoding='utf-8-sig')
    
    print(f"\n{'='*60}")
    print(f"Done! Saved to '{output}'")
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"\nAll columns ({len(df.columns)}):")
    print(f"{'='*60}")
    
    for i, col in enumerate(df.columns):
        dtype = df[col].dtype
        non_null = df[col].notna().sum()
        print(f"  {i+1:2d}. {col:<40s}  dtype={str(dtype):<10s}  non-null={non_null}")
    
    print(f"\n{'='*60}")
    print(f"BEFORE: 7 columns (name, developer, price, positive, negative, ccu, owners)")
    print(f"AFTER:  {len(df.columns)} columns ({len(eng_cols)} engineered + {len(raw_metric_cols)} raw metrics + {len(id_cols)} identifiers)")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
