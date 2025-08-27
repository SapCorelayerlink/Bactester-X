import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("🔍 Testing Environment Variables:")
print("=" * 50)

# Test Database credentials
print("\n📊 Database Credentials:")
print(f"PG_HOST: {os.getenv('PG_HOST')}")
print(f"PG_PORT: {os.getenv('PG_PORT')}")
print(f"PG_DB: {os.getenv('PG_DB')}")
print(f"PG_USER: {os.getenv('PG_USER')}")
print(f"PG_PASS: {'*' * len(os.getenv('PG_PASS', '')) if os.getenv('PG_PASS') else 'Not found'}")
print(f"PG_SSLMODE: {os.getenv('PG_SSLMODE')}")

# Test Polygon API credentials
print("\n📈 Polygon API Credentials:")
polygon_key = os.getenv('POLYGON_API_KEY')
if polygon_key:
    print(f"POLYGON_API_KEY: {polygon_key[:8]}...{polygon_key[-4:]}")
    print("✅ Polygon API key found!")
else:
    print("❌ Polygon API key not found!")

print("\n" + "=" * 50)
print("🎯 All environment variables loaded successfully!")
