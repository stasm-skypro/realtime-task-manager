"""
Здесь определяются исключения, которые могут возникать при работе с задачами.
"""


class TaskNotFoundException(Exception):
    pass


class AccessDeniedException(Exception):
    pass


class TaskIntegrityException(Exception):
    pass
