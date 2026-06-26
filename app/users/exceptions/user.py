"""
Здесь определяются исключения, которые могут возникать при работе с пользователями.
"""


class UserNotFoundException(Exception):
    """
    Исключение, выбрасываемое, когда пользователь не найден.
    """
    pass


class SecretVariablesFailedException(Exception):
    """
    Исключение, выбрасываемое, когда секретные переменные не установлены.
    """
    pass


class UserIntegrityException(Exception):
    """
    Исключение, выбрасываемое при нарушении целостности данных пользователя.
    """
    pass
