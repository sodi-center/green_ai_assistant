import pytest

from app.bootstrap import deps
from app.infrastructure.config.settings import Settings


def test_ensure_max_subscription_uses_domain_url(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: dict[str, str] = {}

    class FakeClient:
        def __init__(self, token: str) -> None:
            calls["token"] = token

        def ensure_webhook_subscription(self, url: str, secret: str) -> None:
            calls["url"] = url
            calls["secret"] = secret

        def close(self) -> None:
            calls["closed"] = "yes"

    monkeypatch.setattr(deps, "MaxClient", FakeClient)
    monkeypatch.setattr(
        deps,
        "get_settings",
        lambda: Settings(domain="bot.example.pro", max_bot_token="t", max_webhook_secret="s"),
    )

    deps.ensure_max_subscription()

    assert calls == {
        "token": "t",
        "url": "https://bot.example.pro/webhook",
        "secret": "s",
        "closed": "yes",
    }


def test_ensure_max_subscription_skips_without_domain(monkeypatch: pytest.MonkeyPatch) -> None:
    created: list[object] = []

    class FakeClient:
        def __init__(self, token: str) -> None:
            created.append(self)

    monkeypatch.setattr(deps, "MaxClient", FakeClient)
    monkeypatch.setattr(
        deps,
        "get_settings",
        lambda: Settings(domain="", max_bot_token="t", max_webhook_secret="s"),
    )

    deps.ensure_max_subscription()

    assert created == []
