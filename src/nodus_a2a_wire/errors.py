from __future__ import annotations


class A2AError(Exception):
    """Base class for all A2A protocol errors."""

    code: str
    http_status: int

    def __init__(self, message: str, code: str, http_status: int) -> None:
        super().__init__(message)
        self.code = code
        self.http_status = http_status

    def to_wire(self) -> dict:
        return {
            "error": {
                "code": self.code,
                "message": str(self),
                "details": [],
            }
        }


class VersionNotSupportedError(A2AError):
    def __init__(self, message: str) -> None:
        super().__init__(message, "VERSION_NOT_SUPPORTED", 400)


class ParseError(A2AError):
    def __init__(self, message: str) -> None:
        super().__init__(message, "INVALID_ARGUMENT", 400)


class ValidationError(A2AError):
    def __init__(self, message: str) -> None:
        super().__init__(message, "INVALID_ARGUMENT", 400)


class AuthError(A2AError):
    def __init__(self, message: str) -> None:
        super().__init__(message, "AUTHENTICATION_REQUIRED", 401)


class UnsupportedOperationError(A2AError):
    def __init__(self, message: str = "Operation not supported in v0.1") -> None:
        super().__init__(message, "UNSUPPORTED_OPERATION", 501)


class ToolNotFoundError(A2AError):
    def __init__(self, message: str) -> None:
        super().__init__(message, "NOT_FOUND", 404)


class InvalidToolCallError(A2AError):
    """A tool-call DataPart is malformed, e.g. its ``args`` is not an object (#4).

    Reported to the caller as an error DataPart, like an unknown tool, not as
    an HTTP 400: the A2A message itself is well-formed.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "INVALID_ARGUMENT", 400)


class ToolError(Exception):
    """Raise from a tool when its message is meant for the caller (#5).

    By default the server does not send a failing tool's exception text to the
    caller, because it can carry paths, hosts or credentials: the caller gets a
    generic message and an error id, and the exception is logged under that id.
    A ``ToolError``'s message is sent as written, so raise one for errors the
    caller should read ("no such customer", "quota exceeded").
    """
