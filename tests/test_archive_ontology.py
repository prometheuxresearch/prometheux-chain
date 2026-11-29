"""Unit tests for archiving and unarchiving a project.

The backend is patched out, so nothing here reaches JarvisPy. Run with
``python -m pytest tests``.
"""
from unittest.mock import patch

import pytest

import prometheux_chain as px
from prometheux_chain.client.jarvispy_client import JarvisPyClient


class _Response:
    def __init__(self, body, status_code=200):
        self._body = body
        self.status_code = status_code
        self.text = str(body)

    def json(self):
        return self._body


@pytest.fixture
def send():
    with patch.object(JarvisPyClient, "_get_auth", return_value="t"), \
            patch.object(JarvisPyClient, "_send") as send:
        yield send


def test_archive_posts_the_ontology_id(send):
    send.return_value = _Response({"status": "success", "data": {
        "ontology_id": "o1", "archived": True, "archived_at": "2026-11-29T16:12:13+00:00"}})
    state = px.archive_ontology("o1")
    method, url = send.call_args.args
    assert (method, url.endswith("/api/v1/ontologies/archive")) == ("POST", True)
    assert send.call_args.kwargs["json"] == {"ontology_id": "o1"}
    assert state["archived"] is True


def test_unarchive_posts_the_ontology_id(send):
    send.return_value = _Response({"status": "success", "data": {
        "ontology_id": "o1", "archived": False, "archived_at": None}})
    state = px.unarchive_ontology("o1")
    assert send.call_args.args[1].endswith("/api/v1/ontologies/unarchive")
    assert send.call_args.kwargs["json"] == {"ontology_id": "o1"}
    assert state["archived"] is False


def test_an_unknown_ontology_raises(send):
    send.return_value = _Response({"status": "error", "message": "Ontology 'x' not found"}, 404)
    with pytest.raises(Exception, match="not found"):
        px.archive_ontology("x")
