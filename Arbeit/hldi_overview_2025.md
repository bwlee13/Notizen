# Home Lending Data & Insights (HLDI) - Environment Overview

## Domain Scope HLDI supports multiple core lending products

- Originations 
- Servicing 
- Capital Markets 
- Subdomain (cross-functional/shared datasets) 
- Customer Experience 

Each product operates as a semi-independent data domain, but may share some infrastructure, pipelines, and reporting layers across the enterprise. 

--- 

## Data Sources & Ingestion Data

Data enters HLDI from:
- Internal Wells Fargo systems 
- External vendors 
- Mainframe systems

Common ingestion patterns: 
- File-based via Connect:Direct NDM (batch drops, EBCDIC, CSV, Parquet) 
- Database extracts (Oracle, SQL Server, Teradata, DB2) 
- Mainframe feeds This results in a highly heterogeneous ingestion layer with varying latency, formats, and quality. 

--- 

## On-Prem Ecosystem 

The on-prem environment is large and deeply fragmented: 
- OS are Windows, Linux, IBM z16 Mainframe 
- Multiple database platforms: Oracle, SQL Server, Teradata, DB2 
- Heavy mainframe dependency (COBOL, EBCDIC files) 
- Extensive ETL footprint: 
  - Ab Initio (primary inbound and most complex) 
  - PySpark 
  - SSIS 
  - SAS 
  - Linux Shell scripting 

Key characteristics: 
- 10,000+ ETL jobs and pipelines 
- Tight coupling between systems 
- Limited centralized metadata or lineage 
- Batch-driven processing with enterprise schedulers (e.g., Autosys) 

--- 

## Cloud & Modernization Platforms 

### DPC (Data Private Cloud) 

- Storage: MongoDB, SQL Server, S3-compatible storage 
- Processing: Python, Spark 
- Acts as a transitional or hybrid processing layer 

### GCP (Target State ADS – Approved Data Store) 
- Storage: GCS (landing), BigQuery (warehouse) 
- Orchestration: Cloud Composer (Airflow) 
- Processing: Ingestion=Spark (Dataproc), Curation=SQL (BigQuery via Airflow) 

Key design principles: 
- Zone-based architecture (Landing → Sanitized → Conformed → Curated) 
- Config-driven pipelines 
- Scalable, event-driven processing 
- Integration with Dataplex for governance and metadata 

--- 

## Data Architecture Pattern (ADS) 

The cloud architecture follows a layered model: 
- Landing: Raw ingested data 
- Sanitized: Cleaned, standardized, apply SCD2 
- Conformed: Integrated datasets across domains 
- Curated: Business-ready datasets and outputs 

--- 

## Technology Stack Summary 

### Databases 
- On-Prem: Oracle, SQL Server, Teradata, DB2 
- Cloud: BigQuery - Hybrid: MongoDB, S3 (DPC) 

### Processing & ETL 
- Legacy: Ab Initio, SSIS, SAS, COBOL 
- Modern: Python, Spark, PySpark, Airflow, Dataflow 

### Orchestration 
- On-Prem: Autosys 
- Cloud: Airflow (Composer)
