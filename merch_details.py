import requests
import json
import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Define IST timezone (UTC+5:30)
IST = timezone(timedelta(hours=5, minutes=30))
BASE_DIR = Path(__file__).resolve().parent
FULL_DB_PATH = BASE_DIR / "merch_details.db"
RECENT_DB_PATH = BASE_DIR / "merchent_details_recent.db"
BINANCE_MERCH_DB_PATH = BASE_DIR / "binance_merch.db"

def merch_detail(user_name):
    API_URL = f"https://c2c.binance.com/bapi/c2c/v2/friendly/c2c/user/profile-and-ads-list?userNo={user_name}"
    
    try:
        response = requests.get(API_URL, timeout=10)
        data = response.json()
        
        # Extract user details
        user_detail = data["data"]["userDetailVo"]
        user_stats = user_detail.get("userStatsRet", {})
        
        # Extract user info fields
        user_info = {
            "userNo": user_detail.get("userNo"),
            "nickName": user_detail.get("nickName"),
            "registerDays": user_stats.get("registerDays"),
            "firstOrderDays": user_stats.get("firstOrderDays"),
            "avgReleaseTimeOfLatest30day": user_stats.get("avgReleaseTimeOfLatest30day"),
            "avgPayTimeOfLatest30day": user_stats.get("avgPayTimeOfLatest30day"),
            "finishRateLatest30day": user_stats.get("finishRateLatest30day"),
            "completedOrderNumOfLatest30day": user_stats.get("completedOrderNumOfLatest30day"),
            "completedBuyOrderNumOfLatest30day": user_stats.get("completedBuyOrderNumOfLatest30day"),
            "completedSellOrderNumOfLatest30day": user_stats.get("completedSellOrderNumOfLatest30day"),
            "completedOrderNum": user_stats.get("completedOrderNum"),
            "completedBuyOrderNum": user_stats.get("completedBuyOrderNum"),
            "completedSellOrderNum": user_stats.get("completedSellOrderNum"),
            "counterpartyCount": user_stats.get("counterpartyCount"),
            "userIdentity": user_detail.get("userIdentity"),
            "badges": user_detail.get("badges"),
            "vipLevel": user_detail.get("vipLevel"),
            "lastActiveTime": user_detail.get("lastActiveTime"),
            "isCompanyAccount": user_detail.get("isCompanyAccount"),
        }
        
        # Extract sell list
        sell_list = data["data"].get("sellList", [])
        sell_data = []
        for ad in sell_list:
            sell_data.append({
                "advNo": ad.get("advNo"),
                "tradeType": ad.get("tradeType"),
                "priceFloatingRatio": ad.get("priceFloatingRatio"),
                "rateFloatingRatio": ad.get("rateFloatingRatio"),
                "price": ad.get("price"),
                "initAmount": ad.get("initAmount"),
                "surplusAmount": ad.get("surplusAmount"),
                "tradableQuantity": ad.get("tradableQuantity"),
                "amountAfterEditing": ad.get("amountAfterEditing"),
                "maxSingleTransAmount": ad.get("maxSingleTransAmount"),
                "minSingleTransAmount": ad.get("minSingleTransAmount"),
                "adCreatedTime": ad.get("createTime"),
                "adUpdatedTime": ad.get("advUpdateTime"),
            })
        
        # Extract buy list
        buy_list = data["data"].get("buyList", [])
        buy_data = []
        for ad in buy_list:
            buy_data.append({
                "advNo": ad.get("advNo"),
                "tradeType": ad.get("tradeType"),
                "priceFloatingRatio": ad.get("priceFloatingRatio"),
                "rateFloatingRatio": ad.get("rateFloatingRatio"),
                "price": ad.get("price"),
                "initAmount": ad.get("initAmount"),
                "surplusAmount": ad.get("surplusAmount"),
                "tradableQuantity": ad.get("tradableQuantity"),
                "amountAfterEditing": ad.get("amountAfterEditing"),
                "maxSingleTransAmount": ad.get("maxSingleTransAmount"),
                "minSingleTransAmount": ad.get("minSingleTransAmount"),
                "adCreatedTime": ad.get("createTime"),
                "adUpdatedTime": ad.get("advUpdateTime"),
            })
        
        # Display results
        print("\n" + "="*60)
        print("USER INFORMATION")
        print("="*60)
        for key, value in user_info.items():
            print(f"{key}: {value}")
        
        print("\n" + "="*60)
        print(f"SELL ADS ({len(sell_data)} ads)")
        print("="*60)
        if sell_data:
            print(json.dumps(sell_data, indent=2))
        else:
            print("No sell ads found")
        
        print("\n" + "="*60)
        print(f"BUY ADS ({len(buy_data)} ads)")
        print("="*60)
        if buy_data:
            print(json.dumps(buy_data, indent=2))
        else:
            print("No buy ads found")
        
        # Save to SQLite database
        save_to_sqlite(user_info, sell_data, buy_data)
        
        return user_info, sell_data, buy_data
        
    except Exception as e:
        print(f"Error fetching {user_name}: {e}")
        return None, None, None

def _save_to_single_db(db_path, user_info, sell_data, buy_data):
    """Save extracted data to a single SQLite3 database"""
    # Connect to database
    conn = sqlite3.connect(str(db_path))
    try:
        cursor = conn.cursor()
        
        # Create user info table with composite primary key (userNo, date)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_info (
                id INTEGER,
                userNo TEXT,
                nickName TEXT,
                registerDays INTEGER,
                firstOrderDays INTEGER,
                avgReleaseTimeOfLatest30day REAL,
                avgPayTimeOfLatest30day REAL,
                finishRateLatest30day REAL,
                completedOrderNumOfLatest30day INTEGER,
                completedBuyOrderNumOfLatest30day INTEGER,
                completedSellOrderNumOfLatest30day INTEGER,
                completedOrderNum INTEGER,
                completedBuyOrderNum INTEGER,
                completedSellOrderNum INTEGER,
                counterpartyCount INTEGER,
                userIdentity TEXT,
                badges TEXT,
                vipLevel INTEGER,
                lastActiveTime INTEGER,
                isCompanyAccount BOOLEAN,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date DATE DEFAULT (date('now')),
                PRIMARY KEY (userNo, date)
            )
        """)
        
        # Create sell ads table with composite primary key (userNo, advNo, date)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sell_ads (
                id INTEGER,
                userNo TEXT,
                advNo TEXT,
                tradeType TEXT,
                priceFloatingRatio TEXT,
                rateFloatingRatio TEXT,
                price TEXT,
                initAmount TEXT,
                surplusAmount TEXT,
                tradableQuantity TEXT,
                amountAfterEditing TEXT,
                maxSingleTransAmount TEXT,
                minSingleTransAmount TEXT,
                adCreatedTime INTEGER,
                adUpdatedTime INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date DATE DEFAULT (date('now')),
                PRIMARY KEY (userNo, advNo, date),
                FOREIGN KEY (userNo) REFERENCES user_info(userNo)
            )
        """)
        
        # Create buy ads table with composite primary key (userNo, advNo, date)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS buy_ads (
                id INTEGER,
                userNo TEXT,
                advNo TEXT,
                tradeType TEXT,
                priceFloatingRatio TEXT,
                rateFloatingRatio TEXT,
                price TEXT,
                initAmount TEXT,
                surplusAmount TEXT,
                tradableQuantity TEXT,
                amountAfterEditing TEXT,
                maxSingleTransAmount TEXT,
                minSingleTransAmount TEXT,
                adCreatedTime INTEGER,
                adUpdatedTime INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date DATE DEFAULT (date('now')),
                PRIMARY KEY (userNo, advNo, date),
                FOREIGN KEY (userNo) REFERENCES user_info(userNo)
            )
        """)

        # Backward-compatible migration for existing databases created before ad timestamps were added.
        for table_name in ("sell_ads", "buy_ads"):
            cursor.execute(f"PRAGMA table_info({table_name})")
            existing_columns = {row[1] for row in cursor.fetchall()}
            if "adCreatedTime" not in existing_columns:
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN adCreatedTime INTEGER")
            if "adUpdatedTime" not in existing_columns:
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN adUpdatedTime INTEGER")

        # Backward-compatible migration for existing databases missing nickName.
        cursor.execute("PRAGMA table_info(user_info)")
        user_info_columns = {row[1] for row in cursor.fetchall()}
        if "nickName" not in user_info_columns:
            cursor.execute("ALTER TABLE user_info ADD COLUMN nickName TEXT")
        
        # Insert user info with today's date
        now_ist = datetime.now(IST)
        current_date = now_ist.strftime('%Y-%m-%d')
        current_ist_ts = now_ist.strftime('%Y-%m-%d %H:%M:%S')
        try:
            cursor.execute("""
                INSERT INTO user_info 
                (userNo, nickName, registerDays, firstOrderDays, avgReleaseTimeOfLatest30day, avgPayTimeOfLatest30day, 
                 finishRateLatest30day, completedOrderNumOfLatest30day, completedBuyOrderNumOfLatest30day, 
                 completedSellOrderNumOfLatest30day, completedOrderNum, completedBuyOrderNum, 
                 completedSellOrderNum, counterpartyCount, userIdentity, badges, vipLevel, 
                 lastActiveTime, isCompanyAccount, created_at, date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_info["userNo"],
                user_info["nickName"],
                user_info["registerDays"],
                user_info["firstOrderDays"],
                user_info["avgReleaseTimeOfLatest30day"],
                user_info["avgPayTimeOfLatest30day"],
                user_info["finishRateLatest30day"],
                user_info["completedOrderNumOfLatest30day"],
                user_info["completedBuyOrderNumOfLatest30day"],
                user_info["completedSellOrderNumOfLatest30day"],
                user_info["completedOrderNum"],
                user_info["completedBuyOrderNum"],
                user_info["completedSellOrderNum"],
                user_info["counterpartyCount"],
                user_info["userIdentity"],
                json.dumps(user_info["badges"]),
                user_info["vipLevel"],
                user_info["lastActiveTime"],
                user_info["isCompanyAccount"],
                current_ist_ts,
                current_date
            ))
            print(f"Inserted user info for {current_date} into database")
        except sqlite3.IntegrityError:
            print(f"User data for {current_date} already exists in database, updating...")
            cursor.execute("""
                UPDATE user_info SET 
                nickName=?, registerDays=?, firstOrderDays=?, avgReleaseTimeOfLatest30day=?, avgPayTimeOfLatest30day=?,
                finishRateLatest30day=?, completedOrderNumOfLatest30day=?, completedBuyOrderNumOfLatest30day=?,
                completedSellOrderNumOfLatest30day=?, completedOrderNum=?, completedBuyOrderNum=?,
                completedSellOrderNum=?, counterpartyCount=?, userIdentity=?, badges=?, vipLevel=?,
                lastActiveTime=?, isCompanyAccount=?
                WHERE userNo=? AND date=?
            """, (
                user_info["nickName"],
                user_info["registerDays"],
                user_info["firstOrderDays"],
                user_info["avgReleaseTimeOfLatest30day"],
                user_info["avgPayTimeOfLatest30day"],
                user_info["finishRateLatest30day"],
                user_info["completedOrderNumOfLatest30day"],
                user_info["completedBuyOrderNumOfLatest30day"],
                user_info["completedSellOrderNumOfLatest30day"],
                user_info["completedOrderNum"],
                user_info["completedBuyOrderNum"],
                user_info["completedSellOrderNum"],
                user_info["counterpartyCount"],
                user_info["userIdentity"],
                json.dumps(user_info["badges"]),
                user_info["vipLevel"],
                user_info["lastActiveTime"],
                user_info["isCompanyAccount"],
                user_info["userNo"],
                current_date
            ))
            print(f"Updated user info for {current_date} in database")
        
        # Insert sell ads with today's date
        for ad in sell_data:
            try:
                cursor.execute("""
                    INSERT INTO sell_ads 
                    (userNo, advNo, tradeType, priceFloatingRatio, rateFloatingRatio, price, 
                     initAmount, surplusAmount, tradableQuantity, amountAfterEditing, 
                     maxSingleTransAmount, minSingleTransAmount, adCreatedTime, adUpdatedTime, created_at, date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_info["userNo"],
                    ad["advNo"],
                    ad["tradeType"],
                    ad["priceFloatingRatio"],
                    ad["rateFloatingRatio"],
                    ad["price"],
                    ad["initAmount"],
                    ad["surplusAmount"],
                    ad["tradableQuantity"],
                    ad["amountAfterEditing"],
                    ad["maxSingleTransAmount"],
                    ad["minSingleTransAmount"],
                    ad["adCreatedTime"],
                    ad["adUpdatedTime"],
                    current_ist_ts,
                    current_date
                ))
            except sqlite3.IntegrityError:
                # Update if exists
                cursor.execute("""
                    UPDATE sell_ads SET
                    tradeType=?, priceFloatingRatio=?, rateFloatingRatio=?, price=?,
                    initAmount=?, surplusAmount=?, tradableQuantity=?, amountAfterEditing=?,
                    maxSingleTransAmount=?, minSingleTransAmount=?, adCreatedTime=?, adUpdatedTime=?
                    WHERE userNo=? AND advNo=? AND date=?
                """, (
                    ad["tradeType"],
                    ad["priceFloatingRatio"],
                    ad["rateFloatingRatio"],
                    ad["price"],
                    ad["initAmount"],
                    ad["surplusAmount"],
                    ad["tradableQuantity"],
                    ad["amountAfterEditing"],
                    ad["maxSingleTransAmount"],
                    ad["minSingleTransAmount"],
                    ad["adCreatedTime"],
                    ad["adUpdatedTime"],
                    user_info["userNo"],
                    ad["advNo"],
                    current_date
                ))
        
        if sell_data:
            print(f"Inserted/Updated {len(sell_data)} sell ads for {current_date}")
        
        # Insert buy ads with today's date
        for ad in buy_data:
            try:
                cursor.execute("""
                    INSERT INTO buy_ads 
                    (userNo, advNo, tradeType, priceFloatingRatio, rateFloatingRatio, price, 
                     initAmount, surplusAmount, tradableQuantity, amountAfterEditing, 
                     maxSingleTransAmount, minSingleTransAmount, adCreatedTime, adUpdatedTime, created_at, date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_info["userNo"],
                    ad["advNo"],
                    ad["tradeType"],
                    ad["priceFloatingRatio"],
                    ad["rateFloatingRatio"],
                    ad["price"],
                    ad["initAmount"],
                    ad["surplusAmount"],
                    ad["tradableQuantity"],
                    ad["amountAfterEditing"],
                    ad["maxSingleTransAmount"],
                    ad["minSingleTransAmount"],
                    ad["adCreatedTime"],
                    ad["adUpdatedTime"],
                    current_ist_ts,
                    current_date
                ))
            except sqlite3.IntegrityError:
                # Update if exists
                cursor.execute("""
                    UPDATE buy_ads SET
                    tradeType=?, priceFloatingRatio=?, rateFloatingRatio=?, price=?,
                    initAmount=?, surplusAmount=?, tradableQuantity=?, amountAfterEditing=?,
                    maxSingleTransAmount=?, minSingleTransAmount=?, adCreatedTime=?, adUpdatedTime=?
                    WHERE userNo=? AND advNo=? AND date=?
                """, (
                    ad["tradeType"],
                    ad["priceFloatingRatio"],
                    ad["rateFloatingRatio"],
                    ad["price"],
                    ad["initAmount"],
                    ad["surplusAmount"],
                    ad["tradableQuantity"],
                    ad["amountAfterEditing"],
                    ad["maxSingleTransAmount"],
                    ad["minSingleTransAmount"],
                    ad["adCreatedTime"],
                    ad["adUpdatedTime"],
                    user_info["userNo"],
                    ad["advNo"],
                    current_date
                ))
        
        if buy_data:
            print(f"Inserted/Updated {len(buy_data)} buy ads for {current_date}")
        
        # Commit changes
        conn.commit()
        print(f"Saved data to: {db_path.name}")
    finally:
        conn.close()


def save_to_sqlite(user_info, sell_data, buy_data):
    """Save extracted data to both merch_details.db and merchent_details_recent.db"""
    for db_path in (FULL_DB_PATH, RECENT_DB_PATH):
        try:
            _save_to_single_db(db_path, user_info, sell_data, buy_data)
        except Exception as e:
            print(f"Error saving to SQLite ({db_path.name}): {e}")

def fetch_all_users():
    """Fetch details for all users from the users table"""
    try:
        # Connect to binance_merch database to get user numbers
        conn_source = sqlite3.connect(str(BINANCE_MERCH_DB_PATH))
        cursor_source = conn_source.cursor()
        
        # Get all user numbers
        cursor_source.execute("SELECT userNo FROM users")
        users = cursor_source.fetchall()
        conn_source.close()
        
        total_users = len(users)
        print(f"\nFetching details for {total_users} users...")
        print("="*60)
        
        successful = 0   
        failed = 0
        
        for index, (user_no,) in enumerate(users, 1):
            try:
                print(f"[{index}/{total_users}] Fetching details for: {user_no}")
                result = merch_detail(user_no)
                if result[0] is not None:
                    successful += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"  Error: {e}")
                failed += 1
        
        print("\n" + "="*60)
        print(f"Fetch Complete!")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Total: {total_users}")
        print("="*60)
        
    except Exception as e:
        print(f"Error fetching all users: {e}")

# Run for all users
fetch_all_users()

# Or run for a single user
# merch_detail("s5f8776c7001b3c4e9300023ccfb838f5")
