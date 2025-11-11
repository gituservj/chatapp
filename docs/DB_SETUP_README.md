# Late-In Exception Records Database Setup

## Overview
This script creates and populates a PostgreSQL database table with late-in exception records for employee attendance tracking.

## Database Schema

### Table: `late_in_exceptions`

| Column | Type | Description |
|--------|------|-------------|
| id | SERIAL | Primary key (auto-increment) |
| emp_id | VARCHAR(20) | Employee ID |
| emp_name | VARCHAR(100) | Employee name |
| station | VARCHAR(10) | Station code (ATL, LAS, HOU, etc.) |
| persona | VARCHAR(50) | User role (Station Manager, etc.) |
| schedule_in | TIMESTAMP | Scheduled clock-in time |
| schedule_out | TIMESTAMP | Scheduled clock-out time |
| clock_in | TIMESTAMP | Actual clock-in time |
| clock_out | TIMESTAMP | Actual clock-out time |
| late_minutes | INTEGER | Minutes late |
| excuse | VARCHAR(3) | Excuse status (Yes/No) - Updated from chat |
| comments | TEXT | Comments - Updated from chat |
| status | VARCHAR(20) | Status (In Progress/Resolved/Pending) - Updated from chat |
| updated_by | VARCHAR(100) | User who updated the record |
| updated_timestamp | TIMESTAMP | When the record was last updated |
| created_at | TIMESTAMP | Record creation timestamp |

## Prerequisites

1. **Azure CLI** - Must be installed and authenticated
   ```bash
   az login
   ```

2. **Python 3.7+** - Required to run the script

3. **PostgreSQL Access** - Ensure you have access to the Azure PostgreSQL database

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Run the Script

```bash
python insert_late_in_exceptions.py
```

The script will:
1. Authenticate with Azure AD to get a PostgreSQL access token
2. Create the `late_in_exceptions` table (if it doesn't exist)
3. Generate sample records for 30 days (excluding weekends)
4. Insert records with various stations and personas
5. Display a summary of inserted records

### Sample Data Generated

- **Time Period**: 30 days from current date
- **Stations**: ATL, LAS, HOU, DFW, ORD, LAX, JFK, MIA
- **Personas**: Station Manager, Operations Manager, Shift Supervisor, Team Lead
- **Records per Day**: 3-8 random late-in exceptions (weekdays only)
- **Late Duration**: 5-60 minutes

### Fields Updated from Chat

The following fields are initially NULL and will be updated through the chatbot:

- `excuse` - Set to "Yes" or "No" when employee provides excuse
- `comments` - Additional notes or reasons
- `status` - Changes to "In Progress" when being processed, then "Resolved" or "Pending"
- `updated_by` - Username/email of person updating the record
- `updated_timestamp` - Automatically set when record is updated

## Database Connection

The script uses Azure AD authentication with the following configuration:

```
Host: chatfinetuneddb.postgres.database.azure.com
User: vjharishkumar83@gmail.com
Port: 5432
Database: postgres
```

## Example Queries

### View all late-in exceptions
```sql
SELECT * FROM late_in_exceptions 
ORDER BY schedule_in DESC 
LIMIT 10;
```

### View pending exceptions (not yet processed)
```sql
SELECT emp_id, emp_name, station, schedule_in, clock_in, late_minutes
FROM late_in_exceptions 
WHERE status IS NULL
ORDER BY schedule_in DESC;
```

### View exceptions by station
```sql
SELECT station, COUNT(*) as total_exceptions
FROM late_in_exceptions 
GROUP BY station 
ORDER BY total_exceptions DESC;
```

### Update record from chat (example)
```sql
UPDATE late_in_exceptions 
SET excuse = 'Yes',
    comments = 'Traffic accident on highway',
    status = 'In Progress',
    updated_by = 'station_manager@example.com',
    updated_timestamp = CURRENT_TIMESTAMP
WHERE id = 1;
```

## Troubleshooting

### Azure Authentication Issues
If you get authentication errors:
```bash
# Re-login to Azure
az login

# Verify your account
az account show
```

### Connection Issues
- Ensure your IP is whitelisted in Azure PostgreSQL firewall rules
- Verify SSL/TLS is enabled (script uses `sslmode='require'`)

### Permission Issues
- Ensure your Azure account has appropriate permissions to create tables and insert data

## Customization

### Modify Number of Days
Edit the `main()` function:
```python
records = generate_records(num_days=60)  # Change to 60 days
```

### Add More Stations
Edit the `STATIONS` list:
```python
STATIONS = ['ATL', 'LAS', 'HOU', 'YOUR_STATION']
```

### Add More Employees
Edit the `EMPLOYEES` list to add more employee records.

## Notes

- Records are generated for weekdays only (Monday-Friday)
- Late duration is randomly generated between 5-60 minutes
- Clock-out times may vary slightly from scheduled time (-15 to +30 minutes)
- All timestamps are stored in the database's timezone
