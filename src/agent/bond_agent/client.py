from enum import Enum, auto
from typing import Any

import httpx

TIMEOUT_S = 10


class Unavailable(Exception):
    pass


class SignInError(Exception):
    pass


class Answer(Enum):
    STORED = auto()
    REFUSED = auto()  # broken batch, no point in retrying


class GatewayClient:
    # no refresh token yet, so we keep the password in memory and just log in again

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
                raise SignInError  # not our account anymore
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
