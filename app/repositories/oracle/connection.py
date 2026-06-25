# cx_Oracle 후속작 oracledb 사용 (별칭으로 기존 cx_Oracle API 유지, thin 모드라 Oracle 클라이언트 불필요)
import oracledb as cx_Oracle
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
