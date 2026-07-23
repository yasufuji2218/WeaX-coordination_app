class ApiError(Exception):
    status_code = 500
    code = "api_error"
    public_message = "The request could not be completed."

    def __init__(self, public_message: str | None = None) -> None:
        if public_message:
            self.public_message = public_message
        super().__init__(self.public_message)


class ValidationError(ApiError):
    status_code = 400
    code = "validation_error"


class NotFoundError(ApiError):
    status_code = 404
    code = "not_found"


class ConfigurationError(ApiError):
    status_code = 503
    code = "feature_not_configured"


class UpstreamServiceError(ApiError):
    status_code = 502
    code = "upstream_service_error"
