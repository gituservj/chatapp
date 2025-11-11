#!/usr/bin/env python3
"""
Script to insert late-in exception records to PostgreSQL database.
Creates sample data for 1 month with different stations and personas.
"""

import psycopg2
import subprocess
from datetime import datetime, timedelta
import random
from typing import List, Dict

# Database configuration
DB_CONFIG = {
    'host': 'chatfinetuneddb.postgres.database.azure.com',
    'user': 'vjharishkumar83@gmail.com',
    'port': 5432,
    'database': 'postgres'
}

# Sample data for generating records
STATIONS = ['ATL', 'LAS', 'HOU', 'DFW', 'ORD', 'LAX', 'JFK', 'MIA']
PERSONAS = ['Station Manager', 'Operations Manager', 'Shift Supervisor', 'Team Lead']

EMPLOYEES = [
    {'emp_id': '8896695', 'emp_name': 'John Doe'},
    {'emp_id': '8896125', 'emp_name': 'Alex Wade'},
    {'emp_id': '8896662', 'emp_name': 'Thomas Client'},
    {'emp_id': '8896677', 'emp_name': 'Adam Williams'},
    {'emp_id': '8896688', 'emp_name': 'Chris Bakker'},
    {'emp_id': '8896689', 'emp_name': 'William Thomas'},
    {'emp_id': '8896701', 'emp_name': 'Sarah Johnson'},
    {'emp_id': '8896702', 'emp_name': 'Michael Brown'},
    {'emp_id': '8896703', 'emp_name': 'Emily Davis'},
    {'emp_id': '8896704', 'emp_name': 'David Miller'},
    {'emp_id': '8896705', 'emp_name': 'Jessica Wilson'},
    {'emp_id': '8896706', 'emp_name': 'Robert Martinez'},
    {'emp_id': '8896707', 'emp_name': 'Jennifer Garcia'},
    {'emp_id': '8896708', 'emp_name': 'James Rodriguez'},
    {'emp_id': '8896709', 'emp_name': 'Linda Anderson'},
]

SCHEDULE_TIMES = [
    '06:00', '06:30', '07:00', '07:30', '08:00', 
    '08:30', '09:00', '09:30', '10:00', '14:00', '15:00'
]


def get_azure_token() -> str:
    """Get Azure access token for PostgreSQL authentication."""
    try:
        result = subprocess.run(
            ['az', 'account', 'get-access-token', 
             '--resource', 'https://ossrdbms-aad.database.windows.net',
             '--query', 'accessToken', '--output', 'tsv'],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error getting Azure token: {e}")
        raise


def create_connection():
    """Create database connection with Azure AD authentication."""
    password = get_azure_token()
    
    conn = psycopg2.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=password,
        port=DB_CONFIG['port'],
        database=DB_CONFIG['database'],
        sslmode='require'
    )
    return conn


def create_table(conn):
    """Create the late_in_exceptions table if it doesn't exist."""
    create_table_query = """
    CREATE TABLE IF NOT EXISTS late_in_exceptions (
        id SERIAL PRIMARY KEY,
        emp_id VARCHAR(20) NOT NULL,
        emp_name VARCHAR(100) NOT NULL,
        station VARCHAR(10) NOT NULL,
        persona VARCHAR(50) NOT NULL,
        schedule_in TIMESTAMP NOT NULL,
        schedule_out TIMESTAMP NOT NULL,
        clock_in TIMESTAMP NOT NULL,
        clock_out TIMESTAMP,
        late_minutes INTEGER,
        excuse VARCHAR(3) DEFAULT NULL,
        comments TEXT DEFAULT NULL,
        status VARCHAR(20) DEFAULT NULL,
        updated_by VARCHAR(100) DEFAULT NULL,
        updated_timestamp TIMESTAMP DEFAULT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT check_excuse CHECK (excuse IN ('Yes', 'No', NULL)),
        CONSTRAINT check_status CHECK (status IN ('In Progress', 'Resolved', 'Pending', NULL))
    );
    
    CREATE INDEX IF NOT EXISTS idx_emp_id ON late_in_exceptions(emp_id);
    CREATE INDEX IF NOT EXISTS idx_station ON late_in_exceptions(station);
    CREATE INDEX IF NOT EXISTS idx_schedule_in ON late_in_exceptions(schedule_in);
    CREATE INDEX IF NOT EXISTS idx_status ON late_in_exceptions(status);
    """
    
    cursor = conn.cursor()
    cursor.execute(create_table_query)
    conn.commit()
    cursor.close()
    print("✓ Table 'late_in_exceptions' created/verified successfully")


def generate_records(num_days: int = 30) -> List[Dict]:
    """Generate sample late-in exception records for the specified number of days."""
    records = []
    start_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Generate records for each day
    for day_offset in range(num_days):
        current_date = start_date + timedelta(days=day_offset)
        
        # Skip weekends (optional - remove if you want weekend records)
        if current_date.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
            continue
        
        # Generate 3-8 random late-in exceptions per day
        num_records = random.randint(3, 8)
        
        for _ in range(num_records):
            employee = random.choice(EMPLOYEES)
            station = random.choice(STATIONS)
            persona = random.choice(PERSONAS)
            schedule_time = random.choice(SCHEDULE_TIMES)
            
            # Parse schedule time
            hour, minute = map(int, schedule_time.split(':'))
            schedule_in = current_date.replace(hour=hour, minute=minute)
            schedule_out = schedule_in + timedelta(hours=8)  # 8-hour shift
            
            # Generate late clock-in (5-60 minutes late)
            late_minutes = random.randint(5, 60)
            clock_in = schedule_in + timedelta(minutes=late_minutes)
            
            # Clock out time (may vary slightly)
            clock_out_variance = random.randint(-15, 30)
            clock_out = schedule_out + timedelta(minutes=clock_out_variance)
            
            record = {
                'emp_id': employee['emp_id'],
                'emp_name': employee['emp_name'],
                'station': station,
                'persona': persona,
                'schedule_in': schedule_in,
                'schedule_out': schedule_out,
                'clock_in': clock_in,
                'clock_out': clock_out,
                'late_minutes': late_minutes,
                'excuse': None,  # Will be updated from chat
                'comments': None,  # Will be updated from chat
                'status': None,  # Will be updated to 'In Progress' when processed
                'updated_by': None,
                'updated_timestamp': None
            }
            
            records.append(record)
    
    return records


def insert_records(conn, records: List[Dict]):
    """Insert records into the database."""
    insert_query = """
    INSERT INTO late_in_exceptions (
        emp_id, emp_name, station, persona,
        schedule_in, schedule_out, clock_in, clock_out,
        late_minutes, excuse, comments, status, updated_by, updated_timestamp
    ) VALUES (
        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
    )
    """
    
    cursor = conn.cursor()
    
    for record in records:
        cursor.execute(insert_query, (
            record['emp_id'],
            record['emp_name'],
            record['station'],
            record['persona'],
            record['schedule_in'],
            record['schedule_out'],
            record['clock_in'],
            record['clock_out'],
            record['late_minutes'],
            record['excuse'],
            record['comments'],
            record['status'],
            record['updated_by'],
            record['updated_timestamp']
        ))
    
    conn.commit()
    cursor.close()
    print(f"✓ Successfully inserted {len(records)} records")


def display_summary(conn):
    """Display summary of inserted records."""
    cursor = conn.cursor()
    
    # Total records
    cursor.execute("SELECT COUNT(*) FROM late_in_exceptions")
    total = cursor.fetchone()[0]
    
    # Records by station
    cursor.execute("""
        SELECT station, COUNT(*) as count 
        FROM late_in_exceptions 
        GROUP BY station 
        ORDER BY count DESC
    """)
    station_counts = cursor.fetchall()
    
    # Records by persona
    cursor.execute("""
        SELECT persona, COUNT(*) as count 
        FROM late_in_exceptions 
        GROUP BY persona 
        ORDER BY count DESC
    """)
    persona_counts = cursor.fetchall()
    
    # Date range
    cursor.execute("""
        SELECT MIN(schedule_in)::date, MAX(schedule_in)::date 
        FROM late_in_exceptions
    """)
    date_range = cursor.fetchone()
    
    cursor.close()
    
    print("\n" + "="*60)
    print("DATABASE SUMMARY")
    print("="*60)
    print(f"Total Records: {total}")
    print(f"Date Range: {date_range[0]} to {date_range[1]}")
    print(f"\nRecords by Station:")
    for station, count in station_counts:
        print(f"  {station}: {count}")
    print(f"\nRecords by Persona:")
    for persona, count in persona_counts:
        print(f"  {persona}: {count}")
    print("="*60)


def main():
    """Main execution function."""
    print("Starting Late-In Exception Records Insertion...")
    print("-" * 60)
    
    try:
        # Create database connection
        print("Connecting to PostgreSQL database...")
        conn = create_connection()
        print("✓ Connected successfully")
        
        # Create table
        create_table(conn)
        
        # Generate records for 30 days
        print(f"\nGenerating records for 30 days...")
        records = generate_records(num_days=30)
        print(f"✓ Generated {len(records)} records")
        
        # Insert records
        print("\nInserting records into database...")
        insert_records(conn, records)
        
        # Display summary
        display_summary(conn)
        
        # Close connection
        conn.close()
        print("\n✓ Database connection closed")
        print("\nProcess completed successfully!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


if __name__ == "__main__":
    main()
