# API Methods for Fine-Tuned and Base Models

This document describes all available API methods that both the fine-tuned and base models can call.

## 📋 Table of Contents
1. [Get Late-In Records](#1-get-late-in-records)
2. [Filter Records by Station](#2-filter-records-by-station)
3. [Filter Records by Employee](#3-filter-records-by-employee)
4. [Filter Records by Date](#4-filter-records-by-date)
5. [Get Record Summary](#5-get-record-summary)
6. [Submit Excuse Decision](#6-submit-excuse-decision)
7. [Export Records](#7-export-records)

---

## 1. Get Late-In Records

**Function Name:** `get_late_in_records`

**Alternative Names (Base Model):**
- `showLate`
- `showLateIn`
- `showRecords`
- `getLateInRecords`
- `show`
- `display`

**Description:** Retrieves late-in exception records with optional filters.

### Fine-Tuned Model Format:
```json
{
  "name": "get_late_in_records",
  "arguments": {
    "station": "Atlanta",
    "date_range": "last_7_days"
  }
}
```

### Base Model Format:
```json
{
  "function": "showLate",
  "parameters": {
    "station": "Atlanta",
    "date_range": "last_7_days"
  }
}
```

### Parameters:
| Parameter | Type | Required | Description | Values |
|-----------|------|----------|-------------|--------|
| `station` | string | No | Filter by station name | Any station name or "ALL" |
| `date_range` | string | No | Filter by date range | `last_7_days`, `last_30_days` |

### Example Queries:
- "Show me all late-in records"
- "Get late-in records for Atlanta"
- "Show me late-in records from the last 7 days"
- "Display late-in exceptions for New York from last month"

### Response:
```json
{
  "status": "success",
  "total_records": 25,
  "records": [
    {
      "id": 1,
      "emp_id": "E001",
      "emp_name": "John Doe",
      "station": "Atlanta",
      "schedule_in": "08:00:00",
      "clock_in": "08:15:00",
      "late_minutes": 15,
      "excuse": "Traffic",
      "comments": "Heavy traffic on I-85",
      "status": "pending",
      "created_at": "2025-11-10T08:15:00"
    }
  ]
}
```

---

## 2. Filter Records by Station

**Function Name:** `filter_records_by_station`

**Alternative Names (Base Model):**
- `filterByStation`
- `filterStation`

**Description:** Filters late-in records by one or more stations.

### Fine-Tuned Model Format:
```json
{
  "name": "filter_records_by_station",
  "arguments": {
    "stations": ["Atlanta", "New York", "Chicago"]
  }
}
```

### Base Model Format:
```json
{
  "function": "filterByStation",
  "parameters": {
    "stations": ["Atlanta", "New York"]
  }
}
```

### Parameters:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `stations` | array | Yes | List of station names to filter |

### Example Queries:
- "Show me records for Atlanta and New York"
- "Filter by Atlanta station"
- "Get late-in records for Chicago, Boston, and Miami"

### Response:
```json
{
  "status": "success",
  "total_records": 15,
  "stations": ["Atlanta", "New York"],
  "records": [...]
}
```

---

## 3. Filter Records by Employee

**Function Name:** `filter_records_by_employee`

**Alternative Names (Base Model):**
- `filterByEmployee`
- `filterEmployee`

**Description:** Filters late-in records by employee ID or name.

### Fine-Tuned Model Format:
```json
{
  "name": "filter_records_by_employee",
  "arguments": {
    "emp_id": "E001"
  }
}
```

### Base Model Format:
```json
{
  "function": "filterByEmployee",
  "parameters": {
    "emp_id": "E001"
  }
}
```

### Parameters:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `emp_id` | string | No | Employee ID |
| `emp_name` | string | No | Employee name (partial match) |

### Example Queries:
- "Show me records for employee E001"
- "Get late-in records for John Doe"
- "Filter by employee ID E123"

### Response:
```json
{
  "status": "success",
  "total_records": 5,
  "employee": "E001",
  "records": [...]
}
```

---

## 4. Filter Records by Date

**Function Name:** `filter_records_by_date`

**Alternative Names (Base Model):**
- `filterByDate`
- `filterDate`

**Description:** Filters late-in records by specific date or date range.

### Fine-Tuned Model Format:
```json
{
  "name": "filter_records_by_date",
  "arguments": {
    "start_date": "2025-11-01",
    "end_date": "2025-11-10"
  }
}
```

### Base Model Format:
```json
{
  "function": "filterByDate",
  "parameters": {
    "start_date": "2025-11-01",
    "end_date": "2025-11-10"
  }
}
```

### Parameters:
| Parameter | Type | Required | Description | Format |
|-----------|------|----------|-------------|--------|
| `start_date` | string | No | Start date | YYYY-MM-DD |
| `end_date` | string | No | End date | YYYY-MM-DD |
| `date` | string | No | Specific date | YYYY-MM-DD |

### Example Queries:
- "Show me records from November 1st to November 10th"
- "Get late-in records for today"
- "Filter records between 2025-11-01 and 2025-11-05"

### Response:
```json
{
  "status": "success",
  "total_records": 12,
  "date_range": {
    "start": "2025-11-01",
    "end": "2025-11-10"
  },
  "records": [...]
}
```

---

## 5. Get Record Summary

**Function Name:** `get_record_summary`

**Alternative Names (Base Model):**
- `getSummary`
- `summary`

**Description:** Gets statistical summary of late-in records.

### Fine-Tuned Model Format:
```json
{
  "name": "get_record_summary",
  "arguments": {
    "group_by": "station"
  }
}
```

### Base Model Format:
```json
{
  "function": "getSummary",
  "parameters": {
    "group_by": "station"
  }
}
```

### Parameters:
| Parameter | Type | Required | Description | Values |
|-----------|------|----------|-------------|--------|
| `group_by` | string | No | Group summary by field | `station`, `employee`, `date`, `status` |

### Example Queries:
- "Give me a summary of late-in records"
- "Show me summary by station"
- "Get statistics grouped by employee"

### Response:
```json
{
  "status": "success",
  "summary": {
    "total_records": 100,
    "by_station": {
      "Atlanta": 35,
      "New York": 25,
      "Chicago": 40
    },
    "by_status": {
      "pending": 60,
      "approved": 30,
      "denied": 10
    },
    "average_late_minutes": 18.5
  }
}
```

---

## 6. Submit Excuse Decision

**Function Name:** `submit_excuse_decision`

**Alternative Names (Base Model):**
- `submitDecision`
- `approve`
- `deny`

**Description:** Approves or denies a late-in excuse.

### Fine-Tuned Model Format:
```json
{
  "name": "submit_excuse_decision",
  "arguments": {
    "record_id": 123,
    "decision": "approved",
    "reviewer_comments": "Valid excuse"
  }
}
```

### Base Model Format:
```json
{
  "function": "submitDecision",
  "parameters": {
    "record_id": 123,
    "decision": "approved",
    "reviewer_comments": "Valid excuse"
  }
}
```

### Parameters:
| Parameter | Type | Required | Description | Values |
|-----------|------|----------|-------------|--------|
| `record_id` | integer | Yes | ID of the record | Any valid record ID |
| `decision` | string | Yes | Approval decision | `approved`, `denied` |
| `reviewer_comments` | string | No | Comments from reviewer | Any text |

### Example Queries:
- "Approve record 123"
- "Deny the excuse for record 456 with comment 'Invalid excuse'"
- "Submit approval for record 789"

### Response:
```json
{
  "status": "success",
  "message": "Decision submitted successfully",
  "record_id": 123,
  "decision": "approved"
}
```

---

## 7. Export Records

**Function Name:** `export_records`

**Description:** Exports late-in records to a file (Coming Soon).

### Fine-Tuned Model Format:
```json
{
  "name": "export_records",
  "arguments": {
    "format": "csv",
    "filters": {
      "station": "Atlanta"
    }
  }
}
```

### Base Model Format:
```json
{
  "function": "export",
  "parameters": {
    "format": "csv"
  }
}
```

### Response:
```json
{
  "status": "success",
  "message": "Export functionality coming soon"
}
```

---

## 🔄 Format Conversion

The backend automatically handles both formats:

### Fine-Tuned Model → Backend:
```json
{"name": "get_late_in_records", "arguments": {...}}
```

### Base Model → Backend → Normalized:
```json
{"function": "showLate", "parameters": {...}}
↓
{"name": "showLate", "arguments": {...}}
```

Both are mapped to the same internal function and produce identical results!

---

## 📝 Testing Examples

### Test Query 1: Basic Retrieval
**User Input:** "Show me all late-in records"

**Fine-Tuned Response:**
```json
{"name": "get_late_in_records", "arguments": {}}
```

**Base Model Response:**
```json
{"function": "showLate", "parameters": {}}
```

**Result:** Both execute `get_late_in_records()` and return all records.

---

### Test Query 2: Filtered Retrieval
**User Input:** "Show me late-in records for Atlanta from the last 7 days"

**Fine-Tuned Response:**
```json
{
  "name": "get_late_in_records",
  "arguments": {
    "station": "Atlanta",
    "date_range": "last_7_days"
  }
}
```

**Base Model Response:**
```json
{
  "function": "showLate",
  "parameters": {
    "station": "Atlanta",
    "date_range": "last_7_days"
  }
}
```

**Result:** Both execute `get_late_in_records({"station": "Atlanta", "date_range": "last_7_days"})`.

---

### Test Query 3: Decision Submission
**User Input:** "Approve record 123 with comment 'Valid traffic excuse'"

**Fine-Tuned Response:**
```json
{
  "name": "submit_excuse_decision",
  "arguments": {
    "record_id": 123,
    "decision": "approved",
    "reviewer_comments": "Valid traffic excuse"
  }
}
```

**Base Model Response:**
```json
{
  "function": "approve",
  "parameters": {
    "record_id": 123,
    "decision": "approved",
    "reviewer_comments": "Valid traffic excuse"
  }
}
```

**Result:** Both execute `submit_excuse_decision(...)` and update the database.

---

## 🎯 Key Differences

| Aspect | Fine-Tuned Model | Base Model |
|--------|------------------|------------|
| **JSON Keys** | `name`, `arguments` | `function`, `parameters` |
| **Function Names** | Exact match (e.g., `get_late_in_records`) | Variations (e.g., `showLate`, `showLateIn`) |
| **Consistency** | High - trained on specific format | Variable - may use different names |
| **Accuracy** | Higher - understands context better | Lower - may misinterpret complex queries |

---

## 🚀 Backend Handling

The backend normalizes all requests:

1. **Parse** both `{"name": ...}` and `{"function": ...}` formats
2. **Map** alternative names to standard function names
3. **Execute** the same database function
4. **Return** identical results

This ensures a fair comparison between models!
