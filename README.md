# Maintenance Request Tracker

A Python app for managing apartment/dorm maintenance requests.

## Features
- `Request`, `Tenant`, and `Building` classes (OOP)
- Dictionaries (requests/tenants), lists (tenant's requests), sets (unique issue types)
- Error handling for bad priorities, unknown tenants, duplicates, and double-resolving
- Pandas report: status counts, requests per building, average fix time by issue type

## How to run
```
pip install pandas
python main.py
```

## Files
- `models.py` - the classes and rules
- `report.py` - Pandas analysis
- `main.py` - sample data and demo

## Authors
Nicholle and Adam
