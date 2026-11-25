from string import punctuation


def validatePassword(password: str, confirm_password: str):
    if password != confirm_password:
        return "Passwords do not match"

    if len(password) < 12:
        return "Password must be at least 12 characters"

    if not any(character.isupper() for character in password):
        return "Password must be at least 1 upper character"

    if not any(character.islower() for character in password):
        return "Password must be at least 1 lower character"

    if not any(character.isdigit() for character in password):
        return "Password must be at least 1 number"

    if not any(character in punctuation for character in password):
        return "Password must be at least 1 special character"

    return None
