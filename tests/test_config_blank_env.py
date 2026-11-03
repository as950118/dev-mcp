import importlib

import pytest

import config


@pytest.fixture
def reload_config(monkeypatch):
    def _reload(**env):
        for key, value in env.items():
            monkeypatch.setenv(key, value)
        return importlib.reload(config)

    yield _reload
    monkeypatch.undo()
    importlib.reload(config)


def test_blank_env_values_fall_back_to_defaults(reload_config):
    cfg = reload_config(ES_HOST="", ES_PORT="", OPENSEARCH_PORT="", MCP_SERVER_PORT="")
    assert cfg.ELASTICSEARCH_CONFIG == {"host": "15.164.158.85", "port": 9200}
    assert cfg.OPENSEARCH_CONFIG["port"] == 9200
    assert cfg.MCP_SERVER_CONFIG["port"] == 5555


def test_set_env_values_still_win(reload_config):
    cfg = reload_config(ES_HOST="es.internal", ES_PORT="9201")
    assert cfg.ELASTICSEARCH_CONFIG == {"host": "es.internal", "port": 9201}
