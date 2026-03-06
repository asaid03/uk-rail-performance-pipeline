# UK Rail Performance Pipeline

Data pipeline analyzing UK train punctuality and cancellation data from the Office of Rail and Road.

## What It Does

Processes quarterly rail performance data for UK train operators:
- Loads 3 ODS files from ORR data portal
- Cleans and validates the data (handles missing values, weird formats)
- Stores in SQLite database
- Exposes data through REST API

**Data:** Covers Q2 2019 - Q3 2025, 25+ train operators, 1,900+ records

## Tech Stack

Python, Pandas, SQLite, FastAPI

## Structure

src/
├── data_processing/  # Load, validate, clean
├── database/         # Schema and data loading
└── api/              # FastAPI endpoints

## Setup

**1. Clone and install**

git clone https://github.com/asaid03/uk-rail-performance-pipeline.git
cd uk-rail-performance-pipeline
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

**2. Get the data**

Download from ORR Data Portal (https://dataportal.orr.gov.uk/statistics/performance/passenger-rail-performance/):
- Table 3133 (Punctuality)
- Table 3123 (Cancellations)  
- Table 3113 (PPM)

Save to data/raw/

**3. Run the pipeline**

python src/data_processing/clean_data.py
python src/database/schema.py
python src/database/load_db.py
python src/api/main.py

API runs on http://localhost:8000

## API Endpoints

Go to http://localhost:8000/docs for interactive documentation.

/operators                    # List all operators
/punctuality/{operator}       # Punctuality data
/cancellations/{operator}     # Cancellation data
/ppm                          # PPM metrics
/metrics/summary              # Summary stats

**Example:**

curl http://localhost:8000/punctuality/Avanti%20West%20Coast

## Pipeline Flow

Raw ODS files → Validation → Cleaning → SQLite → API

**Challenges solved:**
- ODS files have headers in different rows (had to handle manually)
- Government data uses [z] and [x] for missing values (replaced with NULL)
- Column names had special characters (cleaned for SQL compatibility)

## Database

3 tables:
- punctuality - 1,209 records
- cancellations - 692 records
- ppm - 26 records

Used SQLite for simplicity. Could migrate to PostgreSQL for production.

## What I Learned

- Handling messy government data formats
- Building ETL pipelines with proper validation
- Designing database schemas
- Creating REST APIs with FastAPI
