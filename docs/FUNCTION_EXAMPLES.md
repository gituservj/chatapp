# Function Call Examples

Complete examples of all 15 API functions with sample utterances and expected function calls.

---

## 1. get_late_in_records

**Description**: Retrieve late-in exception records for a specific user, station, or date range.

### Example 1: Today's Records
**Utterance**: "Show me all late-in records for today"

**Function Call**:
```json
{
  "name": "get_late_in_records",
  "arguments": {
    "user_name": "Manager",
    "date_range": "today"
  }
}
```

### Example 2: Specific Station
**Utterance**: "I need to see late arrivals at Las Vegas station"

**Function Call**:
```json
{
  "name": "get_late_in_records",
  "arguments": {
    "user_name": "Manager",
    "station": "LAS"
  }
}
```

### Example 3: By Persona
**Utterance**: "Show late-in records for Station Manager persona"

**Function Call**:
```json
{
  "name": "get_late_in_records",
  "arguments": {
    "user_name": "Manager",
    "persona": "Station Manager"
  }
}
```

---

## 2. get_record_summary

**Description**: Get a summary of late-in records including total count, stations affected, and date range.

### Example 1: Overall Summary
**Utterance**: "Get me a summary of all late-in records"

**Function Call**:
```json
{
  "name": "get_record_summary",
  "arguments": {
    "user_name": "Manager"
  }
}
```

### Example 2: Station-Specific
**Utterance**: "Give me a summary for Houston station"

**Function Call**:
```json
{
  "name": "get_record_summary",
  "arguments": {
    "user_name": "Manager",
    "station": "HOU"
  }
}
```

---

## 3. submit_excuse_decision

**Description**: Submit an excuse decision (Yes/No) for one or more late-in records with comments.

### Example 1: Approve with Reason
**Utterance**: "I want to excuse record ID 12345 because the employee had a medical emergency"

**Function Call**:
```json
{
  "name": "submit_excuse_decision",
  "arguments": {
    "record_ids": ["12345"],
    "excuse": "Yes",
    "comment": "Medical emergency",
    "updated_by": "Manager"
  }
}
```

### Example 2: Deny with Reason
**Utterance**: "Deny this record - repeated offense"

**Function Call**:
```json
{
  "name": "submit_excuse_decision",
  "arguments": {
    "record_ids": ["current"],
    "excuse": "No",
    "comment": "Repeated offense",
    "updated_by": "Manager"
  }
}
```

---

## 4. filter_records_by_station

**Description**: Filter late-in records by one or more stations.

### Example 1: Multiple Stations
**Utterance**: "Show me late records from Atlanta and Houston"

**Function Call**:
```json
{
  "name": "filter_records_by_station",
  "arguments": {
    "stations": ["ATL", "HOU"]
  }
}
```

### Example 2: Single Station
**Utterance**: "Filter records for Atlanta station only"

**Function Call**:
```json
{
  "name": "filter_records_by_station",
  "arguments": {
    "stations": ["ATL"]
  }
}
```

---

## 5. filter_records_by_employee

**Description**: Filter late-in records by employee ID or name.

### Example 1: By Name
**Utterance**: "Find records for John Doe"

**Function Call**:
```json
{
  "name": "filter_records_by_employee",
  "arguments": {
    "employee_name": "John Doe"
  }
}
```

### Example 2: By ID
**Utterance**: "Search for employee ID 8896125"

**Function Call**:
```json
{
  "name": "filter_records_by_employee",
  "arguments": {
    "employee_id": "8896125"
  }
}
```

---

## 6. filter_records_by_date

**Description**: Filter late-in records by specific date or date range.

### Example 1: Date Range
**Utterance**: "Show me all late arrivals for November 2024"

**Function Call**:
```json
{
  "name": "filter_records_by_date",
  "arguments": {
    "start_date": "2024-11-01",
    "end_date": "2024-11-30"
  }
}
```

### Example 2: Specific Day
**Utterance**: "Show me late-ins from yesterday"

**Function Call**:
```json
{
  "name": "filter_records_by_date",
  "arguments": {
    "start_date": "2024-11-09",
    "end_date": "2024-11-09"
  }
}
```

---

## 7. get_employee_late_history

**Description**: Get historical late-in records for a specific employee.

### Example 1: Default Period
**Utterance**: "What's the late-in history for employee 8896695?"

**Function Call**:
```json
{
  "name": "get_employee_late_history",
  "arguments": {
    "employee_id": "8896695"
  }
}
```

### Example 2: Custom Period
**Utterance**: "What's the history for employee 8896662 over the last 60 days?"

**Function Call**:
```json
{
  "name": "get_employee_late_history",
  "arguments": {
    "employee_id": "8896662",
    "days": 60
  }
}
```

---

## 8. bulk_excuse_records

**Description**: Apply the same excuse decision and comment to multiple records at once.

### Example 1: Bulk Approve
**Utterance**: "Excuse all records with comment 'Weather conditions'"

**Function Call**:
```json
{
  "name": "bulk_excuse_records",
  "arguments": {
    "record_ids": [],
    "excuse": "Yes",
    "comment": "Weather conditions",
    "updated_by": "Manager"
  }
}
```

### Example 2: Bulk Deny
**Utterance**: "I want to deny all these records with the comment 'No valid reason provided'"

**Function Call**:
```json
{
  "name": "bulk_excuse_records",
  "arguments": {
    "record_ids": [],
    "excuse": "No",
    "comment": "No valid reason provided",
    "updated_by": "Manager"
  }
}
```

---

## 9. skip_record

**Description**: Skip a record for now and move to the next one.

### Example
**Utterance**: "Skip this record for now"

**Function Call**:
```json
{
  "name": "skip_record",
  "arguments": {
    "record_id": "current"
  }
}
```

---

## 10. get_station_statistics

**Description**: Get statistics about late-in records for a specific station.

### Example 1: DFW Station
**Utterance**: "I need statistics for DFW station"

**Function Call**:
```json
{
  "name": "get_station_statistics",
  "arguments": {
    "station": "DFW"
  }
}
```

### Example 2: With Date Range
**Utterance**: "Get stats for Miami station"

**Function Call**:
```json
{
  "name": "get_station_statistics",
  "arguments": {
    "station": "MIA"
  }
}
```

---

## 11. remind_later

**Description**: Set a reminder to review late-in records later.

### Example 1: Specific Time
**Utterance**: "Remind me to review these later"

**Function Call**:
```json
{
  "name": "remind_later",
  "arguments": {
    "user_name": "Manager",
    "remind_time": "1 hour"
  }
}
```

### Example 2: Tomorrow
**Utterance**: "I'll review this tomorrow"

**Function Call**:
```json
{
  "name": "remind_later",
  "arguments": {
    "user_name": "Manager",
    "remind_time": "tomorrow"
  }
}
```

---

## 12. export_records

**Description**: Export late-in records to a file format (CSV, Excel, PDF).

### Example 1: Excel Export
**Utterance**: "Export all records to Excel"

**Function Call**:
```json
{
  "name": "export_records",
  "arguments": {
    "format": "excel",
    "record_ids": []
  }
}
```

### Example 2: PDF Export
**Utterance**: "Export to PDF format"

**Function Call**:
```json
{
  "name": "export_records",
  "arguments": {
    "format": "pdf",
    "record_ids": []
  }
}
```

---

## 13. attach_evidence

**Description**: Attach evidence (file or link) to a late-in record decision.

### Example 1: Link Evidence
**Utterance**: "Attach evidence link for record 22222"

**Function Call**:
```json
{
  "name": "attach_evidence",
  "arguments": {
    "record_id": "22222",
    "evidence_type": "link",
    "evidence_value": "https://example.com/evidence"
  }
}
```

### Example 2: File Evidence
**Utterance**: "Attach file evidence for record 88888"

**Function Call**:
```json
{
  "name": "attach_evidence",
  "arguments": {
    "record_id": "88888",
    "evidence_type": "file",
    "evidence_value": "/path/to/evidence.pdf"
  }
}
```

### Example 3: Note Evidence
**Utterance**: "Attach a note to record 66666"

**Function Call**:
```json
{
  "name": "attach_evidence",
  "arguments": {
    "record_id": "66666",
    "evidence_type": "note",
    "evidence_value": "Additional context provided by supervisor"
  }
}
```

---

## 14. update_record_status

**Description**: Update the status of a late-in record.

### Example 1: Mark Resolved
**Utterance**: "Update record 11111 status to Resolved"

**Function Call**:
```json
{
  "name": "update_record_status",
  "arguments": {
    "record_id": "11111",
    "status": "Resolved"
  }
}
```

### Example 2: Mark In Progress
**Utterance**: "Mark record 44444 as In Progress"

**Function Call**:
```json
{
  "name": "update_record_status",
  "arguments": {
    "record_id": "44444",
    "status": "In Progress"
  }
}
```

### Example 3: Mark Pending
**Utterance**: "Set this record to Pending status"

**Function Call**:
```json
{
  "name": "update_record_status",
  "arguments": {
    "record_id": "current",
    "status": "Pending"
  }
}
```

---

## 15. search_records

**Description**: Search late-in records by various criteria.

### Example 1: Search by Name
**Utterance**: "Search for Alice in the records"

**Function Call**:
```json
{
  "name": "search_records",
  "arguments": {
    "query": "Alice",
    "search_field": "employee_name"
  }
}
```

### Example 2: Search by ID
**Utterance**: "Search for employee 8896677"

**Function Call**:
```json
{
  "name": "search_records",
  "arguments": {
    "query": "8896677",
    "search_field": "employee_id"
  }
}
```

### Example 3: Search All Fields
**Utterance**: "Search for Michael in all records"

**Function Call**:
```json
{
  "name": "search_records",
  "arguments": {
    "query": "Michael",
    "search_field": "all"
  }
}
```

---

## Station Codes Reference

| Code | Station |
|------|---------|
| ATL | Atlanta |
| LAS | Las Vegas |
| HOU | Houston |
| DFW | Dallas/Fort Worth |
| ORD | Chicago O'Hare |
| LAX | Los Angeles |
| JFK | New York JFK |
| MIA | Miami |

## Persona Types

- Station Manager
- Operations Manager
- Shift Supervisor
- Team Lead
- AMH User

## Status Values

- In Progress
- Resolved
- Pending

## Evidence Types

- file
- link
- note

---

**Note**: These examples are included in the training dataset to teach the model proper function calling patterns.
