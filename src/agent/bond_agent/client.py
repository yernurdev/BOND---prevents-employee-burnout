"""HTTP client of the gateway (src/backend/README.md)."""

from enum import Enum, auto
from typing import Any

import httpx

TIMEOUT_S = 10


class Unavailable(Exception):
    """The server cannot be reached or has a problem. Try again later."""


class SignInError(Exception):
    """The server does not accept the e-mail and password."""


class Answer(Enum):
    STORED = auto()  # saved now or already saved before
    REFUSED = auto()  # not valid, so it will never be accepted


class GatewayClient:
    """There is no refresh token, so the client signs in again when the token expires (15 minutes).

    For that the password stays in memory. It is never written to disk.
    """

    def __init__(
        self,
        url: str,
        email: str,
        password: str,
        transport: httpx.BaseTransport | None = None,
    ):
        self._credentials = {"email": email, "password": password}
        self._http = httpx.Client(base_url=url, timeout=TIMEOUT_S, transport=transport)

    def close(self) -> None:
        self._http.close()

    def sign_in(self) -> str:
        """Returns the pseudonymous ID of the account."""
        self._http.headers.pop("Authorization", None)
        response = self._request("POST", "/auth/login", json=self._credentials)
        if response.status_code in (400, 401):
            raise SignInError
        self._http.headers["Authorization"] = f"Bearer {_field(response, 'access_token')}"
        return _field(self._request("GET", "/me"), "user_id")

    def send(self, batch: dict[str, Any]) -> Answer:
        response = self._request("POST", "/batches", json=batch)
        if response.status_code == 401:
            if self.sign_in() != batch["pseudo_user_id"]:
                raise SignInError  # the account was replaced by another one
            response = self._request("POST", "/batches", json=batch)
        if response.status_code == 202:
            return Answer.STORED
        if response.status_code == 400:
            return Answer.REFUSED
        raise Unavailable(f"status {response.status_code}")

    def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        try:
            return self._http.request(method, path, **kwargs)
        except httpx.HTTPError as error:
            raise Unavailable(type(error).__name__) from None


def _field(response: httpx.Response, name: str) -> str:
    try:
        value = response.raise_for_status().json()[name]
    except (httpx.HTTPStatusError, ValueError, KeyError, TypeError):
        raise Unavailable(f"status {response.status_code}") from None
    if not isinstance(value, str):
        raise Unavailable("wrong answer")
    return value
