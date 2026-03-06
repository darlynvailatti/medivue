class ServiceError(Exception):
    """Base for core service layer errors."""


class NotFoundError(ServiceError):
    """Raised when a requested resource does not exist or is not accessible."""

    def __init__(
        self,
        resource: str,
        identifier: int | str,
        message: str | None = None,
    ) -> None:
        self.resource = resource
        self.identifier = identifier
        super().__init__(message or f"{resource} not found: {identifier}")
