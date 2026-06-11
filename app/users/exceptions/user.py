"""
Здесь определяются исключения, которые могут возникать при работе с пользователями.
"""


class UserNotFoundException(Exception):
    pass


class SecretVariablesFailedException(Exception):
    pass


class UserIntegrityException(Exception):
    pass
