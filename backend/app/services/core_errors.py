"""Shared service-layer errors for MarketFlow resources."""


class ResourceNotFoundError(LookupError):
    """Raised when a requested resource does not exist."""


class ForbiddenResourceError(PermissionError):
    """Raised when a user cannot access another owner's resource."""


class ResourceDatabaseError(RuntimeError):
    """Raised for safe database failures in resource services."""
