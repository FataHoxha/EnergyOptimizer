from loguru import logger


class EnergyOptimizerException(Exception):
    def __init__(self, detail: str, status_code: int) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code
        logger.error(
            f"{self.__class__.__name__} raised: {detail} (status_code={status_code})"
        )


class BadRequestException(EnergyOptimizerException):
    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=400)


class NotFoundException(EnergyOptimizerException):
    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=404)


class InternalServerException(EnergyOptimizerException):
    def __init__(self, detail: str) -> None:
        super().__init__(detail, status_code=500)


class BatteryNotFound(NotFoundException):
    pass


class BatteryStatusOutdated(BadRequestException):
    pass


class BatteryInternalServerError(InternalServerException):
    pass


class ForecastNotFound(NotFoundException):
    pass


class ForecastInternalServerError(InternalServerException):
    pass
