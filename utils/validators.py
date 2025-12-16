"""Validation utilities for user input."""
import re

def validate_email(email):
    """
    Validate email format.
    Returns: (is_valid: bool, error_message: str)
    """
    if not email or not email.strip():
        return False, 'Email is required.'
    
    email = email.strip().lower()
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_pattern, email):
        return False, 'Invalid email format.'
    
    return True, None

def validate_password(password):
    """
    Validate password strength.
    Returns: (is_valid: bool, error_message: str)
    """
    if not password:
        return False, 'Password is required.'
    
    if len(password) < 6:
        return False, 'Password must be at least 6 characters long.'
    
    # Optional: Add more strength requirements
    # if not any(char.isdigit() for char in password):
    #     return False, 'Password must contain at least one number.'
    
    return True, None

def validate_username(username):
    """
    Validate username.
    Returns: (is_valid: bool, error_message: str)
    """
    if not username or not username.strip():
        return False, 'Username is required.'
    
    username = username.strip()
    
    if len(username) < 3:
        return False, 'Username must be at least 3 characters long.'
    
    if len(username) > 50:
        return False, 'Username must not exceed 50 characters.'
    
    # Allow only alphanumeric and underscores
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, 'Username can only contain letters, numbers, and underscores.'
    
    return True, None

def validate_book_data(title, author, category):
    """
    Validate book upload data.
    Returns: (is_valid: bool, error_message: str)
    """
    if not title or not title.strip():
        return False, 'Book title is required.'
    
    if not author or not author.strip():
        return False, 'Author name is required.'
    
    if not category or not category.strip():
        return False, 'Category is required.'
    
    if len(title.strip()) > 200:
        return False, 'Title is too long (max 200 characters).'
    
    if len(author.strip()) > 150:
        return False, 'Author name is too long (max 150 characters).'
    
    return True, None
