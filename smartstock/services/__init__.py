"""Service layer: business rules of SmartStock.

Views (routes) call services. Services check the rules and then call the
repositories. Services never build HTML and never read the request directly.
"""


class ValidationError(Exception):
    """Raised when user input breaks a business rule. The message is safe to
    show to the user."""
