# -*- coding: utf-8 -*-
"""
Expanded Data Collection Script for Steam Indie Games
=====================================================
This script collects ALL available features from the SteamSpy tag endpoint,
then enriches data with per-game SteamSpy appdetails (genres, tags, languages)
and Steam Store API (release_date, platforms, achievements, categories, DLC count, etc.).

OUTPUT: indie_oyun_verileri_expanded.csv
"""

import requests
import pandas as pd
import numpy as np
import time
import json
import sys
import os
import re
from datetime import datetime

# ─── Configuration ───────────────────────────────────────────────────────────
STEAMSPY_TAG_URL = "https://steamspy.com/api.php?request=tag&tag=Indie"
STEAMSPY_DETAIL_URL = "https://steamspy.com/api.php?request=appdetails&appid={}"
STEAM_STORE_URL = "https://store.steampowered.com/api/appdetails/?appids={}&l=english"

OUTPUT_FILE = "indie_oyun_verileri_expanded.csv"
CHECKPOINT_FILE = "indie_expanded_checkpoint.csv"

# Rate limiting (SteamSpy: 1 req/sec, Steam Store: ~1 req/1.5sec)
STEAMSPY_DELAY = 1.2   # seconds between SteamSpy requests
STEAM_DELAY = 1.5       # seconds between Steam Store requests
BATCH_SIZE = 50          # save checkpoint every N games

# How many games to enrich with per-game API calls (0 = skip enrichment)
# Set to a small number for testing, or -1 for ALL games
MAX_ENRICH = -1


# ─── Step 1: Collect ALL fields from SteamSpy tag endpoint ──────────────────
def fetch_steamspy_tag_data():
    """Fetch all indie games from SteamSpy tag endpoint with ALL available fields."""
    print("[1/3] Fetching bulk data from SteamSpy tag endpoint...")
    response = requests.get(STEAMSPY_TAG_URL, timeout=60)
    
    if response.status_code != 200:
        print(f"   ERROR: SteamSpy API returned status {response.status_code}")
        sys.exit(1)
    
    data = response.json()
    df = pd.DataFrame.from_dict(data, orient='index')
    
    # All columns from the tag endpoint:
    # appid, name, developer, publisher, score_rank, positive, negative,
    # userscore, owners, average_forever, average_2weeks, median_forever,
    # median_2weeks, price, initialprice, discount, ccu
    
    print(f"   Fetched {len(df)} games with {len(df.columns)} columns")
    print(f"   Columns: {df.columns.tolist()}")
    
    return df


# ─── Step 2: Enrich with SteamSpy appdetails (genre, tags, languages) ───────
def fetch_steamspy_details(appid):
    """Fetch detailed info for a single game from SteamSpy."""
    try:
        url = STEAMSPY_DETAIL_URL.format(appid)
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            return resp.json()
    except Exception as e:
        print(f"   SteamSpy detail error for {appid}: {e}")
    return None


def fetch_steam_store_details(appid):
    """Fetch detailed info from Steam Store API."""
    try:
        url = STEAM_STORE_URL.format(appid)
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            key = str(appid)
            if key in data and data[key].get('success', False):
                return data[key].get('data', {})
    except Exception as e:
        print(f"   Steam Store error for {appid}: {e}")
    return None


def parse_release_year(release_date_info):
    """Extract release year from Steam Store release_date field."""
    if not release_date_info:
        return np.nan
    
    date_str = release_date_info.get('date', '')
    if not date_str:
        return np.nan
    
    # Try multiple date formats
    for fmt in ['%b %d, %Y', '%d %b, %Y', '%B %d, %Y', '%d %B, %Y', '%Y']:
        try:
            return datetime.strptime(date_str.strip(), fmt).year
        except (ValueError, TypeError):
            continue
    
    # Try to extract just the year with regex
    match = re.search(r'\b(19|20)\d{2}\b', date_str)
    if match:
        return int(match.group(0))
    
    return np.nan


def count_languages(lang_str):
    """Count the number of supported languages."""
    if not lang_str or pd.isna(lang_str):
        return 0
    # Remove HTML tags if present
    clean = re.sub(r'<[^>]+>', '', str(lang_str))
    langs = [l.strip() for l in clean.split(',') if l.strip()]
    return len(langs)


def extract_top_tags(tags_dict, top_n=5):
    """Extract top N tags from SteamSpy tags dictionary."""
    if not tags_dict or not isinstance(tags_dict, dict):
        return ''
    # Tags are already sorted by vote count (descending)
    top = list(tags_dict.keys())[:top_n]
    return '|'.join(top)


def count_tags(tags_dict):
    """Count total number of tags."""
    if not tags_dict or not isinstance(tags_dict, dict):
        return 0
    return len(tags_dict)


def enrich_games(df):
    """Enrich each game with per-game API data from SteamSpy and Steam Store."""
    total = len(df)
    limit = total if MAX_ENRICH == -1 else min(MAX_ENRICH, total)
    
    print(f"[2/3] Enriching {limit} games with per-game API calls...")
    print(f"      (This will take approximately {limit * (STEAMSPY_DELAY + STEAM_DELAY) / 60:.0f} minutes)")
    
    # Initialize new columns
    new_cols = {
        'genre': '',
        'tags_top5': '',
        'tag_count': 0,
        'language_count': 0,
        'release_year': np.nan,
        'is_free': np.nan,
        'has_achievements': 0,
        'achievement_count': 0,
        'platform_windows': np.nan,
        'platform_mac': np.nan,
        'platform_linux': np.nan,
        'platform_count': 0,
        'dlc_count': 0,
        'screenshot_count': 0,
        'movie_count': 0,
        'is_early_access': 0,
        'category_count': 0,
        'has_multiplayer': 0,
        'has_coop': 0,
        'has_controller_support': 0,
        'has_workshop': 0,
        'has_trading_cards': 0,
        'genre_count': 0,
    }
    
    for col, default in new_cols.items():
        if col not in df.columns:
            df[col] = default
    
    # Load checkpoint if exists
    start_idx = 0
    if os.path.exists(CHECKPOINT_FILE):
        checkpoint_df = pd.read_csv(CHECKPOINT_FILE)
        if 'appid' in checkpoint_df.columns and len(checkpoint_df) > 0:
            # Find how many are already enriched
            enriched_ids = set(checkpoint_df[checkpoint_df['genre'].notna() & (checkpoint_df['genre'] != '')]['appid'].values)
            start_idx = len(enriched_ids)
            if start_idx > 0:
                print(f"      Resuming from checkpoint: {start_idx} games already enriched")
                # Merge checkpoint data
                for col in new_cols.keys():
                    if col in checkpoint_df.columns:
                        df[col] = checkpoint_df[col]
    
    appids = df['appid'].values
    
    for i in range(start_idx, limit):
        appid = appids[i]
        
        if i > 0 and i % 10 == 0:
            print(f"      Progress: {i}/{limit} ({i*100/limit:.1f}%)")
        
        # --- SteamSpy appdetails ---
        spy_data = fetch_steamspy_details(appid)
        if spy_data:
            df.at[df[df['appid'] == appid].index[0], 'genre'] = spy_data.get('genre', '')
            df.at[df[df['appid'] == appid].index[0], 'tags_top5'] = extract_top_tags(spy_data.get('tags', {}))
            df.at[df[df['appid'] == appid].index[0], 'tag_count'] = count_tags(spy_data.get('tags', {}))
            df.at[df[df['appid'] == appid].index[0], 'language_count'] = count_languages(spy_data.get('languages', ''))
        
        time.sleep(STEAMSPY_DELAY)
        
        # --- Steam Store API ---
        store_data = fetch_steam_store_details(appid)
        if store_data:
            idx = df[df['appid'] == appid].index[0]
            
            # Release year
            df.at[idx, 'release_year'] = parse_release_year(store_data.get('release_date'))
            
            # Free to play
            df.at[idx, 'is_free'] = 1 if store_data.get('is_free', False) else 0
            
            # Achievements
            achievements = store_data.get('achievements', {})
            if achievements:
                df.at[idx, 'has_achievements'] = 1
                df.at[idx, 'achievement_count'] = achievements.get('total', 0)
            
            # Platforms
            platforms = store_data.get('platforms', {})
            win = 1 if platforms.get('windows', False) else 0
            mac = 1 if platforms.get('mac', False) else 0
            linux = 1 if platforms.get('linux', False) else 0
            df.at[idx, 'platform_windows'] = win
            df.at[idx, 'platform_mac'] = mac
            df.at[idx, 'platform_linux'] = linux
            df.at[idx, 'platform_count'] = win + mac + linux
            
            # DLC count
            dlc_list = store_data.get('dlc', [])
            df.at[idx, 'dlc_count'] = len(dlc_list) if dlc_list else 0
            
            # Screenshots & movies
            df.at[idx, 'screenshot_count'] = len(store_data.get('screenshots', []))
            df.at[idx, 'movie_count'] = len(store_data.get('movies', []))
            
            # Genres
            genres = store_data.get('genres', [])
            if genres:
                df.at[idx, 'genre_count'] = len(genres)
            
            # Categories (multiplayer, coop, trading cards, workshop, controller)
            categories = store_data.get('categories', [])
            if categories:
                df.at[idx, 'category_count'] = len(categories)
                cat_ids = {c.get('id') for c in categories}
                # Category IDs: 1=Multiplayer, 9=Co-op, 28=Controller Support, 
                # 29=Steam Trading Cards, 30=Steam Workshop
                # 36=Online Coop, 37=Local Coop, 38=Online Multiplayer, 39=Local Multiplayer
                df.at[idx, 'has_multiplayer'] = 1 if cat_ids & {1, 36, 38, 39} else 0
                df.at[idx, 'has_coop'] = 1 if cat_ids & {9, 37} else 0
                df.at[idx, 'has_controller_support'] = 1 if 28 in cat_ids else 0
                df.at[idx, 'has_workshop'] = 1 if 30 in cat_ids else 0
                df.at[idx, 'has_trading_cards'] = 1 if 29 in cat_ids else 0
            
            # Early Access check (from genres)
            if genres:
                genre_descs = [g.get('description', '').lower() for g in genres]
                df.at[idx, 'is_early_access'] = 1 if 'early access' in genre_descs else 0
        
        time.sleep(STEAM_DELAY)
        
        # Save checkpoint periodically
        if (i + 1) % BATCH_SIZE == 0:
            df.to_csv(CHECKPOINT_FILE, index=False, encoding='utf-8-sig')
            print(f"      Checkpoint saved at {i+1}/{limit}")
    
    return df


# ─── Step 3: Feature Engineering ────────────────────────────────────────────
def engineer_features(df):
    """Create derived features from raw data."""
    print("[3/3] Engineering features...")
    
    # Price: convert from cents to dollars
    df['price'] = pd.to_numeric(df['price'], errors='coerce').fillna(0) / 100.0
    df['initialprice'] = pd.to_numeric(df['initialprice'], errors='coerce').fillna(0) / 100.0
    df['discount'] = pd.to_numeric(df['discount'], errors='coerce').fillna(0)
    
    # Owners: convert range string to average numeric value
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
    
    # Positive ratio (review sentiment)
    total_reviews = df['positive'] + df['negative']
    df['positive_ratio'] = np.where(total_reviews > 0, df['positive'] / total_reviews, np.nan)
    
    # Total reviews
    df['total_reviews'] = df['positive'] + df['negative']
    
    # Review engagement: reviews per owner (how engaged the community is)
    df['reviews_per_owner'] = np.where(
        df['average_owners'] > 0,
        df['total_reviews'] / df['average_owners'],
        0
    )
    
    # Price-related features
    df['is_discounted'] = (df['discount'] > 0).astype(int)
    df['price_tier'] = pd.cut(
        df['price'], 
        bins=[-1, 0, 4.99, 9.99, 19.99, 29.99, 59.99, float('inf')],
        labels=['Free', 'Under5', '5to10', '10to20', '20to30', '30to60', 'Over60']
    )
    
    # CCU per owner (player retention metric)
    df['ccu_per_owner'] = np.where(
        df['average_owners'] > 0,
        df['ccu'] / df['average_owners'],
        0
    )
    
    # Playtime features (already from SteamSpy, convert from minutes to hours)
    for col in ['average_forever', 'average_2weeks', 'median_forever', 'median_2weeks']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        df[f'{col}_hours'] = df[col] / 60.0
    
    # Game age (if release_year is available)
    current_year = datetime.now().year
    df['game_age_years'] = current_year - df['release_year']
    
    # Has publisher (some indie games self-publish)
    df['has_separate_publisher'] = (
        df['publisher'].notna() & 
        df['developer'].notna() & 
        (df['publisher'] != df['developer']) &
        (df['publisher'] != '')
    ).astype(int)
    
    print(f"   Final dataset: {df.shape[0]} rows, {df.shape[1]} columns")
    
    return df


# ─── Main Execution ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Step 1: Bulk fetch from SteamSpy
    df = fetch_steamspy_tag_data()
    
    # Step 2: Per-game enrichment (comment out for quick mode)
    # NOTE: This is SLOW due to API rate limits. For 52K games it would take ~75 hours.
    # For a project, you can:
    #   - Set MAX_ENRICH to a smaller number (e.g., 5000) for a sample
    #   - Run overnight and use checkpoints
    #   - Skip this step entirely to just use the tag endpoint data
    
    if MAX_ENRICH != 0:
        df = enrich_games(df)
    
    # Step 3: Feature engineering
    df = engineer_features(df)
    
    # Save final dataset
    df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print(f"\nDone! Expanded dataset saved to '{OUTPUT_FILE}'")
    print(f"Shape: {df.shape}")
    print(f"Columns ({len(df.columns)}):")
    for i, col in enumerate(df.columns):
        print(f"   {i+1}. {col}")
    
    # Clean up checkpoint
    if os.path.exists(CHECKPOINT_FILE):
        os.remove(CHECKPOINT_FILE)
        print(f"\nCheckpoint file '{CHECKPOINT_FILE}' removed.")
