import pymysql
from reset_database import db_config

def check_tables():
    """Check tables in the database"""
    try:
        # Connect to the database
        connection = pymysql.connect(**db_config)
        cursor = connection.cursor()
        
        # Show tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print("Tables in database:")
        for table in tables:
            print(f"- {table[0]}")
            
        # Check if there are any records in users table
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        print(f"\nNumber of users: {user_count}")
        
        connection.close()
        
    except Exception as e:
        print(f"Error checking tables: {e}")

if __name__ == "__main__":
    check_tables()