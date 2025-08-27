import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class DatabaseConnection:
    def __init__(self):
        self.connection = None
        self.cursor = None
        
    def connect(self):
        """Establish connection to TimescaleDB"""
        try:
            self.connection = psycopg2.connect(
                host=os.getenv('PG_HOST'),
                port=os.getenv('PG_PORT'),
                database=os.getenv('PG_DB'),
                user=os.getenv('PG_USER'),
                password=os.getenv('PG_PASS'),
                sslmode=os.getenv('PG_SSLMODE')
            )
            self.cursor = self.connection.cursor(cursor_factory=RealDictCursor)
            print("✅ Successfully connected to TimescaleDB!")
            return True
        except Exception as e:
            print(f"❌ Error connecting to database: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            print("🔌 Database connection closed.")
    
    def execute_query(self, query, params=None):
        """Execute a query and return results"""
        try:
            if not self.connection or self.connection.closed:
                self.connect()
            
            self.cursor.execute(query, params)
            
            # Check if it's a SELECT query
            if self.cursor.description:
                results = self.cursor.fetchall()
                return results
            else:
                self.connection.commit()
                return self.cursor.rowcount
                
        except Exception as e:
            print(f"❌ Error executing query: {e}")
            if self.connection:
                self.connection.rollback()
            return None
    
    def execute_many(self, query, params_list, page_size=500):
        """Execute the same query with multiple parameter sets"""
        try:
            if not self.connection or self.connection.closed:
                self.connect()
            
            from psycopg2.extras import execute_batch
            execute_batch(self.cursor, query, params_list, page_size=page_size)
            self.connection.commit()
            return len(params_list)
            
        except Exception as e:
            print(f"❌ Error executing batch query: {e}")
            if self.connection:
                self.connection.rollback()
            return None
    
    def get_table_info(self, table_name):
        """Get information about a specific table"""
        query = """
        SELECT column_name, data_type, is_nullable, column_default
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position;
        """
        return self.execute_query(query, (table_name,))
    
    def list_tables(self):
        """List all tables in the database"""
        query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name;
        """
        return self.execute_query(query)

# Convenience function for quick database operations
def get_db_connection():
    """Get a database connection instance"""
    return DatabaseConnection()

# Example usage
if __name__ == "__main__":
    # Test the connection
    db = get_db_connection()
    
    if db.connect():
        # Test a simple query
        result = db.execute_query("SELECT version();")
        if result:
            print("Database version:", result[0]['version'])
        
        # List all tables
        tables = db.list_tables()
        if tables:
            print("\nAvailable tables:")
            for table in tables:
                print(f"  - {table['table_name']}")
        
        db.disconnect()
