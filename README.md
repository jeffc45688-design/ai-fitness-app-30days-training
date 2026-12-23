# AI Fitness App

## Project Overview

AI Fitness App 是一款結合訓練紀錄管理與 AI 教練的健身應用程式。

使用者可以新增、查詢、更新及刪除歷史訓練紀錄，
並透過 AI 教練了解訓練容量、訓練進步情況及相關健身知識。

[Demo & Verification](docs/demo.md)

## Features

- 訓練紀錄新增、查詢、更新與刪除（REST API）
- 歷史訓練紀錄管理
- 訓練容量計算與比較
- Streamlit 使用者介面
- AI Coach 問答（Mock Mode）
- 健身知識檢索與 LLM 整合（Service 層）
- AI 回答品質評估
- 自動化測試與 CI 品質檢查

## Tech Stack
| Category | Technology |
| --- | --- |
| Language | Python 3.13 |
| Frontend | Streamlit |
| Backend | FastAPI |
| ASGI Server | Uvicorn |
| API Client | HTTPX |
| Database | SQLite |
| ORM | SQLALchemy |
| Data Validation | Pydantic |
| LLM Integration | OpenAI SDK |
| Testing | pytest |
| Linting & Formatting | Ruff |
| CI | Github Actions |
| Version Control | Git / GitHub |

## System Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Frontend]
    UI --> CLIENT[HTTPX API Client]
    CLIENT --> API[FastAPI]

    API --> S[Workout Service]
    S --> R[Repository]
    R --> ORM[SQLAlchemy ORM]
    ORM --> DB[(SQLite)]

    API -->|Mock Mode| C[AI Coach Service]
    C --> CTX[Training Context]
    CTX --> S

    C -->|Mock| M[Mock Coach]

    C -->|LLM| K[Knowledge Retrieval]
    C --> KB[Knowledge Base]
    C -->|LLM| P[Prompt Engineering]
    C -->|LLM| L[LLM Client]
    L --> O[OpenAI API]
```

系統採用分層架構，將使用者介面、API、商業邏輯、
資料存取與 AI 教練功能分離，以提升可維護性、可測試性及擴充性。

目前 Coach API 固定使用 Mock Mode，
LLM 分支為 Service 層已實作的功能。

## Project Structure

```text
ai-fitness-app-30days-training/
├── frontend.py              # Streamlit 使用者介面
├── api_client.py            # HTTP API Client
├── app.py                   # FastAPI 路由
├── schemas.py               # Pydantic 資料模型
├── service.py               # 商業邏輯
├── repository.py            # 資料存取
├── database.py              # 資料庫設定
├── models.py                # SQLAlchemy ORM Models
├── init_db.py               # 資料庫初始化
├── coach_service.py         # AI Coach 流程協調
├── coach_context.py         # 訓練上下文
├── coach_prompt.py          # Prompt 建立
├── knowledge_base.py        # 健身知識庫
├── knowledge_retriever.py   # 知識檢索
├── mock_coach.py            # 模擬教練
├── llm_client.py            # LLM API Client
├── coach_evaluation.py      # AI 評估
├── coach_quality.py         # 回答品質檢查
├── evaluation_dataset.py    # 評估資料集
├── tests/                   # 自動化測試
├── docs/                    # 技術文件
├── .github/workflows/       # CI 工作流程
├── requirements.txt         # 專案依賴
├── pyproject.toml           # Ruff 設定
└── README.md                # 專案說明
```

早期的 `fitness_day*.py` 為專案開發過程中保留的練習模組。

資料庫設計請參考 [Database Schema](docs/database_schema.md)。

## Getting Started

### Prerequisites

- Python 3.13
- Git
- pip

Mock Mode 不需要 OpenAI API Key。

### Clone Repository

目前 Repository 為 Public，可直接 clone 並依照下列步驟執行。

```bash
git clone https://github.com/jeffc45688-design/ai-fitness-app-30days-training.git
cd ai-fitness-app-30days-training
```

### Create Virtual Environment

macOS / Linux

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powerShell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
```


### Install Dependencies

```bash
python -m pip install -r requirements.txt
python -m pip check
```
### Initialize Database

```bash
python init_db.py
```

此指令會初始化 SQLite 資料庫及建立所需資料表，
但不會自動建立使用者。

### Create Demo User

第一次使用時，需要建立一位測試使用者。

在終端機執行：

```bash
python
```

進入 Python 互動環境後，執行：

```python
from sqlalchemy.orm import Session
from database import engine
from repository import create_user

with Session(engine) as session:
    user = create_user(session, name="Demo User")
    session.commit()
    print("Demo user_id:", user.user_id)

exit()
```

請記錄輸出的 user_id，供後續 API 操作使用。

此步驟只需在初始化測試使用者時執行，
重複執行可能建立新的使用者紀錄。

### Start Backend

在第一個終端機執行：

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Backend URL: http://127.0.0.1:8000

API Documentation: http://127.0.0.1:8000/docs

### Start Frontend

開啟第二個終端機，確認已啟用相同的虛擬環境後執行：

```bash
python -m streamlit run frontend.py --server.address 127.0.0.1 --server.port 8501
```

Frontend URL: http://127.0.0.1:8501

### Health Check

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status": "ok"}
```

## API Endpoints

| Method | Endpoint | Description | Success Status |
| --- | --- | --- | --- |
| GET | `/health` | 健康檢查 | 200 |
| POST | `/users/{user_id}/workouts` | 新增訓練紀錄 | 201 |
| GET | `/users/{user_id}/workouts` | 查詢訓練紀錄 | 200 |
| PUT | `/users/{user_id}/workouts/{workout_id}` | 更新訓練紀錄 | 200 |
| DELETE | `/users/{user_id}/workouts/{workout_id}` | 刪除訓練紀錄 | 204 |
| POST | `/users/{user_id}/coach` | AI Coach 問答（Mock Mode） | 200 |

使用者必須存在於資料庫中，才能使用相關業務端點。

目前使用者存在性檢查不等同於身分驗證或存取授權。

API 詳細的 Request 與 Response Schema 可透過 Swagger UI 查看。

## AI Coach

AI Coach Service 結合歷史訓練紀錄、訓練容量計算、
健身知識檢索及語言模型整合。

### Mock Mode

- 使用實際的訓練資料建立上下文。
- 透過程式邏輯生成模擬回答。
- 不需要 OpenAI API Key。
- 適合本機展示、自動化測試與開發。

### LLM Mode

Service 層已實作以下流程：

1. 建立訓練上下文。
2. 檢索相關健身知識。
3. 組合使用者問題、訓練上下文與檢索結果。
4. 呼叫 OpenAI LLM Client。
5. 回傳教練回答。

目前 FastAPI Coach Endpoint 固定使用 Mock Mode。
LLM Mode 尚未透過該 API 端點開放給前端使用。

## Testing & CI

專案使用 pytest 進行自動化測試，涵蓋：

- 訓練紀錄 CRUD
- 資料驗證
- Database 與 Repository
- Service Layer
- FastAPI Endpoints
- HTTP API Client
- AI Coach、Context 與 Knowledge Retrieval
- LLM Client 測試
- AI Evaluation 與回答品質檢查
- 使用者存在性檢查、錯誤資訊隱藏與例外處理

### Run Tests

```bash
python -m pytest -q
```

### Code Quality

```bash
python -m ruff check .
python -m ruff format --check .
```

### Continuous Integration

透過 GitHub Actions 自動執行：

1. 安裝專案依賴。
2. 檢查套件依賴關係。
3. Ruff Lint。
4. Ruff Format Check。
5. pytest 自動化測試。

Workflow 會在 push 至 main 或建立及更新以 main 為目標的 Pull Request 時觸發。

目前已驗證 271 項測試通過，並完成 CI 失敗偵測及修復流程驗證。

## Security & Limitations

### Security

- 使用 Pydantic 進行 API 輸入驗證。
- 檢查指定使用者是否存在。
- 處理資料庫完整性錯誤。
- 避免在非預期的 API 錯誤回應中暴露內部細節。
- 不將私人資料庫及 API Key 提交至 Git。

### Current Limitations

- 尚未實作完整的使用者身分驗證與存取授權。
- 目前主要使用本機 SQLite 資料庫。
- Coach API 目前固定使用 Mock Mode。
- AI 評估結果不代表能保證所有回答正確。
- 目前已建立 CI，但尚未實作自動化部署（CD）。
- 專案目前屬於本機開發及展示用途，尚未完成正式生產環境部署。

## Future Improvements

- 加入使用者登入、身分驗證與存取授權。
- 提供可配置的 Mock / LLM Mode。
- 強化 LLM Provider 的模組解耦。
- 擴充知識庫及 AI Evaluation Dataset。
- 完善部署、監控與日誌管理。
