"""Database models"""

class User:
    def __init__(self, id, name, email):
        self.id = id
        self.name = name
        self.email = email

class Meeting:
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.title = kwargs.get('title')
        self.start_time = kwargs.get('start_time')
        self.end_time = kwargs.get('end_time')

class Task:
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.title = kwargs.get('title')
        self.due_date = kwargs.get('due_date')

class Reminder:
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.title = kwargs.get('title')
        self.remind_at = kwargs.get('remind_at')