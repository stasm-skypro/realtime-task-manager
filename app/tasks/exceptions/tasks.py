"""
Здесь определяются исключения, которые могут возникать при работе с задачами.
"""


class TaskNotFoundException(Exception):
    """
    Исключение, выбрасываемое, когда задача не найдена.
    """
    pass


class AccessDeniedException(Exception):
    """
    Исключение, выбрасываемое при отказе в доступе к задаче.
    """
    pass


class TaskIntegrityException(Exception):
    """
    Исключение, выбрасываемое при нарушении целостности данных задачи.
    """
    pass
