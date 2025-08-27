import os
from dotenv import load_dotenv
import psycopg2

# Load environment variables
load_dotenv()

# Print environment variables to verify they're loaded
print("Environment variables:")
print(f"PG_HOST: {os.getenv('PG_HOST')}")
print(f"PG_PORT: {os.getenv('PG_PORT')}")
print(f"PG_DB: {os.getenv('PG_DB')}")
print(f"PG_USER: {os.getenv('PG_USER')}")
print(f"PG_PASS: {os.getenv('PG_PASS')}")
print(f"PG_SSLMODE: {os.getenv('PG_SSLMODE')}")

# Try to connect
try:
    connection = psycopg2.connect(
        host=os.getenv('PG_HOST'),
        port=os.getenv('PG_PORT'),
        database=os.getenv('PG_DB'),
        user=os.getenv('PG_USER'),
        password=os.getenv('PG_PASS'),
        sslmode=os.getenv('PG_SSLMODE')
    )
    print("✅ Connection successful!")
    
    cursor = connection.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()
    print(f"Database version: {version[0]}")
    
    cursor.close()
    connection.close()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
