"""Configuração de testes com pytest."""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Adiciona src ao path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from app.core.config import settings
from app.core.database import Base
from app.api.deps import get_db  # Import from deps, not core.database
from app.main import app
from app.models import User, UserRole, Team, Athlete, Training, Attendance, Evaluation  # noqa: F401
from app.services.auth_service import AuthService


# Cria engine baseado na DATABASE_URL do settings (permite SQLite local e PostgreSQL no CI)
def _create_test_engine():
    """Cria engine de teste baseada na DATABASE_URL configurada."""
    database_url = settings.DATABASE_URL

    if database_url.startswith("sqlite"):
        # SQLite: usa StaticPool para compartilhar conexão em memória
        return create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    else:
        # PostgreSQL (ou outros): usa pool padrão
        # No CI, o DATABASE_URL aponta para o PostgreSQL de teste
        return create_engine(database_url, pool_pre_ping=True)


engine = _create_test_engine()
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Conexão compartilhada para toda a sessão de testes
_shared_connection = None


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Cria tabelas uma vez por sessão na conexão compartilhada."""
    global _shared_connection
    _shared_connection = engine.connect()
    Base.metadata.create_all(bind=_shared_connection)
    yield
    Base.metadata.drop_all(bind=_shared_connection)
    _shared_connection.close()
    _shared_connection = None


@pytest.fixture(scope="function")
def db_session():
    """
    Sessão isolada por teste usando SAVEPOINT (transação aninhada).
    Cada teste roda em um savepoint que é revertido no final.
    """
    global _shared_connection
    assert _shared_connection is not None, "setup_database deve rodar primeiro"

    # Inicia savepoint (transação aninhada)
    nested = _shared_connection.begin_nested()

    # Debug: check existing users
    check_session = TestingSessionLocal(bind=_shared_connection)
    from app.models.user import User
    existing_users = check_session.query(User).all()
    print(f"[DEBUG] Existing users at test start: {[(u.email, u.id) for u in existing_users]}")
    check_session.close()

    # Cria sessão vinculada à conexão compartilhada
    session = TestingSessionLocal(bind=_shared_connection)

    # Substitui commit por flush para não comitar a transação externa
    def mock_commit():
        print(f"[DEBUG] mock_commit called")
        session.flush()

    session.commit = mock_commit

    try:
        yield session
    finally:
        session.close()
        # Reverte para o savepoint, limpando todas as alterações do teste
        nested.rollback()


@pytest.fixture(scope="function")
def client(db_session):
    """Cliente de teste FastAPI que usa a sessão isolada do teste."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    """Cria usuário de teste (persiste na sessão isolada do teste)."""
    from app.core.security import get_password_hash
    user = User(
        name="Test Coach",
        email="coach@test.com",
        hashed_password=get_password_hash("testpass123"),
        role=UserRole.COACH,
    )
    db_session.add(user)
    db_session.flush()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(db_session, test_user):
    """Headers de autenticação para usuário de teste (gera token diretamente)."""
    auth_service = AuthService(db_session)
    token = auth_service.create_token(test_user)
    return {"Authorization": f"Bearer {token.access_token}"}


@pytest.fixture
def test_team(db_session, test_user):
    """Cria equipe de teste."""
    team = Team(
        name="Time Teste",
        category="adulto",
        coach_id=test_user.id,
    )
    db_session.add(team)
    db_session.flush()
    db_session.refresh(team)
    return team


@pytest.fixture
def test_athlete(db_session, test_team):
    """Cria atleta de teste."""
    from datetime import date
    athlete = Athlete(
        team_id=test_team.id,
        name="Atleta Teste",
        birth_date=date(2000, 1, 1),
        position="ponteiro",
    )
    db_session.add(athlete)
    db_session.flush()
    db_session.refresh(athlete)
    return athlete