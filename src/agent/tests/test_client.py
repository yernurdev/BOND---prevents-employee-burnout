import json

import httpx
import pytest

from bond_agent.client import Answer, GatewayClient, SignInError, Unavailable

USER = "u_8f3a2b1c9d0e"
BATCH = {"batch_id": "b1", "pseudo_user_id": USER}


class Server:
    def __init__(self):
        self.password = "right"
        self.user_id = USER
        self.token = 0
        self.valid = False
        self.batch_status = 202
        self.batches = []
        self.stopped = False

    def expire(self):
        self.valid = False

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/v1/auth/login":
            assert "Authorization" not in request.headers
            if json.loads(request.content)["password"] != self.password:
                return httpx.Response(401, json={"error": "invalid_credentials"})
            self.token, self.valid = self.token + 1, True
            return httpx.Response(200, json={"access_token": f"t{self.token}"})
        if not self.valid or request.headers.get("Authorization") != f"Bearer t{self.token}":
            return httpx.Response(401, json={"error": "unauthorized"})
        if request.url.path == "/api/v1/me":
            return httpx.Response(200, json={"user_id": self.user_id})
        if request.url.path == "/api/v1/me/agent":
            return httpx.Response(200, json={"stopped": self.stopped})
        assert request.url.path == "/api/v1/batches"
        if self.batch_status == 202:
            self.batches.append(json.loads(request.content))
        return httpx.Response(self.batch_status, json={})


@pytest.fixture
def server():
    return Server()


def connect(handler, password="right"):
    client = GatewayClient("http://test/api/v1", transport=httpx.MockTransport(handler))
    client.use_password("a@bond.test", password)
    return client


def test_sign_in_returns_the_pseudonymous_id(server):
    assert connect(server).sign_in() == USER


def test_wrong_password(server):
    with pytest.raises(SignInError):
        connect(server, "wrong").sign_in()


def test_signs_in_again_when_the_token_has_expired(server):
    client = connect(server)
    client.sign_in()
    server.expire()
    assert client.send(BATCH) is Answer.STORED
    assert server.batches == [BATCH]


def test_signs_in_by_itself_after_an_offline_start(server):
    assert connect(server).send(BATCH) is Answer.STORED


def test_does_not_send_data_to_another_account(server):
    server.user_id = "u_4d7e1f60a2b8"
    with pytest.raises(SignInError):
        connect(server).send(BATCH)
    assert server.batches == []


@pytest.mark.parametrize(
    ("status", "answer"), [(202, Answer.STORED), (400, Answer.REFUSED), (409, Answer.STOPPED)]
)
def test_final_answers(server, status, answer):
    server.batch_status = status
    assert connect(server).send(BATCH) is answer


def test_check_in_tells_if_the_user_pressed_stop(server):
    client = connect(server)
    assert client.check_in(USER, collecting=True) is False
    server.stopped = True
    server.expire()
    assert client.check_in(USER, collecting=True) is True


@pytest.mark.parametrize("status", [302, 403, 404, 429, 500, 503])
def test_other_answers_mean_try_later(server, status):
    server.batch_status = status
    with pytest.raises(Unavailable):
        connect(server).send(BATCH)


def test_no_connection():
    def broken(request):
        raise httpx.ConnectError("no route", request=request)

    with pytest.raises(Unavailable, match="ConnectError"):
        connect(broken).sign_in()


@pytest.mark.parametrize("body", [b"", b"[]", b"{}", b'{"access_token": 1}', b"<html>"])
def test_answer_that_is_not_from_the_gateway(body):
    with pytest.raises(Unavailable):
        connect(lambda request: httpx.Response(200, content=body)).sign_in()
