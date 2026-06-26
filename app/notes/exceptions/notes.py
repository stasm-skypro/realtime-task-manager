"""
Здесь определяются исключения, которые могут возникать при работе с заметками.
"""


class NoteNotFoundException(Exception):
    """
    Исключение, выбрасываемое, когда заметка не найдена.
    """
    pass


class AccessDeniedException(Exception):
    """
    Исключение, выбрасываемое при отказе в доступе к заметке.
    """
    pass


class NoteIntegrityException(Exception):
    """
    Исключение, выбрасываемое при нарушении целостности данных заметки.
    """
    pass
