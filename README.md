# FastAPI GSCM/NSCM Project

FastAPI 레이어드 아키텍처 프로젝트.
MySQL(사용자/인증), Oracle(GSCM Read Only), Kudu/Impala(NSCM R/W) 3개 DB 사용.
JWT 인증 + 미들웨어 3개(CORS / 처리시간 / Column→Row 변환) + asn/bod/plc 도메인.

## 설정 구조

`settings` 는 **평탄(flat) 구조**로 접근한다 (`settings.app_name`, `settings.secret_key`,
`settings.mysql_user` 등). YAML 은 `app/jwt/cors/...` 로 중첩되어 있고,
`app/config/settings.py` 의 `get_settings()` 가 평탄 속성으로 매핑한다.

설정 로드 순서: `conf/config.yaml`(공통) + `conf/config.{APP_ENV}.yaml`(환경별) 딥 머지.

## 실행

```bash
# 1. 가상환경
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 실행 (개발)
set APP_ENV=dev              # Windows
# export APP_ENV=dev         # macOS/Linux
python app/main.py

# 4. 문서
# http://localhost:8000/docs
```

> Oracle(`cx_Oracle`)·Impala(`impyla`) 는 OS 레벨 클라이언트/드라이버가 필요하며,
> DB 연결은 실제 접속 시점에 일어나므로 앱 기동만으로는 해당 DB가 없어도 된다.

## 도메인 인터페이스 키

| 도메인 | request.id |
|--------|------------|
| asn | `gscm.asn.asn_header`, `gscm.asn.asn_detail` |
| bod | `gscm.bod.bod_header`, `gscm.bod.bod_detail` |
| plc | `gscm.plc.plc_header`, `gscm.plc.plc_detail` |

## 임시 로그인 (개발용)

`auth_service.py` 에 하드코딩됨: `admin` / `admin`
