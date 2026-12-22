"""Unit tests for concept saves the platform refuses until they are confirmed.

The backend is patched out, so nothing here reaches JarvisPy. Run with
``python -m pytest tests``.
"""
from unittest.mock import patch

import pytest

import prometheux_chain as px
from prometheux_chain.client.jarvispy_client import JarvisPyClient


class _Response:
    def __init__(self, status_code, body):
        self.status_code = status_code
        self._body = body
        self.text = str(body)

    def json(self):
        if isinstance(self._body, Exception):
            raise self._body
        return self._body


SHAPE_IMPACT = _Response(409, {
    "status": "conflict",
    "message": "Saving 'base' without B breaks the 1 concept that reads it: "
               "reader (reads 3 of its columns). Confirm to go ahead.",
    "data": {"errorCode": "SHAPE_IMPACT", "concept_name": "base",
             "lost_columns": ["B"], "readers": {"reader": "reads 3 of its columns"}},
})
SAVED = _Response(200, {"status": "success", "data": {"id": "base"}})


def _save(responses, **kwargs):
    with patch.object(JarvisPyClient, "_get_auth", return_value="t"), \
            patch.object(JarvisPyClient, "_send", side_effect=responses) as send:
        try:
            return px.save_concept("p1", "base(A, C) :- src(A, C).", **kwargs), send
        except Exception as exc:
            return exc, send


def test_a_refused_save_raises_a_conflict_carrying_the_platform_message():
    error, _ = _save([SHAPE_IMPACT])
    assert isinstance(error, px.ConceptConflictError)
    assert error.error_code == "SHAPE_IMPACT"
    assert str(error).startswith("Saving 'base' without B")
    assert error.data["readers"] == {"reader": "reads 3 of its columns"}


def test_the_confirmations_are_sent_only_when_asked_for():
    _, send = _save([SAVED])
    payload = send.call_args.kwargs["json"]
    assert "confirm_impact" not in payload and "override_global" not in payload

    _, send = _save([SAVED], confirm_impact=True, override_global=True)
    payload = send.call_args.kwargs["json"]
    assert payload["confirm_impact"] is True and payload["override_global"] is True


def test_a_conflict_without_a_code_is_a_name_conflict():
    error, _ = _save([_Response(409, {"status": "conflict", "message": "taken", "data": {}})])
    assert error.error_code == "CONCEPT_CONFLICT"


@pytest.mark.parametrize("body", [
    {"status": "busy", "data": {"errorCode": "ENGINE_BUSY"}, "message": "busy"},
    ValueError("not json"),
])
def test_any_other_409_keeps_the_generic_error(body):
    error, _ = _save([_Response(409, body)])
    assert not isinstance(error, px.ConceptConflictError)
    assert str(error).startswith("HTTP Error 409")
