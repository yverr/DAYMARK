class ValidationError(ValueError):
    """Input breaks a business rule (empty title, past deadline, ...)."""


class NotFoundError(LookupError):
    """The requested item does not exist."""