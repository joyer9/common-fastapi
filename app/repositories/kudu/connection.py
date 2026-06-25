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
        auth_mechanism=settings.impala_auth_mechanism
    )
    try:
        yield conn
    finally:
        conn.close()
