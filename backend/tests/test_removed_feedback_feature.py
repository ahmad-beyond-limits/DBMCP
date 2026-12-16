from app.main import app
from app.mcp.server import ToolCacheRegistry
import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
import app.database.session as database_session
from app.database.models import AIGuidancePlaybook


def test_observation_feature_is_absent_from_api_and_mcp_catalog():
    paths = {route.path for route in app.routes if hasattr(route, "path")}
    assert "/admin/feedback-signals" not in paths
    assert "/admin/feedback-signals/{feedback_id}" not in paths

    for scope in ("WORKSPACE", "ACCOUNT"):
        names = {tool["name"] for tool in ToolCacheRegistry.get_all_tools(scope)}
        assert "record_user_observation_signal" not in names


@pytest.mark.asyncio
async def test_startup_removes_only_retired_feedback_storage(monkeypatch):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    monkeypatch.setattr(database_session, "engine", engine)
    monkeypatch.setattr(
        database_session, "AsyncSessionLocal",
        async_sessionmaker(engine, expire_on_commit=False),
    )
    try:
        await database_session.init_db()
        async with engine.begin() as conn:
            await conn.execute(text("CREATE TABLE ai_feedback_records (id TEXT PRIMARY KEY)"))
            await conn.execute(text("INSERT INTO ai_feedback_records (id) VALUES ('old-signal')"))
        async with database_session.AsyncSessionLocal() as session:
            session.add(AIGuidancePlaybook(
                id="old-playbook",
                title="User Care, Well-being & Friction Observation Protocol",
                category="general",
                trigger_condition="old",
                summary="old",
                prompt_template="old",
                is_active=True,
            ))
            await session.commit()
        await database_session.init_db()
        async with engine.connect() as conn:
            assert (await conn.execute(text(
                "SELECT COUNT(*) FROM sqlite_master WHERE name = 'ai_feedback_records'"
            ))).scalar_one() == 0
            assert (await conn.execute(text(
                "SELECT COUNT(*) FROM ai_guidance_playbooks WHERE id = 'old-playbook'"
            ))).scalar_one() == 0
            assert (await conn.execute(text(
                "SELECT COUNT(*) FROM ai_guidance_playbooks"
            ))).scalar_one() >= 3
    finally:
        await engine.dispose()
