# Context Extraction Agent - FastAPI + MongoDB

Ye FastAPI agent MongoDB se data uthata hai aur same JSON format me output deta hai.  
Agar chaho to wahi raw Mongo JSON directly dusri API ke input body me POST kar sakta hai.

## Flow

```text
MongoDB
  ↓
Context Extraction Agent
  ↓
Same Raw JSON Output
  ↓
Target LLM Agent API
```

## Features

- MongoDB se direct data read
- Mongo format ko same JSON output me return
- ObjectId aur datetime ko automatically string me convert
- Same extracted JSON ko target API par direct POST
- Clean FastAPI layered architecture
- Generic database, collection, filter, projection, sort, limit support
- `.env` based configuration
- Ready for local run and Docker

## Folder Structure

```text
context_extraction_agent/
│
├── app/
│   ├── main.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   └── mongo.py
│   ├── routes/
│   │   └── context_routes.py
│   ├── schemas/
│   │   └── context_schema.py
│   ├── services/
│   │   ├── context_service.py
│   │   └── forward_service.py
│   └── utils/
│       ├── mongo_serializer.py
│       └── response.py
│
├── examples/
│   ├── extract_raw_request.json
│   └── extract_and_forward_request.json
│
├── tests/
│   └── test_serializer.py
│
├── .env.example
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## Setup

### 1. Create virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\activate
```

Linux/Mac:

```bash
python -m venv venv
source venv/bin/activate
```

### 2. Install requirements

```bash
pip install -r requirements.txt
```

### 3. Create `.env`

```bash
copy .env.example .env
```

Linux/Mac:

```bash
cp .env.example .env
```

Update `.env`:

```env
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=your_database_name
DEFAULT_TARGET_API_URL=http://localhost:9000/llm-agent
API_TIMEOUT_SECONDS=60
```

### 4. Run FastAPI

```bash
uvicorn app.main:app --reload --port 8700
```

Open docs:

```text
http://127.0.0.1:8700/docs
```

---

## API 1: Extract Raw Mongo Data

Endpoint:

```http
POST /api/v1/context/extract/raw
```

Request:

```json
{
  "collection_name": "FunctionalAndNonFunctionalRequirements",
  "filter": {
    "CompanyId": "6a14671b840b868dfd6bdc75",
    "TenderId": "6a1dd0c3ae11c87d89ffa452"
  },
  "find_many": false
}
```

Response:

```json
{
  "_id": "mongo_object_id_as_string",
  "CompanyId": "6a14671b840b868dfd6bdc75",
  "TenderId": "6a1dd0c3ae11c87d89ffa452",
  "CanonicalRequirements": []
}
```

> Note: Is endpoint ka output MongoDB document ka same JSON-safe format hota hai.

---

## API 2: Extract and Forward to Another API

Endpoint:

```http
POST /api/v1/context/extract-and-forward
```

Request:

```json
{
  "collection_name": "FunctionalAndNonFunctionalRequirements",
  "filter": {
    "CompanyId": "6a14671b840b868dfd6bdc75",
    "TenderId": "6a1dd0c3ae11c87d89ffa452"
  },
  "find_many": false,
  "target_api_url": "http://localhost:9000/llm-agent"
}
```

This agent will send this exact raw Mongo JSON as the body to target API:

```json
{
  "_id": "mongo_object_id_as_string",
  "CompanyId": "6a14671b840b868dfd6bdc75",
  "TenderId": "6a1dd0c3ae11c87d89ffa452",
  "CanonicalRequirements": []
}
```

Response from this agent:

```json
{
  "status": "success",
  "message": "Mongo data forwarded to target API successfully.",
  "forwarded_to": "http://localhost:9000/llm-agent",
  "downstream_status_code": 200,
  "forwarded_payload": {},
  "downstream_response": {}
}
```

---

## Important Notes

1. Target LLM API ka request body same Mongo JSON accept karna chahiye.
2. Agar target API different schema maangti hai, to mapping layer add karni padegi.
3. Abhi ye agent raw format forward karta hai, transformation nahi karta.
4. `_id`, `ObjectId`, `datetime`, `Decimal128` jaise values JSON-safe banaye jaate hain.

## Test

```bash
pytest
```
