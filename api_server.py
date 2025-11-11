#!/usr/bin/env python3
"""
Flask API server to fetch late-in exception records from PostgreSQL.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
import subprocess
from datetime import datetime

app = Flask(__name__)
# Enable CORS for all origins with all methods
CORS(app, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Database configuration
DB_CONFIG = {
    'host': 'chatfinetuneddb.postgres.database.azure.com',
    'user': 'vjharishkumar83@gmail.com',
    'port': 5432,
    'database': 'postgres'
}


def get_azure_token():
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


def get_db_connection():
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


@app.route('/api/late-in-exceptions', methods=['GET'])
def get_late_in_exceptions():
    """Fetch late-in exception records with optional filters."""
    try:
        # Get query parameters for filtering
        station = request.args.get('station')
        persona = request.args.get('persona')
        emp_id = request.args.get('emp_id')
        status = request.args.get('status')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        
        # Build SQL query with filters
        query = """
            SELECT 
                id,
                emp_id,
                emp_name,
                station,
                persona,
                schedule_in,
                schedule_out,
                clock_in,
                clock_out,
                late_minutes,
                excuse,
                comments,
                status,
                updated_by,
                updated_timestamp,
                created_at
            FROM late_in_exceptions
            WHERE 1=1
        """
        
        params = []
        
        if station:
            query += " AND station = %s"
            params.append(station)
        
        if persona:
            query += " AND persona = %s"
            params.append(persona)
        
        if emp_id:
            query += " AND emp_id = %s"
            params.append(emp_id)
        
        if status:
            if status.lower() == 'pending':
                query += " AND status IS NULL"
            else:
                query += " AND status = %s"
                params.append(status)
        
        if date_from:
            query += " AND schedule_in >= %s"
            params.append(date_from)
        
        if date_to:
            query += " AND schedule_in <= %s"
            params.append(date_to)
        
        query += " ORDER BY schedule_in DESC"
        
        # Execute query
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        
        # Fetch results
        columns = [desc[0] for desc in cursor.description]
        results = []
        
        for row in cursor.fetchall():
            record = {}
            for i, col in enumerate(columns):
                value = row[i]
                # Convert datetime objects to ISO format strings
                if isinstance(value, datetime):
                    value = value.isoformat()
                record[col] = value
            results.append(record)
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'count': len(results),
            'data': results
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/filters', methods=['GET'])
def get_filter_options():
    """Get available filter options (stations, personas, etc.)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get unique stations
        cursor.execute("SELECT DISTINCT station FROM late_in_exceptions ORDER BY station")
        stations = [row[0] for row in cursor.fetchall()]
        
        # Get unique personas
        cursor.execute("SELECT DISTINCT persona FROM late_in_exceptions ORDER BY persona")
        personas = [row[0] for row in cursor.fetchall()]
        
        # Get unique statuses
        cursor.execute("SELECT DISTINCT status FROM late_in_exceptions WHERE status IS NOT NULL ORDER BY status")
        statuses = [row[0] for row in cursor.fetchall()]
        statuses.insert(0, 'Pending')  # Add Pending for NULL status
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'filters': {
                'stations': stations,
                'personas': personas,
                'statuses': statuses
            }
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/update-record/<int:record_id>', methods=['PUT'])
def update_record(record_id):
    """Update a late-in exception record."""
    try:
        data = request.json
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build update query
        update_fields = []
        params = []
        
        if 'excuse' in data:
            update_fields.append("excuse = %s")
            params.append(data['excuse'])
        
        if 'comments' in data:
            update_fields.append("comments = %s")
            params.append(data['comments'])
        
        if 'status' in data:
            update_fields.append("status = %s")
            params.append(data['status'])
        
        if 'updated_by' in data:
            update_fields.append("updated_by = %s")
            params.append(data['updated_by'])
        
        # Always update timestamp
        update_fields.append("updated_timestamp = CURRENT_TIMESTAMP")
        
        if not update_fields:
            return jsonify({
                'success': False,
                'error': 'No fields to update'
            }), 400
        
        query = f"UPDATE late_in_exceptions SET {', '.join(update_fields)} WHERE id = %s"
        params.append(record_id)
        
        cursor.execute(query, params)
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Record updated successfully'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("Starting Flask API server...")
    print("API will be available at: http://localhost:5001")
    app.run(debug=True, port=5001, host='127.0.0.1')
