#!/usr/bin/env python3
"""
Chat Backend API - Handles both fine-tuned and base model chat requests
Connects to Azure OpenAI and PostgreSQL database
Serves HTML files to avoid CORS issues
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from openai import AzureOpenAI, OpenAI
import psycopg2
import subprocess
import json
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__, static_folder='.')
CORS(app)

# Azure OpenAI Configuration
API_VERSION = os.getenv('AZURE_OPENAI_API_VERSION', '2025-01-01-preview')

# Fine-Tuned Model Configuration
FINETUNED_CONFIG = {
    "endpoint": os.getenv('AZURE_OPENAI_ENDPOINT'),
    "api_key": os.getenv('AZURE_OPENAI_API_KEY'),
    "model": os.getenv('AZURE_OPENAI_MODEL')
}

# Base Model Configuration - Uses standard OpenAI API
BASE_CONFIG = {
    "api_key": os.getenv('OPENAI_API_KEY'),
    "model": os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
}

# Database Configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'user': os.getenv('DB_USER'),
    'port': int(os.getenv('DB_PORT', 5432)),
    'database': os.getenv('DB_NAME', 'postgres')
}

# Validate required environment variables
required_vars = [
    'AZURE_OPENAI_ENDPOINT',
    'AZURE_OPENAI_API_KEY',
    'AZURE_OPENAI_MODEL',
    'OPENAI_API_KEY',
    'DB_HOST',
    'DB_USER'
]

missing_vars = [var for var in required_vars if not os.getenv(var)]
if missing_vars:
    raise EnvironmentError(
        f"Missing required environment variables: {', '.join(missing_vars)}\n"
        f"Please copy .env.template to .env and fill in your credentials."
    )

# Azure OpenAI clients will be created per request based on model type


def get_azure_client(model_type):
    """
    Get OpenAI client with appropriate configuration based on model type.
    
    Args:
        model_type: 'finetuned' or 'base'
    
    Returns:
        tuple: (client, model_name)
    """
    if model_type == 'finetuned':
        # Use AzureOpenAI client for fine-tuned model
        config = FINETUNED_CONFIG
        client = AzureOpenAI(
            api_key=config["api_key"],
            api_version=API_VERSION,
            azure_endpoint=config["endpoint"]
        )
    else:
        # Use standard OpenAI client for base model
        config = BASE_CONFIG
        client = OpenAI(
            api_key=config["api_key"]
        )
    
    return client, config["model"]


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


def execute_function_call(function_name, arguments):
    """Execute the function call against the database - DYNAMIC HANDLER"""
    try:
        import re
        
        # SMART PARSING: Extract intent and parameters from function name
        original_function = function_name
        
        # Pattern 1: Extract station from function name (e.g., getLateInLAS, showLateATL)
        station_in_name = r'(getLateIn|showLate|lateIn|late)([A-Z]{3})'
        match = re.search(station_in_name, function_name, re.IGNORECASE)
        if match:
            station_code = match.group(2).upper()
            if 'station' not in arguments:
                arguments['station'] = station_code
            function_name = 'get_late_in_records'
        
        # Pattern 2: Extract station from arguments (e.g., "James Rodriguez LAS")
        for key in ['query', 'employee_name', 'name']:
            if key in arguments and isinstance(arguments[key], str):
                text = arguments[key]
                name_station = r'^(.+?)\s+([A-Z]{3})$'
                match = re.search(name_station, text)
                if match:
                    arguments[key] = match.group(1).strip()
                    if 'station' not in arguments:
                        arguments['station'] = match.group(2).upper()
        
        # INTELLIGENT FUNCTION MAPPING based on keywords
        lower_func = function_name.lower()
        
        # Determine intent from function name
        if any(word in lower_func for word in ['show', 'get', 'display', 'list', 'fetch', 'retrieve', 'late']):
            if any(word in lower_func for word in ['minutes', 'mins', 'duration', 'greater', 'less', 'more', 'threshold']):
                function_name = 'filter_by_late_minutes'
            elif any(word in lower_func for word in ['station', 'location']):
                function_name = 'filter_records_by_station'
            elif any(word in lower_func for word in ['employee', 'person', 'worker', 'staff']):
                function_name = 'filter_records_by_employee'
            elif any(word in lower_func for word in ['date', 'time', 'period']):
                function_name = 'filter_records_by_date'
            elif any(word in lower_func for word in ['summary', 'stats', 'statistics', 'overview']):
                function_name = 'get_record_summary'
            elif any(word in lower_func for word in ['history']):
                function_name = 'get_employee_late_history'
            else:
                function_name = 'get_late_in_records'
        
        elif any(word in lower_func for word in ['filter', 'search', 'find']):
            if any(word in lower_func for word in ['station']):
                function_name = 'filter_records_by_station'
            elif any(word in lower_func for word in ['employee', 'name']):
                function_name = 'filter_records_by_employee'
            elif any(word in lower_func for word in ['date']):
                function_name = 'filter_records_by_date'
            else:
                function_name = 'search_records'
        
        elif any(word in lower_func for word in ['approve', 'deny', 'reject', 'submit', 'decision']):
            function_name = 'submit_excuse_decision'
        
        elif any(word in lower_func for word in ['skip', 'pass', 'next']):
            function_name = 'skip_record'
        
        elif any(word in lower_func for word in ['export']):
            function_name = 'export_records'
        
        # If still unknown, try to infer from arguments
        if function_name == original_function or function_name == 'get_late_in_records':
            # Check if employee filtering is needed
            if 'employee_id' in arguments or 'employee_name' in arguments or 'emp_id' in arguments or 'emp_name' in arguments:
                function_name = 'filter_records_by_employee'
            elif 'stations' in arguments and arguments['stations'] != 'ALL':
                function_name = 'filter_records_by_station'
            elif 'start_date' in arguments or 'end_date' in arguments:
                function_name = 'filter_records_by_date'
            elif 'query' in arguments:
                function_name = 'search_records'
            else:
                function_name = 'get_late_in_records'
        
        # Clean up invalid parameters for get_late_in_records
        if function_name == 'get_late_in_records':
            # Remove employee-specific params that don't belong in get_late_in_records
            for key in ['employee_id', 'employee_name', 'emp_id', 'emp_name', 'query']:
                arguments.pop(key, None)
            # Handle stations parameter
            if 'stations' in arguments:
                if arguments['stations'] == 'ALL':
                    arguments.pop('stations', None)
                else:
                    arguments['station'] = arguments.pop('stations')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if function_name == "get_late_in_records":
            return get_late_in_records(cursor, arguments)
        elif function_name == "filter_records_by_station":
            return filter_records_by_station(cursor, arguments)
        elif function_name == "filter_records_by_employee":
            return filter_records_by_employee(cursor, arguments)
        elif function_name == "filter_records_by_date":
            return filter_records_by_date(cursor, arguments)
        elif function_name == "get_record_summary":
            return get_record_summary(cursor, arguments)
        elif function_name == "submit_excuse_decision":
            return submit_excuse_decision(conn, cursor, arguments)
        elif function_name == "get_station_statistics":
            return get_station_statistics(cursor, arguments)
        elif function_name == "skip_record":
            return skip_record(arguments)
        elif function_name == "search_records":
            return search_records(cursor, arguments)
        elif function_name == "get_employee_late_history":
            return get_employee_late_history(cursor, arguments)
        elif function_name == "filter_by_late_minutes":
            return filter_by_late_minutes(cursor, arguments)
        elif function_name == "export_records":
            return {"status": "success", "message": "Export functionality coming soon"}
        else:
            return {"status": "error", "message": f"Unknown function: {function_name}"}
            
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_late_in_records(cursor, args):
    """Get late-in records with optional filters"""
    query = """
        SELECT id, emp_id, emp_name, station, schedule_in, clock_in, 
               late_minutes, excuse, comments, status, created_at
        FROM late_in_exceptions
        WHERE 1=1
    """
    params = []
    
    if args.get('station') and args['station'] != 'ALL':
        query += " AND station = %s"
        params.append(args['station'])
    
    if args.get('persona'):
        query += " AND persona = %s"
        params.append(args['persona'])
    
    if args.get('date_range') == 'last_7_days':
        query += " AND created_at >= NOW() - INTERVAL '7 days'"
    elif args.get('date_range') == 'last_30_days':
        query += " AND created_at >= NOW() - INTERVAL '30 days'"
    
    query += " ORDER BY created_at DESC LIMIT 50"
    
    cursor.execute(query, params)
    columns = [desc[0] for desc in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    # Convert datetime objects to strings
    for record in records:
        for key, value in record.items():
            if isinstance(value, datetime):
                record[key] = value.isoformat()
    
    return {
        "status": "success",
        "total_records": len(records),
        "records": records
    }


def filter_records_by_station(cursor, args):
    """Filter records by station(s)"""
    # Handle multiple parameter formats
    stations = args.get('stations') or args.get('station')
    
    # Convert single station to list
    if isinstance(stations, str):
        stations = [stations]
    
    if not stations:
        return {"status": "error", "message": "No stations provided"}
    
    placeholders = ','.join(['%s'] * len(stations))
    query = f"""
        SELECT id, emp_id, emp_name, station, schedule_in, clock_in, 
               late_minutes, excuse, comments, status, created_at
        FROM late_in_exceptions
        WHERE station IN ({placeholders})
        ORDER BY created_at DESC LIMIT 50
    """
    
    cursor.execute(query, stations)
    columns = [desc[0] for desc in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    for record in records:
        for key, value in record.items():
            if isinstance(value, datetime):
                record[key] = value.isoformat()
    
    return {
        "status": "success",
        "total_records": len(records),
        "stations": stations,
        "records": records
    }


def filter_records_by_employee(cursor, args):
    """Filter records by employee ID or name with optional station filter"""
    query = """
        SELECT id, emp_id, emp_name, station, schedule_in, clock_in, 
               late_minutes, excuse, comments, status, created_at
        FROM late_in_exceptions
        WHERE 1=1
    """
    params = []
    
    # Handle multiple possible parameter names for employee
    employee_id = args.get('employee_id') or args.get('emp_id') or args.get('id')
    employee_name = args.get('employee_name') or args.get('emp_name') or args.get('name') or args.get('query')
    
    if employee_id:
        query += " AND emp_id = %s"
        params.append(employee_id)
    elif employee_name:
        query += " AND emp_name ILIKE %s"
        params.append(f"%{employee_name}%")
    
    # Add station filter if provided
    if args.get('station'):
        query += " AND station = %s"
        params.append(args['station'])
    
    query += " ORDER BY created_at DESC LIMIT 50"
    
    cursor.execute(query, params)
    columns = [desc[0] for desc in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    for record in records:
        for key, value in record.items():
            if isinstance(value, datetime):
                record[key] = value.isoformat()
    
    return {
        "status": "success",
        "total_records": len(records),
        "records": records
    }


def filter_records_by_date(cursor, args):
    """Filter records by date range"""
    start_date = args.get('start_date')
    end_date = args.get('end_date')
    
    query = """
        SELECT id, emp_id, emp_name, station, schedule_in, clock_in, 
               late_minutes, excuse, comments, status, created_at
        FROM late_in_exceptions
        WHERE created_at::date BETWEEN %s AND %s
        ORDER BY created_at DESC LIMIT 50
    """
    
    cursor.execute(query, [start_date, end_date])
    columns = [desc[0] for desc in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    for record in records:
        for key, value in record.items():
            if isinstance(value, datetime):
                record[key] = value.isoformat()
    
    return {
        "status": "success",
        "total_records": len(records),
        "date_range": f"{start_date} to {end_date}",
        "records": records
    }


def get_record_summary(cursor, args):
    """Get summary statistics"""
    query = """
        SELECT 
            COUNT(*) as total_records,
            COUNT(DISTINCT station) as station_count,
            COUNT(CASE WHEN status = 'Pending' THEN 1 END) as pending_count,
            COUNT(CASE WHEN excuse = 'Yes' THEN 1 END) as approved_count,
            COUNT(CASE WHEN excuse = 'No' THEN 1 END) as denied_count
        FROM late_in_exceptions
    """
    
    cursor.execute(query)
    result = cursor.fetchone()
    
    return {
        "status": "success",
        "summary": {
            "total_records": result[0],
            "station_count": result[1],
            "pending_count": result[2],
            "approved_count": result[3],
            "denied_count": result[4]
        }
    }


def submit_excuse_decision(conn, cursor, args):
    """Submit excuse decision (approve/deny)"""
    record_ids = args.get('record_ids', [])
    excuse = args.get('excuse')
    comment = args.get('comment', '')
    updated_by = args.get('updated_by', 'Manager')
    
    if not record_ids or record_ids == ['current']:
        return {"status": "error", "message": "No specific record IDs provided"}
    
    query = """
        UPDATE late_in_exceptions
        SET excuse = %s, comments = %s, updated_by = %s, 
            updated_timestamp = NOW(), status = 'Processed'
        WHERE id = ANY(%s)
    """
    
    cursor.execute(query, [excuse, comment, updated_by, record_ids])
    conn.commit()
    
    return {
        "status": "success",
        "message": f"Updated {cursor.rowcount} record(s)",
        "decision": excuse,
        "comment": comment
    }


def get_station_statistics(cursor, args):
    """Get statistics for a specific station"""
    station = args.get('station')
    
    if not station:
        return {"status": "error", "message": "No station provided"}
    
    query = """
        SELECT 
            COUNT(*) as total_records,
            COUNT(DISTINCT emp_id) as unique_employees,
            AVG(late_minutes) as avg_late_minutes,
            MAX(late_minutes) as max_late_minutes,
            COUNT(CASE WHEN excuse = 'Yes' THEN 1 END) as approved_count,
            COUNT(CASE WHEN excuse = 'No' THEN 1 END) as denied_count,
            COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending_count
        FROM late_in_exceptions
        WHERE station = %s
    """
    
    cursor.execute(query, [station])
    result = cursor.fetchone()
    
    return {
        "status": "success",
        "station": station,
        "statistics": {
            "total_records": result[0],
            "unique_employees": result[1],
            "avg_late_minutes": float(result[2]) if result[2] else 0,
            "max_late_minutes": result[3],
            "approved_count": result[4],
            "denied_count": result[5],
            "pending_count": result[6]
        }
    }


def skip_record(args):
    """Skip current record (placeholder for UI navigation)"""
    return {
        "status": "success",
        "message": "Record skipped",
        "action": "skip"
    }


def search_records(cursor, args):
    """Search records by query string with optional station filter"""
    query_str = args.get('query', '')
    search_field = args.get('search_field', 'employee_name')
    station = args.get('station')
    
    if not query_str:
        return {"status": "error", "message": "No search query provided"}
    
    if search_field == 'employee_name':
        query = """
            SELECT id, emp_id, emp_name, station, schedule_in, clock_in, 
                   late_minutes, excuse, comments, status, created_at
            FROM late_in_exceptions
            WHERE emp_name ILIKE %s
        """
        params = [f'%{query_str}%']
        if station:
            query += " AND station = %s"
            params.append(station)
        query += " ORDER BY created_at DESC LIMIT 50"
        cursor.execute(query, params)
    elif search_field == 'employee_id':
        query = """
            SELECT id, emp_id, emp_name, station, schedule_in, clock_in, 
                   late_minutes, excuse, comments, status, created_at
            FROM late_in_exceptions
            WHERE emp_id = %s
        """
        params = [query_str]
        if station:
            query += " AND station = %s"
            params.append(station)
        query += " ORDER BY created_at DESC LIMIT 50"
        cursor.execute(query, params)
    else:
        return {"status": "error", "message": f"Invalid search field: {search_field}"}
    
    columns = [desc[0] for desc in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    for record in records:
        for key, value in record.items():
            if isinstance(value, datetime):
                record[key] = value.isoformat()
    
    return {
        "status": "success",
        "total_records": len(records),
        "search_query": query_str,
        "search_field": search_field,
        "records": records
    }


def get_employee_late_history(cursor, args):
    """Get late-in history for a specific employee"""
    employee_id = args.get('employee_id')
    days = args.get('days', 30)
    
    if not employee_id:
        return {"status": "error", "message": "No employee ID provided"}
    
    query = """
        SELECT id, emp_id, emp_name, station, schedule_in, clock_in, 
               late_minutes, excuse, comments, status, created_at
        FROM late_in_exceptions
        WHERE emp_id = %s 
        AND created_at >= NOW() - INTERVAL '%s days'
        ORDER BY created_at DESC
    """
    
    cursor.execute(query, [employee_id, days])
    columns = [desc[0] for desc in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    for record in records:
        for key, value in record.items():
            if isinstance(value, datetime):
                record[key] = value.isoformat()
    
    # Calculate statistics
    total_late_minutes = sum(r['late_minutes'] for r in records)
    avg_late_minutes = total_late_minutes / len(records) if records else 0
    
    return {
        "status": "success",
        "employee_id": employee_id,
        "employee_name": records[0]['emp_name'] if records else "Unknown",
        "days": days,
        "total_records": len(records),
        "total_late_minutes": total_late_minutes,
        "avg_late_minutes": round(avg_late_minutes, 2),
        "records": records
    }


def filter_by_late_minutes(cursor, args):
    """Filter records by late minutes threshold"""
    import re
    
    # Extract threshold from arguments
    min_minutes = args.get('min_minutes') or args.get('minimum') or args.get('greater_than')
    max_minutes = args.get('max_minutes') or args.get('maximum') or args.get('less_than')
    threshold = args.get('threshold') or args.get('minutes')
    
    # Try to extract number from text if present
    if not min_minutes and not max_minutes and not threshold:
        # Check all argument values for numbers
        for key, value in args.items():
            if isinstance(value, (int, float)):
                threshold = value
                break
            elif isinstance(value, str):
                numbers = re.findall(r'\d+', value)
                if numbers:
                    threshold = int(numbers[0])
                    break
    
    query = """
        SELECT id, emp_id, emp_name, station, schedule_in, clock_in, 
               late_minutes, excuse, comments, status, created_at
        FROM late_in_exceptions
        WHERE 1=1
    """
    params = []
    
    if min_minutes:
        query += " AND late_minutes >= %s"
        params.append(min_minutes)
    elif threshold:
        # Default to greater than threshold
        query += " AND late_minutes > %s"
        params.append(threshold)
    
    if max_minutes:
        query += " AND late_minutes <= %s"
        params.append(max_minutes)
    
    # Add station filter if provided
    if args.get('station'):
        query += " AND station = %s"
        params.append(args['station'])
    
    query += " ORDER BY late_minutes DESC LIMIT 50"
    
    cursor.execute(query, params)
    columns = [desc[0] for desc in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    for record in records:
        for key, value in record.items():
            if isinstance(value, datetime):
                record[key] = value.isoformat()
    
    return {
        "status": "success",
        "total_records": len(records),
        "filter": {
            "min_minutes": min_minutes or threshold,
            "max_minutes": max_minutes
        },
        "records": records
    }


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat requests for both fine-tuned and base models"""
    try:
        data = request.json
        user_message = data.get('message')
        model_type = data.get('model_type', 'finetuned')  # 'finetuned' or 'base'
        conversation_history = data.get('history', [])
        
        # Get appropriate Azure OpenAI client and model based on type
        client, model = get_azure_client(model_type)
        
        # Build messages
        messages = []
        
        # Add system prompt with domain context
        system_prompt = """You are an AI assistant that converts user requests into JSON function calls for a late-in exception management system.

Available functions:
- get_late_in_records: Get late-in records (optional: station, date_range)
- filter_records_by_employee: Filter by employee name or ID (required: employee_name or employee_id, optional: station)
- filter_records_by_station: Filter by station codes (required: stations as array)
- filter_records_by_date: Filter by date range (required: start_date, end_date)
- filter_by_late_minutes: Filter by late duration (required: min_minutes or threshold, optional: max_minutes, station)
- get_record_summary: Get statistical summary
- submit_excuse_decision: Approve/deny excuse (required: record_ids, excuse, comment)
- search_records: Search by query (required: query, optional: search_field, station)
- get_employee_late_history: Get employee history (required: employee_id, optional: days)

Station codes are 3-letter airport codes (e.g., ATL, LAX, JFK, MIA, LAS, HOU).

Return ONLY a JSON object with "name" and "arguments" fields. Example:
{"name": "filter_records_by_employee", "arguments": {"employee_name": "Emily Davis"}}"""

        messages.append({
            "role": "system",
            "content": system_prompt
        })
        
        # Add conversation history
        messages.extend(conversation_history)
        
        # Add current user message
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        # Call Azure OpenAI
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        assistant_message = response.choices[0].message.content
        
        # Try to parse and execute function call for BOTH models
        function_result = None
        normalized_message = assistant_message
        
        if assistant_message and '{' in assistant_message:
            try:
                # Extract JSON from response (may have markdown code blocks)
                json_str = assistant_message
                if '```json' in json_str:
                    json_str = json_str.split('```json')[1].split('```')[0].strip()
                elif '```' in json_str:
                    json_str = json_str.split('```')[1].split('```')[0].strip()
                
                function_call = json.loads(json_str)
                
                # Handle both formats: {"name": "...", "arguments": {...}} and {"function": "...", "parameters": {...}}
                function_name = function_call.get('name') or function_call.get('function')
                function_args = function_call.get('arguments') or function_call.get('parameters', {})
                
                if function_name:
                    # Normalize to standard format for frontend
                    normalized_message = json.dumps({
                        "name": function_name,
                        "arguments": function_args
                    })
                    
                    # Execute the function
                    function_result = execute_function_call(function_name, function_args)
            except Exception as e:
                print(f"Error parsing function call: {e}")
                pass
        
        return jsonify({
            "status": "success",
            "model": model,
            "model_type": model_type,
            "assistant_message": normalized_message,
            "function_result": function_result
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


# Serve HTML files
@app.route('/')
def index():
    """Serve index page with links to both interfaces"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Late-In Exception Chat</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                margin: 0;
            }
            .container {
                background: white;
                padding: 60px;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                text-align: center;
            }
            h1 { color: #333; margin-bottom: 30px; }
            .links { display: flex; gap: 30px; margin-top: 40px; }
            .link-card {
                flex: 1;
                padding: 30px;
                border-radius: 15px;
                text-decoration: none;
                color: white;
                transition: transform 0.2s;
            }
            .link-card:hover { transform: scale(1.05); }
            .fine-tuned {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            }
            .base {
                background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            }
            .link-card h2 { margin: 0 0 10px 0; font-size: 24px; }
            .link-card p { margin: 0; opacity: 0.9; font-size: 14px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 Late-In Exception Management</h1>
            <p>Choose your chat interface:</p>
            <div class="links">
                <a href="/finetuned" class="link-card fine-tuned">
                    <h2>✨ Fine-Tuned Model</h2>
                    <p>Trained on 1,198 examples</p>
                    <p>95%+ accuracy</p>
                </a>
                <a href="/base" class="link-card base">
                    <h2>🔷 Base Model</h2>
                    <p>GPT-4o-mini</p>
                    <p>General purpose</p>
                </a>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/finetuned')
def finetuned():
    """Serve fine-tuned model interface"""
    return send_from_directory('.', 'finetuned.html')

@app.route('/base')
def base():
    """Serve base model interface"""
    return send_from_directory('.', 'basemodel.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files (CSS, JS)"""
    return send_from_directory('.', path)


if __name__ == '__main__':
    print("🚀 Starting Chat Backend API...")
    print(f"\n📊 Fine-Tuned Model Configuration (AzureOpenAI):")
    print(f"   Endpoint: {FINETUNED_CONFIG['endpoint'][:50]}..." if FINETUNED_CONFIG['endpoint'] else "   Endpoint: Not configured")
    print(f"   Model: {FINETUNED_CONFIG['model']}")
    print(f"\n📊 Base Model Configuration (OpenAI):")
    print(f"   API: Standard OpenAI API")
    print(f"   Model: {BASE_CONFIG['model']}")
    print(f"\n💾 Database: {DB_CONFIG['host']}")
    
    port = int(os.getenv('FLASK_PORT', 5001))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    print(f"\n✅ Server ready at http://localhost:{port}")
    print(f"   📱 Fine-Tuned: http://localhost:{port}/finetuned")
    print(f"   📱 Base Model: http://localhost:{port}/base")
    print(f"   🏥 Health Check: http://localhost:{port}/api/health")
    
    app.run(debug=debug, port=port, host='0.0.0.0')
