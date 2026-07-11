import pymongo
from django.conf import settings

_client = None
_db = None


def get_client():
    global _client
    if _client is None:
        _client = pymongo.MongoClient(settings.MONGO_URI)
    return _client


def get_db():
    global _db
    if _db is None:
        _db = get_client()[settings.MONGO_DB_NAME]
    return _db


def init_db():
    db = get_db()
    db.users.create_index('email', unique=True)
    db.movies.create_index('title')
    db.shows.create_index([('movieId', 1), ('theatreId', 1)])
    db.bookings.create_index('userId')
    db.bookings.create_index('showId')
    db.theatres.create_index('city')
    db.screens.create_index('theatreId')
