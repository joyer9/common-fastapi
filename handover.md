# FastAPI 프로젝트 Handover 문서

## 목적
이 문서는 Claude Code가 FastAPI 레이어드 아키텍처 프로젝트를 생성하기 위한 상세 가이드입니다.
MySQL(사용자/인증), Oracle(GSCM Read Only), Kudu/Impala(NSCM R/W) 3개의 DB를 사용하며,
JWT 인증, 3개의 미들웨어, asn/bod/plc 도메인으로 구성됩니다.

---

## 1. 프로젝트 폴더 구조

아래 구조를 그대로 생성할 것:

```
project-root/
├── app/
│   ├── __init__.py
│   ├── main.py                          ← FastAPI 앱 진입점
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── api.py                   ← 전체 라우터 등록
│   │       └── endpoints/
│   │           ├── __init__.py
│   │           ├── auth.py              ← JWT 인증 엔드포인트
│   │           ├── asn/
│   │           │   ├── __init__.py
│   │           │   └── asn_router.py
│   │           ├── bod/
│   │           │   ├── __init__.py
│   │           │   └── bod_router.py
│   │           └── plc/
│   │               ├── __init__.py
│   │               └── plc_router.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py                  ← 환경변수 설정
│   │   └── container.py                 ← 의존성 주입 컨테이너
│   ├── core/
│   │   ├── __init__.py
│   │   ├── security.py                  ← JWT 토큰 생성/검증
│   │   └── exceptions/
│   │       ├── __init__.py
│   │       └── handlers.py              ← 공통 예외처리
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── cors.py                      ← CORS 설정
│   │   ├── process_time.py              ← 처리시간 측정
│   │   └── parse_request.py             ← Column→Row 변환
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── mysql/
│   │   │   ├── __init__.py
│   │   │   ├── connection.py            ← MySQL 연결
│   │   │   └── user_repository.py
│   │   ├── oracle/
│   │   │   ├── __init__.py
│   │   │   ├── connection.py            ← Oracle 연결
│   │   │   ├── asn_repository.py
│   │   │   ├── bod_repository.py
│   │   │   └── plc_repository.py
│   │   └── kudu/
│   │       ├── __init__.py
│   │       ├── connection.py            ← Kudu/Impala 연결
│   │       ├── asn_repository.py
│   │       ├── bod_repository.py
│   │       └── plc_repository.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── common.py                    ← 공통 스키마 (ApiProcessModel 등)
│   │   ├── auth.py                      ← JWT 토큰 스키마
│   │   ├── asn/
│   │   │   ├── __init__.py
│   │   │   └── asn_schema.py
│   │   ├── bod/
│   │   │   ├── __init__.py
│   │   │   └── bod_schema.py
│   │   └── plc/
│   │       ├── __init__.py
│   │       └── plc_schema.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── impl/
│   │       ├── __init__.py
│   │       ├── auth_service.py
│   │       ├── asn_service.py
│   │       ├── bod_service.py
│   │       └── plc_service.py
│   ├── static/                          ← 정적 파일
│   └── utils/
│       ├── __init__.py
│       └── common.py                    ← 공통 유틸 함수
├── conf/
│   ├── config.yaml                      ← 공통 설정
│   ├── config.dev.yaml                  ← 개발환경 설정
│   └── config.prod.yaml                 ← 운영환경 설정
├── requirements.txt
└── README.md
```

---

## 2. YAML 설정 파일

### conf/config.yaml (공통 설정 - 환경 무관하게 항상 적용)
```yaml
app:
  name: FastAPI-Project
  version: "1.0.0"
  docs_url: /docs
  redoc_url: /redoc

jwt:
  algorithm: HS256
  access_token_expire_minutes: 60

cors:
  allow_credentials: true
  allow_methods:
    - "*"
  allow_headers:
    - "*"

middleware:
  process_time_header: X-Process-Time
  exclude_parse_paths:
    - /auth/
    - /docs
    - /redoc
    - /static
```

---

### conf/config.dev.yaml (개발환경 설정)
```yaml
app:
  env: development
  host: "0.0.0.0"
  port: 8000
  debug: true

jwt:
  secret_key: dev-secret-key-change-in-production

cors:
  allow_origins:
    - "http://localhost:3000"
    - "http://localhost:8080"

mysql:
  host: localhost
  port: 3306
  user: root
  password: password
  database: app_db
  pool_size: 5
  max_overflow: 10

oracle:
  host: localhost
  port: 1521
  service: GSCMDB
  user: gscm_user
  password: password
  readonly: true

impala:
  host: localhost
  port: 21050
  database: nscm_db
  user: impala_user
  password: password
  auth_mechanism: PLAIN
  use_ssl: false
```

---

### conf/config.prod.yaml (운영환경 설정)
```yaml
app:
  env: production
  host: "0.0.0.0"
  port: 8000
  debug: false

jwt:
  secret_key: CHANGE-THIS-TO-STRONG-SECRET-KEY-IN-PROD

cors:
  allow_origins:
    - "https://your-frontend-domain.com"

mysql:
  host: prod-mysql-host
  port: 3306
  user: prod_user
  password: CHANGE-THIS
  database: app_db
  pool_size: 20
  max_overflow: 40

oracle:
  host: prod-oracle-host
  port: 1521
  service: GSCMDB
  user: gscm_user
  password: CHANGE-THIS
  readonly: true

impala:
  host: prod-impala-host
  port: 21050
  database: nscm_db
  user: impala_user
  password: CHANGE-THIS
  auth_mechanism: PLAIN
  use_ssl: true
```

---

## 3. requirements.txt

```txt
fastapi==0.111.0
uvicorn==0.30.0
pyyaml==6.0.1
pydantic==2.7.0
pydantic-settings==2.3.0

# JWT
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4

# MySQL
sqlalchemy==2.0.30
pymysql==1.1.0

# Oracle
cx_Oracle==8.3.0

# Impala/Kudu
impyla==0.19.0
thrift==0.20.0
thrift-sasl==0.4.3

# 데이터처리
polars==0.20.31
pandas==2.2.2
```

---

## 4. 핵심 파일 구현 코드

### 4-1. app/config/settings.py
```python
import os
import yaml
from functools import lru_cache
from dataclasses import dataclass, field
from typing import List

def load_yaml_config() -> dict:
    """환경변수 APP_ENV 기준으로 yaml 파일 로드 후 공통+환경별 병합"""
    env = os.getenv("APP_ENV", "dev")

    # 공통 설정 로드
    with open("conf/config.yaml", "r", encoding="utf-8") as f:
        common = yaml.safe_load(f)

    # 환경별 설정 로드
    env_file = f"conf/config.{env}.yaml"
    with open(env_file, "r", encoding="utf-8") as f:
        env_config = yaml.safe_load(f)

    # 딥 머지 (환경별 설정이 공통 설정을 덮어씀)
    def deep_merge(base: dict, override: dict) -> dict:
        result = base.copy()
        for k, v in override.items():
            if k in result and isinstance(result[k], dict) and isinstance(v, dict):
                result[k] = deep_merge(result[k], v)
            else:
                result[k] = v
        return result

    return deep_merge(common, env_config)

@dataclass
class AppSettings:
    name: str
    env: str
    host: str
    port: int
    debug: bool
    version: str
    docs_url: str
    redoc_url: str

@dataclass
class JwtSettings:
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

@dataclass
class CorsSettings:
    allow_origins: List[str]
    allow_credentials: bool
    allow_methods: List[str]
    allow_headers: List[str]

@dataclass
class MySQLSettings:
    host: str
    port: int
    user: str
    password: str
    database: str
    pool_size: int = 5
    max_overflow: int = 10

@dataclass
class OracleSettings:
    host: str
    port: int
    service: str
    user: str
    password: str
    readonly: bool = True

@dataclass
class ImpalaSettings:
    host: str
    port: int
    database: str
    user: str
    password: str
    auth_mechanism: str = "PLAIN"
    use_ssl: bool = False

@dataclass
class MiddlewareSettings:
    process_time_header: str
    exclude_parse_paths: List[str]

@dataclass
class Settings:
    app:        AppSettings
    jwt:        JwtSettings
    cors:       CorsSettings
    mysql:      MySQLSettings
    oracle:     OracleSettings
    impala:     ImpalaSettings
    middleware: MiddlewareSettings

@lru_cache()
def get_settings() -> Settings:
    cfg = load_yaml_config()
    return Settings(
        app=AppSettings(**cfg["app"]),
        jwt=JwtSettings(**cfg["jwt"]),
        cors=CorsSettings(**cfg["cors"]),
        mysql=MySQLSettings(**cfg["mysql"]),
        oracle=OracleSettings(**cfg["oracle"]),
        impala=ImpalaSettings(**cfg["impala"]),
        middleware=MiddlewareSettings(**cfg["middleware"]),
    )
```

---

### 4-2. app/main.py
```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router
from app.middleware.process_time import add_process_time_header
from app.middleware.parse_request import parse_request_dataset
from app.core.exceptions.handlers import register_exception_handlers
from app.config.settings import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 1. CORS 미들웨어
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],   # 프론트엔드 주소
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. 처리시간 측정 미들웨어
app.middleware("http")(add_process_time_header)

# 3. 요청 데이터 파싱 미들웨어 (Column→Row 변환)
app.middleware("http")(parse_request_dataset)

# 정적 파일
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# 라우터 등록
app.include_router(api_router)

# 예외 핸들러 등록
register_exception_handlers(app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.app_host, port=settings.app_port, reload=True)
```

---

### 4-3. app/api/v1/api.py
```python
from fastapi import APIRouter
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.asn.asn_router import router as asn_router
from app.api.v1.endpoints.bod.bod_router import router as bod_router
from app.api.v1.endpoints.plc.plc_router import router as plc_router

api_router = APIRouter(prefix="/api/gscm/v1")

api_router.include_router(auth_router,  prefix="/auth",  tags=["auth"])
api_router.include_router(asn_router,   prefix="/asn",   tags=["asn"])
api_router.include_router(bod_router,   prefix="/bod",   tags=["bod"])
api_router.include_router(plc_router,   prefix="/plc",   tags=["plc"])
```

---

### 4-4. app/middleware/process_time.py
```python
import time
from fastapi import Request

async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time, 4))
    return response
```

---

### 4-5. app/middleware/parse_request.py
```python
import json
from fastapi import Request
from fastapi.responses import JSONResponse
from typing import Dict, List
from app.schemas.common import ApiProcessModel

async def parse_request_dataset(request: Request, call_next):
    # POST, PUT, PATCH 요청만 파싱
    if request.method not in ["POST", "PUT", "PATCH"]:
        response = await call_next(request)
        return response

    # auth 경로는 파싱 제외 (로그인은 datasets 구조 아님)
    if "/auth/" in request.url.path:
        response = await call_next(request)
        return response

    body = await request.body()
    body_str = body.decode("utf-8", errors="replace").strip()

    try:
        request_body = json.loads(body_str)
        datasets = request_body.get("datasets", [])

        # Column-Oriented → Row-Oriented 변환
        transformed_datasets: Dict[str, List[Dict]] = {}

        for dataset in datasets:
            set_id   = dataset.get("dataset_id")
            columns  = dataset.get("columns", [])
            row_list = dataset.get("values", [])

            transformed_datasets[set_id] = []

            for row in row_list:
                t_dataset = {}
                for col, val in zip(columns, row):
                    t_dataset[col] = val if val or val == 0 else None
                transformed_datasets[set_id].append(t_dataset)

        # ApiProcessModel 생성 후 request.state에 저장
        dt = {
            "id":                   request_body.get("id"),
            "gbm":                  request_body.get("gbm"),
            "job_id":               request_body.get("job_id"),
            "item_gbm":             request_body.get("item_gbm"),
            "post_action":          request_body.get("post_action"),
            "transformed_datasets": transformed_datasets
        }
        api_process_model = ApiProcessModel(**dt)
        request.state.api_process_model = api_process_model

    except json.JSONDecodeError:
        return JSONResponse(status_code=400, content={"detail": "Invalid JSON format"})
    except Exception as e:
        return JSONResponse(status_code=400, content={"detail": str(e)})

    response = await call_next(request)
    return response
```

---

### 4-6. app/schemas/common.py
```python
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import polars as pl

class ApiProcessModel(BaseModel):
    id:                   Optional[str] = None
    gbm:                  Optional[str] = None
    job_id:               Optional[str] = None
    item_gbm:             Optional[str] = None
    post_action:          Optional[str] = None
    transformed_datasets: Dict[str, List[Dict[str, Any]]] = {}

    def get_pl_df(self, dataset_id: str) -> pl.DataFrame:
        """특정 dataset_id의 데이터를 Polars DataFrame으로 반환"""
        data = self.transformed_datasets.get(dataset_id, [])
        if not data:
            return pl.DataFrame()
        return pl.DataFrame(data)

class CommonResponse(BaseModel):
    success: bool = True
    message: str = "OK"
    data:    Optional[Any] = None
```

---

### 4-7. app/schemas/auth.py
```python
from pydantic import BaseModel
from typing import Optional

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None
```

---

### 4-8. app/core/security.py
```python
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.config.settings import get_settings

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)

def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError:
        return None
```

---

### 4-9. app/config/container.py
```python
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from app.core.security import decode_token
from app.schemas.common import ApiProcessModel
from app.schemas.auth import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/gscm/v1/auth/login")

# JWT 토큰 검증 → 현재 사용자 반환
async def get_current_user(token: str = Depends(oauth2_scheme)) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception
    username = payload.get("sub")
    if username is None:
        raise credentials_exception
    return TokenData(username=username)

# 미들웨어에서 저장한 ApiProcessModel 꺼내기
def get_api_process_model(request: Request) -> ApiProcessModel:
    model = getattr(request.state, "api_process_model", None)
    if model is None:
        raise HTTPException(status_code=400, detail="Request body parsing failed")
    return model
```

---

### 4-10. app/repositories/mysql/connection.py
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config.settings import get_settings

settings = get_settings()

MYSQL_URL = (
    f"mysql+pymysql://{settings.mysql_user}:{settings.mysql_password}"
    f"@{settings.mysql_host}:{settings.mysql_port}/{settings.mysql_database}"
)

engine = create_engine(MYSQL_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_mysql_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

---

### 4-11. app/repositories/oracle/connection.py
```python
import cx_Oracle
from app.config.settings import get_settings

settings = get_settings()

def get_oracle_connection():
    """Oracle 연결 반환 (Read Only - GSCM)"""
    dsn = cx_Oracle.makedsn(
        settings.oracle_host,
        settings.oracle_port,
        service_name=settings.oracle_service
    )
    conn = cx_Oracle.connect(
        user=settings.oracle_user,
        password=settings.oracle_password,
        dsn=dsn
    )
    try:
        yield conn
    finally:
        conn.close()
```

---

### 4-12. app/repositories/kudu/connection.py
```python
from impala.dbapi import connect
from app.config.settings import get_settings

settings = get_settings()

def get_impala_connection():
    """Impala/Kudu 연결 반환 (NSCM R/W)"""
    conn = connect(
        host=settings.impala_host,
        port=settings.impala_port,
        database=settings.impala_database,
        user=settings.impala_user,
        password=settings.impala_password,
        auth_mechanism="PLAIN"
    )
    try:
        yield conn
    finally:
        conn.close()
```

---

### 4-13. app/api/v1/endpoints/auth.py
```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.schemas.auth import TokenResponse
from app.services.impl.auth_service import AuthService
from app.repositories.mysql.connection import get_mysql_db

router = APIRouter()

@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_mysql_db)
):
    svc = AuthService(db)
    token = svc.authenticate(form_data.username, form_data.password)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    return TokenResponse(access_token=token)
```

---

### 4-14. app/services/impl/auth_service.py
```python
from sqlalchemy.orm import Session
from app.core.security import verify_password, create_access_token
from typing import Optional

class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def authenticate(self, username: str, password: str) -> Optional[str]:
        # TODO: DB에서 사용자 조회 후 비밀번호 검증
        # user = self.db.query(UserModel).filter(UserModel.username == username).first()
        # if not user or not verify_password(password, user.hashed_password):
        #     return None
        # return create_access_token(data={"sub": username})

        # 임시 하드코딩 (개발용)
        if username == "admin" and password == "admin":
            return create_access_token(data={"sub": username})
        return None
```

---

### 4-15. app/api/v1/endpoints/asn/asn_router.py
```python
from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.schemas.common import ApiProcessModel
from app.config.container import get_api_process_model, get_current_user
from app.services.impl.asn_service import AsnService

router = APIRouter()

@router.post("/{gbm_code}")
async def processing(
    gbm_code: str,
    request: ApiProcessModel = Depends(get_api_process_model),
    current_user=Depends(get_current_user)
):
    svc = AsnService()

    if request.id == "gscm.asn.asn_header":
        df = request.get_pl_df("asn_header")
    elif request.id == "gscm.asn.asn_detail":
        df = request.get_pl_df("asn_detail")
    else:
        raise ValueError(f"No valid interface key - {request.id}")

    result = await svc.process(
        if_key=request.id,
        data_df=df,
        gbm_code=gbm_code,
        item_gbm=request.item_gbm,
        post_action=request.post_action
    )

    return JSONResponse(status_code=200, content=jsonable_encoder(result))
```

---

### 4-16. app/services/impl/asn_service.py
```python
import polars as pl
from typing import Optional

class AsnService:

    async def process(
        self,
        if_key: str,
        data_df: pl.DataFrame,
        gbm_code: str,
        item_gbm: Optional[str] = None,
        post_action: Optional[str] = None
    ) -> dict:
        # TODO: 실제 비즈니스 로직 구현
        # Oracle에서 기준 데이터 조회 후 Kudu에 저장하는 패턴 예시
        return {
            "if_key":      if_key,
            "gbm_code":    gbm_code,
            "row_count":   len(data_df),
            "post_action": post_action,
            "status":      "success"
        }
```

---

### 4-17. app/core/exceptions/handlers.py
```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

def register_exception_handlers(app: FastAPI):

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})
```

---

## 5. bod, plc 라우터/서비스

### bod_router.py (app/api/v1/endpoints/bod/bod_router.py)
asn_router.py 와 동일한 구조로 생성할 것.
`request.id` 분기 키는 `"gscm.bod.bod_header"`, `"gscm.bod.bod_detail"` 로 설정.

### plc_router.py (app/api/v1/endpoints/plc/plc_router.py)
asn_router.py 와 동일한 구조로 생성할 것.
`request.id` 분기 키는 `"gscm.plc.plc_header"`, `"gscm.plc.plc_detail"` 로 설정.

### bod_service.py, plc_service.py
asn_service.py 와 동일한 구조로 생성할 것.

---

## 6. 호출 흐름 요약

```
브라우저 POST /api/gscm/v1/asn/{gbm_code}
    ↓
[CORS 미들웨어]         → 출처 검증
    ↓
[process_time 미들웨어] → 시작시간 기록
    ↓
[parse_request 미들웨어]→ body 파싱, Column→Row 변환, request.state 저장
    ↓
[JWT 인증]              → get_current_user() 토큰 검증
    ↓
[asn_router.py]         → get_api_process_model()로 파싱된 데이터 꺼냄
    ↓
[AsnService.process()]  → 비즈니스 로직 실행
    ↓
[Oracle Repository]     → GSCM 기준 데이터 조회 (Read Only)
[Kudu Repository]       → NSCM 데이터 저장 (R/W)
    ↓
JSONResponse 반환
    ↓
[process_time 미들웨어] → 처리시간 헤더 추가
    ↓
브라우저 응답
```

---

## 7. 요청 Body 예시 (POST /api/gscm/v1/asn/ELECTRONICS)

```json
{
    "id": "gscm.asn.asn_header",
    "gbm": "ELECTRONICS",
    "job_id": "JOB_20240101_001",
    "item_gbm": "PART",
    "post_action": "save",
    "datasets": [
        {
            "dataset_id": "asn_header",
            "columns": ["asn_no", "supplier_code", "expected_date"],
            "values": [
                ["ASN-001", "SUP-A", "2024-01-15"],
                ["ASN-002", "SUP-B", "2024-01-16"]
            ]
        },
        {
            "dataset_id": "asn_detail",
            "columns": ["asn_no", "item_code", "qty"],
            "values": [
                ["ASN-001", "ITEM-001", 100],
                ["ASN-001", "ITEM-002", 50],
                ["ASN-002", "ITEM-003", 0]
            ]
        }
    ]
}
```

---

## 8. 실행 방법

```bash
# 1. 가상환경 생성
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 환경 선택 후 앱 실행
# 개발환경 (config.dev.yaml 사용)
APP_ENV=dev python app/main.py

# 운영환경 (config.prod.yaml 사용)
APP_ENV=prod python app/main.py

# Windows 환경변수 설정
set APP_ENV=dev
python app/main.py

# 5. API 문서 확인
# http://localhost:8000/docs
```

---

## 9. Claude Code 작업 지시사항

위 구조를 기반으로 아래 순서로 파일을 생성할 것:

1. 폴더 구조 전체 생성 (`__init__.py` 포함)
2. `conf/config.yaml`, `conf/config.dev.yaml`, `conf/config.prod.yaml` 생성
3. `requirements.txt` 생성
4. `app/config/settings.py` 생성 (yaml 로드 방식)
5. `app/core/security.py` 생성
6. `app/schemas/common.py`, `auth.py` 생성
7. `app/middleware/` 3개 파일 생성
8. `app/repositories/` mysql/oracle/kudu connection.py 생성
9. `app/config/container.py` 생성
10. `app/services/impl/` 4개 서비스 생성
11. `app/api/v1/endpoints/` 라우터 4개 생성
12. `app/api/v1/api.py` 생성
13. `app/main.py` 생성
14. `APP_ENV=dev python app/main.py` 실행 후 `/docs` 에서 동작 확인
