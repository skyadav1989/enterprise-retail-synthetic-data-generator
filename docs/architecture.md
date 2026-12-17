# Architecture

```mermaid
flowchart TB
  subgraph Sources
    PIM[PIM mock API]
    SAP[SAP-style mock API]
    MAG[Magento-style mock API]
    SF[Salesforce-style mock API]
    WMS[WMS mock API]
    DOC[Product documents]
  end
  GEN[Synthetic data generator] --> API[FastAPI mock integration layer]
  GEN --> EVENTS[JSONL business events]
  PIM --> API
  SAP --> API
  MAG --> API
  SF --> API
  WMS --> API
  DOC --> INGEST[Airflow / Kafka ingestion]
  API --> INGEST
  EVENTS --> INGEST
  INGEST --> S3[S3 / object storage]
  S3 --> DBX[Databricks]
  DBX --> BR[Bronze] --> SI[Silver] --> GO[Gold] --> UC[Unity Catalog]
  UC --> RET[RAG / AI Search] --> AG[LangGraph agents] --> MCP[MCP tools] --> API
```

The API layer is intentionally simple and replaceable. The tenant header is a demo-only
boundary. Use verified identity claims and authorization policies in production.
