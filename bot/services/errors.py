class GameError(Exception):
    """Ожидаемая ошибка игровой логики — текст показывается пользователю."""

    def __init__(self, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
