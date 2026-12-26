import threading
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any

import httpx

TIMEOUT_S = 10


class Unavailable(Exception):
    pass


class SignInError(Exception):
    pass


class LinkExpiredError(Exception):
    pass


@dataclass(frozen=True, slots=True)
class Link:
    secret: str
    url: str
    expires_in: int


class Answer(Enum):
    STORED = auto()
    REFUSED = auto()  # broken batch, no point in retrying
    STOPPED = auto()  # the user pressed Stop collecting


class GatewayClient:
    def __init__(self, url: str, transport: httpx.BaseTransport | None = None):
        self._sign_in: tuple[str, dict[str, str]] | None = None
        self._lock = threading.Lock()
        self._http = httpx.Client(base_url=url, timeout=TIMEOUT_S, transport=transport)

    def use_device(self, token: str) -> None:
        self._sign_in = ("/devices/token", {"device_token": token})

    def use_password(self, email: str, password: str) -> None:
        # only for the test accounts of make demo
        self._sign_in = ("/auth/login", {"email": email, "password": password})

    def close(self) -> None:
        self._http.close()

    def new_link(self, system: str, consent_version: int) -> Link:
        body = {"os": system, "consent_version": consent_version}
        response = self._request("POST", "/devices/link", json=body)
        return Link(
            _field(response, "secret"), _field(response, "url"), _field(response, "expires_in", int)
        )

    def pick_up_token(self, secret: str) -> str | None:
        """None = the user has not agreed yet."""
        response = self._request("POST", "/devices/pair", json={"secret": secret})
        if response.status_code == 202:
            return None
        if response.status_code == 404:
            raise LinkExpiredError
        return _field(response, "device_token")

    def sign_in(self) -> str:
        if self._sign_in is None:
            raise SignInError
        path, credentials = self._sign_in
        self._http.headers.pop("Authorization", None)
        response = self._request("POST", path, json=credentials)
        if response.status_code in (400, 401):
            raise SignInError
        self._http.headers["Authorization"] = f"Bearer {_field(response, 'access_token')}"
        return _field(self._request("GET", "/me"), "user_id")

    def send(self, batch: dict[str, Any]) -> Answer:
        response = self._post_as(batch["pseudo_user_id"], "/batches", batch)
        if response.status_code == 202:
            return Answer.STORED
        if response.status_code == 400:
            return Answer.REFUSED
        if response.status_code == 409:
            return Answer.STOPPED
        raise Unavailable(f"status {response.status_code}")

    def check_in(self, user_id: str, collecting: bool) -> bool:
        """True = the user pressed Stop collecting."""
        response = self._post_as(user_id, "/me/agent", {"collecting": collecting})
        return _field(response, "stopped", bool)

    def _post_as(self, user_id: str, path: str, body: dict[str, Any]) -> httpx.Response:
        with self._lock:  # two threads, one token
            response = self._request("POST", path, json=body)
            if response.status_code == 401:
                if self.sign_in() != user_id:
                    raise SignInError  # not our account anymore
                response = self._request("POST", path, json=body)
            return response

    def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        try:
            return self._http.request(method, path, **kwargs)
        except httpx.HTTPError as error:
            raise Unavailable(type(error).__name__) from None


def _field(response: httpx.Response, name: str, kind: type = str) -> Any:
    try:
        value = response.raise_for_status().json()[name]
    except (httpx.HTTPStatusError, ValueError, KeyError, TypeError):
        raise Unavailable(f"status {response.status_code}") from None
    if not isinstance(value, kind):
        raise Unavailable("wrong answer")
    return value
