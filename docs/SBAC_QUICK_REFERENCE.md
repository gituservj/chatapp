# SBAC Quick Reference Card

## 🔐 Station-Based Access Control (SBAC)

### Quick Access Rules

| Persona | Access Level | Example |
|---------|--------------|---------|
| **AMH User** | ALL stations | Can view ATL, LAS, HOU, DFW, ORD, LAX, JFK, MIA |
| **Operations Manager** | ALL stations | Can view any station |
| **Station Manager** | 1 station | John Smith → ATL only |
| **Shift Supervisor** | 1-2 stations | Emily Brown → DFW, ORD |
| **Team Lead** | 1 station | Lisa Anderson → JFK only |

---

## ✅ Access Examples

### ✓ ALLOWED

```python
# AMH User accessing any station
User: "Manager" (AMH User) → Station: "ALL" ✅

# Station Manager accessing assigned station
User: "John Smith" (Station Manager) → Station: "ATL" ✅

# Operations Manager accessing any station
User: "Manager" (Operations Manager) → Station: "HOU" ✅

# Shift Supervisor accessing assigned stations
User: "Emily Brown" (Shift Supervisor) → Stations: ["DFW", "ORD"] ✅
```

### ✗ DENIED

```python
# Station Manager accessing non-assigned station
User: "John Smith" (Station Manager) → Station: "LAS" ✗
Error: "Access denied: User 'John Smith' (Station Manager) does not have access to station 'LAS'"

# Station Manager filtering non-assigned stations
User: "John Smith" (Station Manager) → Stations: ["ATL", "LAS", "HOU"] ✗
Error: "Access denied to stations: LAS, HOU"
Warning: "Access granted to: ATL"
```

---

## 🔧 Key Functions

### Check Single Station Access
```python
check_station_access("John Smith", "Station Manager", "ATL")
# Returns: True (assigned) or False (not assigned)
```

### Check Multiple Stations
```python
check_multi_station_access("John Smith", "Station Manager", ["ATL", "LAS"])
# Returns: {"allowed": ["ATL"], "denied": ["LAS"]}
```

### Get User's Stations
```python
get_user_assigned_stations("John Smith", "Station Manager")
# Returns: ["ATL"]

get_user_assigned_stations("Manager", "AMH User")
# Returns: ["ALL"]
```

---

## 📊 Station Assignments

```python
# Station Managers (1 station)
"John Smith (Station Manager)": ["ATL"]
"Sarah Johnson (Station Manager)": ["LAS"]

# Shift Supervisors (1-2 stations)
"Emily Brown (Shift Supervisor)": ["DFW", "ORD"]

# AMH Users & Operations Managers (all stations)
"Manager (AMH User)": ["ALL"]
"Manager (Operations Manager)": ["ALL"]
```

---

## 🚨 Common Errors

### Error 1: Access Denied
```
"Access denied: User 'John Smith' (Station Manager) does not have access to station 'LAS'"
```
**Solution**: User can only access assigned stations

### Error 2: Multiple Stations Denied
```
"Access denied to stations: LAS, HOU"
```
**Solution**: User can only access their assigned stations

### Error 3: No Stations Assigned
```
"User has access to: No stations assigned"
```
**Solution**: Assign stations to the user

---

## 💡 Quick Tips

1. **AMH Users** = Enterprise-wide access
2. **Operations Managers** = All stations
3. **Station Managers** = 1 station typically
4. **Shift Supervisors** = 1-2 stations
5. **Team Leads** = 1 station

---

## 📝 Testing SBAC

```bash
# Run tests
python3 api_functions_secure.py

# Look for:
# ✓ AMH User accessing ALL stations: Valid: True ✓
# ✓ Station Manager accessing assigned: Valid: True ✓
# ✗ Station Manager accessing non-assigned: Valid: False ✗
```

---

## 🔐 Security Features

- ✅ **Data Isolation** - Users can't see other stations
- ✅ **Compliance** - Meets segregation requirements
- ✅ **Audit Trail** - All access logged
- ✅ **Clear Errors** - Helpful error messages
- ✅ **Flexible** - Supports multi-station roles

---

**Status**: ✅ Production Ready  
**Last Updated**: November 10, 2024
