import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import logging
import os
from datetime import datetime
from sqlalchemy import create_engine

# Setup logging
logging.basicConfig(filename='ipl_analysis.log', level=logging.INFO,
                    format='%(asctime)s:%(levelname)s:%(message)s')

# Custom Exception
class IPLDataException(Exception):
    pass

# Connect to MySQL
def connect_mysql():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",         
            password="mysql@111",  
            database="ipl_db"
        )
        logging.info("Connected to MySQL successfully.")
        return conn
    except mysql.connector.Error as err:
        logging.error("Database connection failed: %s", err)
        raise IPLDataException("Failed to connect to database")

# Load and Clean CSV
def load_clean_csv():
    try:
        matches_df = pd.read_csv(r'../data/matches.csv')
        deliveries_df = pd.read_csv(r'../data/deliveries.csv')

        print("CSV files loaded successfully.")
        return matches_df, deliveries_df

    except Exception as e:
        print("IPL Error: Failed to load CSVs")
        print("Error details:", e)
        return None, None

# Create Tables
def create_tables(cursor):
    try:
        cursor.execute("CREATE DATABASE IF NOT EXISTS ipl_db")
        cursor.execute("USE ipl_db")

        cursor.execute("""CREATE TABLE IF NOT EXISTS matches (
            id INT PRIMARY KEY,
            season INT,
            city VARCHAR(100),
            date DATE,
            team1 VARCHAR(100),
            team2 VARCHAR(100),
            toss_winner VARCHAR(100),
            toss_decision VARCHAR(10),
            result VARCHAR(20),
            dl_applied INT,
            winner VARCHAR(100),
            win_by_runs INT,
            win_by_wickets INT,
            player_of_match VARCHAR(100),
            venue VARCHAR(200),
            umpire1 VARCHAR(100),
            umpire2 VARCHAR(100),
            umpire3 VARCHAR(100)
        );""")

        cursor.execute("""CREATE TABLE IF NOT EXISTS deliveries (
            match_id INT,
            inning INT,
            batting_team VARCHAR(100),
            bowling_team VARCHAR(100),
            `over` INT,
            ball INT,
            batsman VARCHAR(100),
            non_striker VARCHAR(100),
            bowler VARCHAR(100),
            is_super_over INT,
            wide_runs INT,
            bye_runs INT,
            legbye_runs INT,
            noball_runs INT,
            penalty_runs INT,
            batsman_runs INT,
            extra_runs INT,
            total_runs INT,
            player_dismissed VARCHAR(100),
            dismissal_kind VARCHAR(100),
            fielder VARCHAR(100)
        );""")

        logging.info("Tables created successfully.")
        print(" Tables created successfully.")
    except Exception as e:
        logging.error("Table creation failed: %s", e)
        print("Error details:", e)
        raise IPLDataException("Failed to create tables")

# Insert Data to MySQL
def insert_data(matches, deliveries, cursor, conn):
    try:
        print(" Inserting matches data...")
        for row in matches.itertuples(index=False):
            cursor.execute("""
                INSERT IGNORE INTO matches (
                    id, season, city, date, team1, team2, toss_winner,
                    toss_decision, result, dl_applied, winner, win_by_runs,
                    win_by_wickets, player_of_match, venue, umpire1, umpire2, umpire3
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, tuple(row))

        print(" Inserting deliveries data...")
        for row in deliveries.itertuples(index=False):
            cursor.execute("""
                INSERT INTO deliveries (
                    match_id, inning, batting_team, bowling_team, `over`, ball, batsman,
                    non_striker, bowler, is_super_over, wide_runs, bye_runs,
                    legbye_runs, noball_runs, penalty_runs, batsman_runs,
                    extra_runs, total_runs, player_dismissed, dismissal_kind, fielder
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, tuple(row))

        conn.commit()
        logging.info("Data inserted into MySQL successfully.")
        print(" Data inserted successfully.")
    except Exception as e:
        logging.error("Data insertion failed: %s", e)
        print("Error details:", e)
        raise IPLDataException("Failed to insert data")

def menu():
    conn = connect_mysql()
    cursor = conn.cursor()
    create_tables(cursor)
    matches, deliveries = load_clean_csv()
    if matches is None or deliveries is None:
        print("Error: CSV loading failed. Exiting.")
        exit()
    insert_data(matches, deliveries, cursor, conn)

    while True:
        print("\n---- IPL Team Performance Menu ----")
        print("1. Team-wise Total Wins")
        print("2. Season-wise Wins")
        print("3. Toss Decision Stats")
        print("4. Most Successful Team")
        print("5. Most Wickets in an Inning")
        print("6. Most Runs by a Player")
        print("7. Match Winners by Venue")
        print("8. Boundary Analysis (4s & 6s)")
        print("9. Save all Reports")
        print("10. Visualize Wins")
        print("11. Exit")

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                query = """SELECT winner AS team, COUNT(*) AS wins FROM matches GROUP BY winner ORDER BY wins DESC"""
                df = pd.read_sql(query, conn)
                if 'team' in df.columns:
                    df['team'] = df['team'].fillna('').astype(str).str.ljust(30)
                print(df.to_string(index=False))

            elif choice == "2":
                query = """SELECT season, winner AS team, COUNT(*) AS wins FROM matches GROUP BY season, winner ORDER BY season"""
                df = pd.read_sql(query, conn)
                if 'team' in df.columns:
                    df['team'] = df['team'].fillna('').astype(str).str.ljust(30)
                print(df.to_string(index=False))

            elif choice == "3":
                query = """SELECT toss_decision, COUNT(*) AS count FROM matches GROUP BY toss_decision"""
                df = pd.read_sql(query, conn)
                if 'toss_decision' in df.columns:
                    df['toss_decision'] = df['toss_decision'].fillna('').astype(str).str.ljust(30)
                print(df.to_string(index=False))

            elif choice == "4":
                query = """SELECT winner AS team, COUNT(*) AS total_wins FROM matches GROUP BY winner ORDER BY total_wins DESC LIMIT 1"""
                df = pd.read_sql(query, conn)
                if 'team' in df.columns:
                    df['team'] = df['team'].fillna('').astype(str).str.ljust(30)
                print(df.to_string(index=False))

            elif choice == "5":
                query = """SELECT bowler, COUNT(player_dismissed) AS wickets FROM deliveries 
                           WHERE player_dismissed IS NOT NULL GROUP BY bowler ORDER BY wickets DESC LIMIT 10"""
                df = pd.read_sql(query, conn)
                print(df.to_string(index=False))

            elif choice == "6":
                query = """SELECT batsman, SUM(batsman_runs) AS runs FROM deliveries GROUP BY batsman ORDER BY runs DESC LIMIT 10"""
                df = pd.read_sql(query, conn)
                print(df.to_string(index=False))

            elif choice == "7":
                query = """SELECT venue, winner, COUNT(*) AS wins FROM matches GROUP BY venue, winner ORDER BY wins DESC LIMIT 10"""
                df = pd.read_sql(query, conn)
                print(df.to_string(index=False))

            elif choice == "8":
                query = """SELECT batsman, 
                                  SUM(CASE WHEN batsman_runs=4 THEN 1 ELSE 0 END) AS Fours,
                                  SUM(CASE WHEN batsman_runs=6 THEN 1 ELSE 0 END) AS Sixes 
                           FROM deliveries GROUP BY batsman ORDER BY Fours DESC LIMIT 10"""
                df = pd.read_sql(query, conn)
                print(df.to_string(index=False))

            elif choice == "9":
                for name, sql in {
                    "team_wins": """SELECT winner AS team, COUNT(*) AS wins FROM matches GROUP BY winner""",
                    "season_wins": """SELECT season, winner, COUNT(*) FROM matches GROUP BY season, winner""",
                }.items():
                    df = pd.read_sql(sql, conn)
                    df.to_csv(f"output/{name}.csv", index=False)
                    logging.info(f"Report saved: {name}.csv")

                print("Reports saved successfully.")

            elif choice == "10":
                try:
                    if not os.path.exists("output"):
                        os.makedirs("output")

                    df = pd.read_sql_query("""
                        SELECT winner AS team, COUNT(*) AS wins
                        FROM matches
                        WHERE winner IS NOT NULL
                        GROUP BY winner
                        ORDER BY wins DESC
                    """, conn)

                    if df.empty:
                        print("No data to display.")
                    else:
                        df = df[df['team'].notnull()]
                        df = df.sort_values(by='wins', ascending=True)  # Ascending for horizontal bar

                        plt.figure(figsize=(10, 7))
                        bars = plt.barh(df['team'], df['wins'], color='skyblue')
                        plt.xlabel("Total Wins", fontsize=12)
                        plt.title("IPL Team-wise Win Distribution", fontsize=14)
                        plt.tight_layout()

                        for bar in bars:
                            plt.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                                     str(int(bar.get_width())), va='center', fontsize=10)

                        plt.savefig("output/team_wins_bar_chart.png")
                        plt.show()
                        print("Bar chart saved and displayed.")

                except Exception as e:
                    print("Error in Option 10:", e)
                    logging.error("Option 10 failed: %s", e)

            elif choice == "11":
                print("Exiting...")
                break

            else:
                print("Invalid option. Try again.")

        except IPLDataException as e:
            print("Error:", e)

    cursor.close()
    conn.close()
# Run Program
if __name__ == "__main__":
    try:
        if not os.path.exists('output'):
            os.makedirs('output')
        menu()
    except IPLDataException as e:
        print("IPL Error:", e)
    except Exception as e:
        print("Unexpected error occurred.")
        print("Error details:", e)