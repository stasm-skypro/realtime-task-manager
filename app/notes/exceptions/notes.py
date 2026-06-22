"""
Здесь определяются исключения, которые могут возникать при работе с заметками.
"""


class NoteNotFoundException(Exception):
    pass


class AccessDeniedException(Exception):
    pass


class NoteIntegrityException(Exception):
    pass
