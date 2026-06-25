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
class Settings:
    """평탄(flat) 구조 설정.

    YAML 은 app/jwt/cors/... 로 중첩되어 있지만, 애플리케이션 코드에서는
    settings.app_name, settings.secret_key, settings.mysql_user 처럼
    평탄한 속성으로 접근한다.
    """

    # app
    app_name: str
    app_env: str
    app_host: str
    app_port: int
    app_debug: bool
    app_version: str
    app_docs_url: str
    app_redoc_url: str

    # jwt
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    # cors
    cors_allow_origins: List[str]
    cors_allow_credentials: bool
    cors_allow_methods: List[str]
    cors_allow_headers: List[str]

    # mysql
    mysql_host: str
    mysql_port: int
    mysql_user: str
    mysql_password: str
    mysql_database: str
    mysql_pool_size: int
    mysql_max_overflow: int

    # oracle
    oracle_host: str
    oracle_port: int
    oracle_service: str
    oracle_user: str
    oracle_password: str
    oracle_readonly: bool

    # impala / kudu
    impala_host: str
    impala_port: int
    impala_database: str
    impala_user: str
    impala_password: str
    impala_auth_mechanism: str
    impala_use_ssl: bool

    # middleware
    middleware_process_time_header: str
    middleware_exclude_parse_paths: List[str]


@lru_cache()
def get_settings() -> Settings:
    cfg = load_yaml_config()
    app = cfg["app"]
    jwt = cfg["jwt"]
    cors = cfg["cors"]
    mysql = cfg["mysql"]
    oracle = cfg["oracle"]
    impala = cfg["impala"]
    middleware = cfg["middleware"]

    return Settings(
        # app
        app_name=app["name"],
        app_env=app["env"],
        app_host=app["host"],
        app_port=app["port"],
        app_debug=app["debug"],
        app_version=app["version"],
        app_docs_url=app["docs_url"],
        app_redoc_url=app["redoc_url"],
        # jwt
        secret_key=jwt["secret_key"],
        algorithm=jwt["algorithm"],
        access_token_expire_minutes=jwt["access_token_expire_minutes"],
        # cors
        cors_allow_origins=cors["allow_origins"],
        cors_allow_credentials=cors["allow_credentials"],
        cors_allow_methods=cors["allow_methods"],
        cors_allow_headers=cors["allow_headers"],
        # mysql
        mysql_host=mysql["host"],
        mysql_port=mysql["port"],
        mysql_user=mysql["user"],
        mysql_password=mysql["password"],
        mysql_database=mysql["database"],
        mysql_pool_size=mysql.get("pool_size", 5),
        mysql_max_overflow=mysql.get("max_overflow", 10),
        # oracle
        oracle_host=oracle["host"],
        oracle_port=oracle["port"],
        oracle_service=oracle["service"],
        oracle_user=oracle["user"],
        oracle_password=oracle["password"],
        oracle_readonly=oracle.get("readonly", True),
        # impala
        impala_host=impala["host"],
        impala_port=impala["port"],
        impala_database=impala["database"],
        impala_user=impala["user"],
        impala_password=impala["password"],
        impala_auth_mechanism=impala.get("auth_mechanism", "PLAIN"),
        impala_use_ssl=impala.get("use_ssl", False),
        # middleware
        middleware_process_time_header=middleware["process_time_header"],
        middleware_exclude_parse_paths=middleware["exclude_parse_paths"],
    )
