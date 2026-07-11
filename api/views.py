import json
import os
import uuid
import bcrypt
import jwt
import datetime
from functools import wraps
from bson import ObjectId
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.shortcuts import render
from .db import get_db

import cloudinary
import cloudinary.uploader

cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET
)


def json_serial(obj):
    if isinstance(obj, ObjectId):
        return str(obj)
    if isinstance(obj, datetime.datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


def serialize(doc):
    if doc is None:
        return None
    if isinstance(doc, list):
        return [serialize(d) for d in doc]
    result = {}
    for k, v in doc.items():
        if isinstance(v, ObjectId):
            result[k] = str(v)
        elif isinstance(v, datetime.datetime):
            result[k] = v.isoformat()
        else:
            result[k] = v
    return result


def generate_token(user_id, role):
    payload = {
        'user_id': str(user_id),
        'role': role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token):
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def auth_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        payload = decode_token(token)
        if not payload:
            return JsonResponse({'error': 'Invalid or expired token'}, status=401)
        request.user_id = payload['user_id']
        request.user_role = payload['role']
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        payload = decode_token(token)
        if not payload:
            return JsonResponse({'error': 'Invalid or expired token'}, status=401)
        if payload['role'] != 'admin':
            return JsonResponse({'error': 'Admin access required'}, status=403)
        request.user_id = payload['user_id']
        request.user_role = payload['role']
        return view_func(request, *args, **kwargs)
    return wrapper


def parse_body(request):
    try:
        return json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return {}


# ==================== PAGE VIEWS ====================

def home_page(request):
    return render(request, 'api/index.html')

def login_page(request):
    return render(request, 'api/login.html')

def register_page(request):
    return render(request, 'api/register.html')

def movies_page(request):
    return render(request, 'api/movies.html')

def movie_detail_page(request, movie_id):
    return render(request, 'api/movie_detail.html', {'movie_id': movie_id})

def booking_page(request, show_id):
    return render(request, 'api/booking.html', {'show_id': show_id})

def bookings_page(request):
    return render(request, 'api/bookings.html')

def profile_page(request):
    return render(request, 'api/profile.html')

def admin_dashboard_page(request):
    return render(request, 'api/admin_dashboard.html')

def admin_movies_page(request):
    return render(request, 'api/admin_movies.html')

def admin_theatres_page(request):
    return render(request, 'api/admin_theatres.html')

def admin_shows_page(request):
    return render(request, 'api/admin_shows.html')

def admin_bookings_page(request):
    return render(request, 'api/admin_bookings.html')

def admin_users_page(request):
    return render(request, 'api/admin_users.html')


# ==================== AUTH APIs ====================

@csrf_exempt
@require_http_methods(["POST"])
def register(request):
    data = parse_body(request)
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    phone = data.get('phone', '').strip()
    password = data.get('password', '')

    if not name or not email or not password:
        return JsonResponse({'error': 'Name, email and password are required'}, status=400)

    db = get_db()
    if db.users.find_one({'email': email}):
        return JsonResponse({'error': 'Email already registered'}, status=400)

    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    user = {
        'name': name,
        'email': email,
        'phone': phone,
        'password': hashed.decode('utf-8'),
        'role': 'customer',
        'createdAt': datetime.datetime.utcnow()
    }
    result = db.users.insert_one(user)
    token = generate_token(result.inserted_id, 'customer')

    return JsonResponse({
        'message': 'Registration successful',
        'token': token,
        'user': {
            'id': str(result.inserted_id),
            'name': name,
            'email': email,
            'phone': phone,
            'role': 'customer'
        }
    }, status=201)


@csrf_exempt
@require_http_methods(["POST"])
def login(request):
    data = parse_body(request)
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return JsonResponse({'error': 'Email and password are required'}, status=400)

    db = get_db()
    user = db.users.find_one({'email': email})
    if not user:
        return JsonResponse({'error': 'Invalid credentials'}, status=401)

    if not bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        return JsonResponse({'error': 'Invalid credentials'}, status=401)

    token = generate_token(user['_id'], user['role'])
    return JsonResponse({
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': str(user['_id']),
            'name': user['name'],
            'email': user['email'],
            'phone': user.get('phone', ''),
            'role': user['role']
        }
    })


@csrf_exempt
@require_http_methods(["POST"])
@auth_required
def logout(request):
    return JsonResponse({'message': 'Logged out successfully'})


@require_http_methods(["GET"])
@auth_required
def get_profile(request):
    db = get_db()
    user = db.users.find_one({'_id': ObjectId(request.user_id)})
    if not user:
        return JsonResponse({'error': 'User not found'}, status=404)
    return JsonResponse({
        'user': {
            'id': str(user['_id']),
            'name': user['name'],
            'email': user['email'],
            'phone': user.get('phone', ''),
            'role': user['role']
        }
    })


@csrf_exempt
@require_http_methods(["PUT"])
@auth_required
def update_profile(request):
    data = parse_body(request)
    db = get_db()
    update_fields = {}
    if 'name' in data:
        update_fields['name'] = data['name']
    if 'phone' in data:
        update_fields['phone'] = data['phone']
    if 'email' in data:
        existing = db.users.find_one({'email': data['email'].lower(), '_id': {'$ne': ObjectId(request.user_id)}})
        if existing:
            return JsonResponse({'error': 'Email already in use'}, status=400)
        update_fields['email'] = data['email'].lower()

    if update_fields:
        db.users.update_one({'_id': ObjectId(request.user_id)}, {'$set': update_fields})

    user = db.users.find_one({'_id': ObjectId(request.user_id)})
    return JsonResponse({
        'message': 'Profile updated',
        'user': {
            'id': str(user['_id']),
            'name': user['name'],
            'email': user['email'],
            'phone': user.get('phone', ''),
            'role': user['role']
        }
    })


@csrf_exempt
@require_http_methods(["PUT"])
@auth_required
def change_password(request):
    data = parse_body(request)
    old_password = data.get('oldPassword', '')
    new_password = data.get('newPassword', '')

    if not old_password or not new_password:
        return JsonResponse({'error': 'Both passwords are required'}, status=400)

    db = get_db()
    user = db.users.find_one({'_id': ObjectId(request.user_id)})
    if not bcrypt.checkpw(old_password.encode('utf-8'), user['password'].encode('utf-8')):
        return JsonResponse({'error': 'Current password is incorrect'}, status=400)

    hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
    db.users.update_one({'_id': ObjectId(request.user_id)}, {'$set': {'password': hashed.decode('utf-8')}})
    return JsonResponse({'message': 'Password changed successfully'})


# ==================== FILE UPLOAD API ====================

@csrf_exempt
@require_http_methods(["POST"])
@admin_required
def upload_file(request):
    if 'file' not in request.FILES:
        return JsonResponse({'error': 'No file provided'}, status=400)

    file = request.FILES['file']
    file_type = request.POST.get('type', 'posters')
    ext = os.path.splitext(file.name)[1].lower()
    allowed = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    if ext not in allowed:
        return JsonResponse({'error': 'Only JPG, PNG, GIF, WebP allowed'}, status=400)

    if settings.CLOUDINARY_CLOUD_NAME:
        folder = f"movie_booking/{file_type}"
        result = cloudinary.uploader.upload(file, folder=folder, resource_type="image")
        url = result.get('secure_url', result.get('url', ''))
        return JsonResponse({'url': url, 'filename': file.name}, status=201)
    else:
        filename = f"{uuid.uuid4().hex}{ext}"
        upload_dir = os.path.join(settings.MEDIA_ROOT, file_type)
        os.makedirs(upload_dir, exist_ok=True)
        filepath = os.path.join(upload_dir, filename)

        with open(filepath, 'wb+') as dest:
            for chunk in file.chunks():
                dest.write(chunk)

        url = f"/media/{file_type}/{filename}"
        return JsonResponse({'url': url, 'filename': filename}, status=201)


# ==================== MOVIE APIs ====================

@csrf_exempt
@require_http_methods(["GET", "POST"])
def movies_list(request):
    db = get_db()
    if request.method == 'GET':
        query = {}
        genre = request.GET.get('genre')
        language = request.GET.get('language')
        search = request.GET.get('search')
        if genre:
            query['genre'] = genre
        if language:
            query['language'] = language
        if search:
            query['title'] = {'$regex': search, '$options': 'i'}
        movies = list(db.movies.find(query).sort('createdAt', -1))
        return JsonResponse({'movies': serialize(movies)})

    elif request.method == 'POST':
        data = parse_body(request)
        movie = {
            'title': data.get('title', ''),
            'genre': data.get('genre', ''),
            'language': data.get('language', ''),
            'duration': data.get('duration', ''),
            'rating': data.get('rating', ''),
            'releaseDate': data.get('releaseDate', ''),
            'poster': data.get('poster', ''),
            'banner': data.get('banner', ''),
            'trailer': data.get('trailer', ''),
            'description': data.get('description', ''),
            'cast': data.get('cast', ''),
            'createdAt': datetime.datetime.utcnow()
        }
        result = db.movies.insert_one(movie)
        movie['_id'] = result.inserted_id
        return JsonResponse({'message': 'Movie added', 'movie': serialize(movie)}, status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def movie_detail(request, movie_id):
    db = get_db()
    try:
        movie = db.movies.find_one({'_id': ObjectId(movie_id)})
    except:
        return JsonResponse({'error': 'Invalid movie ID'}, status=400)

    if not movie:
        return JsonResponse({'error': 'Movie not found'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'movie': serialize(movie)})

    elif request.method == 'PUT':
        data = parse_body(request)
        update_fields = {}
        for field in ['title', 'genre', 'language', 'duration', 'rating', 'releaseDate', 'poster', 'banner', 'trailer', 'description', 'cast']:
            if field in data:
                update_fields[field] = data[field]
        if update_fields:
            db.movies.update_one({'_id': ObjectId(movie_id)}, {'$set': update_fields})
        updated = db.movies.find_one({'_id': ObjectId(movie_id)})
        return JsonResponse({'message': 'Movie updated', 'movie': serialize(updated)})

    elif request.method == 'DELETE':
        db.movies.delete_one({'_id': ObjectId(movie_id)})
        return JsonResponse({'message': 'Movie deleted'})


# ==================== THEATRE APIs ====================

@csrf_exempt
@require_http_methods(["GET", "POST"])
def theatres_list(request):
    db = get_db()
    if request.method == 'GET':
        city = request.GET.get('city')
        query = {}
        if city:
            query['city'] = city
        theatres = list(db.theatres.find(query).sort('createdAt', -1))
        return JsonResponse({'theatres': serialize(theatres)})

    elif request.method == 'POST':
        data = parse_body(request)
        theatre = {
            'theatreName': data.get('theatreName', ''),
            'city': data.get('city', ''),
            'address': data.get('address', ''),
            'screens': int(data.get('screens', 1)),
            'createdAt': datetime.datetime.utcnow()
        }
        result = db.theatres.insert_one(theatre)
        theatre['_id'] = result.inserted_id
        return JsonResponse({'message': 'Theatre added', 'theatre': serialize(theatre)}, status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def theatre_detail(request, theatre_id):
    db = get_db()
    try:
        theatre = db.theatres.find_one({'_id': ObjectId(theatre_id)})
    except:
        return JsonResponse({'error': 'Invalid theatre ID'}, status=400)

    if not theatre:
        return JsonResponse({'error': 'Theatre not found'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'theatre': serialize(theatre)})

    elif request.method == 'PUT':
        data = parse_body(request)
        update_fields = {}
        for field in ['theatreName', 'city', 'address', 'screens']:
            if field in data:
                update_fields[field] = data[field]
        if update_fields:
            db.theatres.update_one({'_id': ObjectId(theatre_id)}, {'$set': update_fields})
        updated = db.theatres.find_one({'_id': ObjectId(theatre_id)})
        return JsonResponse({'message': 'Theatre updated', 'theatre': serialize(updated)})

    elif request.method == 'DELETE':
        db.screens.delete_many({'theatreId': theatre_id})
        db.theatres.delete_one({'_id': ObjectId(theatre_id)})
        return JsonResponse({'message': 'Theatre deleted'})


# ==================== SCREEN APIs ====================

@csrf_exempt
@require_http_methods(["GET", "POST"])
def screens_list(request):
    db = get_db()
    if request.method == 'GET':
        theatre_id = request.GET.get('theatreId')
        query = {}
        if theatre_id:
            query['theatreId'] = theatre_id
        screens = list(db.screens.find(query))
        return JsonResponse({'screens': serialize(screens)})

    elif request.method == 'POST':
        data = parse_body(request)
        screen = {
            'theatreId': data.get('theatreId', ''),
            'screenName': data.get('screenName', 'Screen 1'),
            'totalSeats': int(data.get('totalSeats', 120)),
            'createdAt': datetime.datetime.utcnow()
        }
        result = db.screens.insert_one(screen)
        screen['_id'] = result.inserted_id
        return JsonResponse({'message': 'Screen added', 'screen': serialize(screen)}, status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def screen_detail(request, screen_id):
    db = get_db()
    try:
        screen = db.screens.find_one({'_id': ObjectId(screen_id)})
    except:
        return JsonResponse({'error': 'Invalid screen ID'}, status=400)

    if not screen:
        return JsonResponse({'error': 'Screen not found'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'screen': serialize(screen)})

    elif request.method == 'PUT':
        data = parse_body(request)
        update_fields = {}
        for field in ['screenName', 'totalSeats', 'theatreId']:
            if field in data:
                update_fields[field] = data[field]
        if update_fields:
            db.screens.update_one({'_id': ObjectId(screen_id)}, {'$set': update_fields})
        updated = db.screens.find_one({'_id': ObjectId(screen_id)})
        return JsonResponse({'message': 'Screen updated', 'screen': serialize(updated)})

    elif request.method == 'DELETE':
        db.screens.delete_one({'_id': ObjectId(screen_id)})
        return JsonResponse({'message': 'Screen deleted'})


# ==================== SHOW APIs ====================

@csrf_exempt
@require_http_methods(["GET", "POST"])
def shows_list(request):
    db = get_db()
    if request.method == 'GET':
        movie_id = request.GET.get('movieId')
        theatre_id = request.GET.get('theatreId')
        query = {}
        if movie_id:
            query['movieId'] = movie_id
        if theatre_id:
            query['theatreId'] = theatre_id
        shows = list(db.shows.find(query).sort('showDate', 1))
        enriched = []
        for s in shows:
            movie = db.movies.find_one({'_id': ObjectId(s['movieId'])}) if s.get('movieId') else None
            theatre = db.theatres.find_one({'_id': ObjectId(s['theatreId'])}) if s.get('theatreId') else None
            screen = db.screens.find_one({'_id': ObjectId(s['screenId'])}) if s.get('screenId') else None
            s_data = serialize(s)
            s_data['movieTitle'] = movie['title'] if movie else ''
            s_data['theatreName'] = theatre['theatreName'] if theatre else ''
            s_data['screenName'] = screen['screenName'] if screen else ''
            enriched.append(s_data)
        return JsonResponse({'shows': enriched})

    elif request.method == 'POST':
        data = parse_body(request)
        show = {
            'movieId': data.get('movieId', ''),
            'theatreId': data.get('theatreId', ''),
            'screenId': data.get('screenId', ''),
            'showDate': data.get('showDate', ''),
            'showTime': data.get('showTime', ''),
            'ticketPrice': float(data.get('ticketPrice', 0)),
            'enabled': True,
            'createdAt': datetime.datetime.utcnow()
        }
        result = db.shows.insert_one(show)
        show['_id'] = result.inserted_id
        return JsonResponse({'message': 'Show created', 'show': serialize(show)}, status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def show_detail(request, show_id):
    db = get_db()
    try:
        show = db.shows.find_one({'_id': ObjectId(show_id)})
    except:
        return JsonResponse({'error': 'Invalid show ID'}, status=400)

    if not show:
        return JsonResponse({'error': 'Show not found'}, status=404)

    if request.method == 'GET':
        movie = db.movies.find_one({'_id': ObjectId(show['movieId'])}) if show.get('movieId') else None
        theatre = db.theatres.find_one({'_id': ObjectId(show['theatreId'])}) if show.get('theatreId') else None
        screen = db.screens.find_one({'_id': ObjectId(show['screenId'])}) if show.get('screenId') else None
        s_data = serialize(show)
        s_data['movieTitle'] = movie['title'] if movie else ''
        s_data['theatreName'] = theatre['theatreName'] if theatre else ''
        s_data['screenName'] = screen['screenName'] if screen else ''
        s_data['totalSeats'] = screen['totalSeats'] if screen else 120
        return JsonResponse({'show': s_data})

    elif request.method == 'PUT':
        data = parse_body(request)
        update_fields = {}
        for field in ['movieId', 'theatreId', 'screenId', 'showDate', 'showTime', 'ticketPrice', 'enabled']:
            if field in data:
                update_fields[field] = data[field]
        if update_fields:
            db.shows.update_one({'_id': ObjectId(show_id)}, {'$set': update_fields})
        updated = db.shows.find_one({'_id': ObjectId(show_id)})
        return JsonResponse({'message': 'Show updated', 'show': serialize(updated)})

    elif request.method == 'DELETE':
        db.shows.delete_one({'_id': ObjectId(show_id)})
        return JsonResponse({'message': 'Show deleted'})


@require_http_methods(["GET"])
def shows_by_movie(request, movie_id):
    db = get_db()
    shows = list(db.shows.find({'movieId': movie_id, 'enabled': True}).sort('showDate', 1))
    enriched = []
    for s in shows:
        theatre = db.theatres.find_one({'_id': ObjectId(s['theatreId'])}) if s.get('theatreId') else None
        screen = db.screens.find_one({'_id': ObjectId(s['screenId'])}) if s.get('screenId') else None
        s_data = serialize(s)
        s_data['theatreName'] = theatre['theatreName'] if theatre else ''
        s_data['screenName'] = screen['screenName'] if screen else ''
        enriched.append(s_data)
    return JsonResponse({'shows': enriched})


@require_http_methods(["GET"])
def shows_by_theatre(request, theatre_id):
    db = get_db()
    shows = list(db.shows.find({'theatreId': theatre_id, 'enabled': True}).sort('showDate', 1))
    enriched = []
    for s in shows:
        movie = db.movies.find_one({'_id': ObjectId(s['movieId'])}) if s.get('movieId') else None
        screen = db.screens.find_one({'_id': ObjectId(s['screenId'])}) if s.get('screenId') else None
        s_data = serialize(s)
        s_data['movieTitle'] = movie['title'] if movie else ''
        s_data['screenName'] = screen['screenName'] if screen else ''
        enriched.append(s_data)
    return JsonResponse({'shows': enriched})


# ==================== SEAT APIs ====================

@require_http_methods(["GET"])
def get_seats(request, show_id):
    db = get_db()
    try:
        show = db.shows.find_one({'_id': ObjectId(show_id)})
    except:
        return JsonResponse({'error': 'Invalid show ID'}, status=400)

    if not show:
        return JsonResponse({'error': 'Show not found'}, status=404)

    screen = db.screens.find_one({'_id': ObjectId(show['screenId'])}) if show.get('screenId') else None
    total_seats = screen['totalSeats'] if screen else 120

    rows = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
    seats_per_row = total_seats // len(rows)

    booked = list(db.bookings.find({'showId': show_id, 'status': {'$in': ['Confirmed', 'Pending']}}))
    booked_seats = []
    for b in booked:
        booked_seats.extend(b.get('seats', []))

    seat_layout = []
    for row in rows[:seats_per_row and len(rows)]:
        for num in range(1, seats_per_row + 1):
            seat_id = f"{row}{num}"
            seat_layout.append({
                'seatId': seat_id,
                'row': row,
                'number': num,
                'status': 'booked' if seat_id in booked_seats else 'available'
            })

    return JsonResponse({
        'show': serialize(show),
        'totalSeats': total_seats,
        'seatLayout': seat_layout,
        'bookedSeats': booked_seats,
        'ticketPrice': show.get('ticketPrice', 0)
    })


@csrf_exempt
@require_http_methods(["PUT"])
@auth_required
def book_seats(request):
    data = parse_body(request)
    show_id = data.get('showId', '')
    seats = data.get('seats', [])
    payment_method = data.get('paymentMethod', 'Cash')

    if not show_id or not seats:
        return JsonResponse({'error': 'Show ID and seats are required'}, status=400)

    db = get_db()
    try:
        show = db.shows.find_one({'_id': ObjectId(show_id)})
    except:
        return JsonResponse({'error': 'Invalid show ID'}, status=400)

    if not show:
        return JsonResponse({'error': 'Show not found'}, status=404)

    existing_bookings = list(db.bookings.find({'showId': show_id, 'status': {'$in': ['Confirmed', 'Pending']}}))
    booked_seats = []
    for b in existing_bookings:
        booked_seats.extend(b.get('seats', []))

    conflict = [s for s in seats if s in booked_seats]
    if conflict:
        return JsonResponse({'error': f'Seats already booked: {", ".join(conflict)}'}, status=400)

    ticket_price = show.get('ticketPrice', 0)
    total_amount = ticket_price * len(seats)

    booking = {
        'userId': request.user_id,
        'showId': show_id,
        'seats': seats,
        'totalAmount': total_amount,
        'paymentMethod': payment_method,
        'status': 'Confirmed',
        'createdAt': datetime.datetime.utcnow()
    }
    result = db.bookings.insert_one(booking)
    booking['_id'] = result.inserted_id

    return JsonResponse({
        'message': 'Booking confirmed',
        'booking': serialize(booking)
    }, status=201)


# ==================== BOOKING APIs ====================

@require_http_methods(["GET"])
@auth_required
def bookings_list(request):
    db = get_db()
    if request.user_role == 'admin':
        bookings = list(db.bookings.find().sort('createdAt', -1))
    else:
        bookings = list(db.bookings.find({'userId': request.user_id}).sort('createdAt', -1))

    enriched = []
    for b in bookings:
        show = db.shows.find_one({'_id': ObjectId(b['showId'])}) if b.get('showId') else None
        movie = db.movies.find_one({'_id': ObjectId(show['movieId'])}) if show and show.get('movieId') else None
        theatre = db.theatres.find_one({'_id': ObjectId(show['theatreId'])}) if show and show.get('theatreId') else None
        user = db.users.find_one({'_id': ObjectId(b['userId'])}) if b.get('userId') else None

        b_data = serialize(b)
        b_data['movieTitle'] = movie['title'] if movie else ''
        b_data['showDate'] = show.get('showDate', '') if show else ''
        b_data['showTime'] = show.get('showTime', '') if show else ''
        b_data['theatreName'] = theatre['theatreName'] if theatre else ''
        b_data['userName'] = user['name'] if user else ''
        enriched.append(b_data)

    return JsonResponse({'bookings': enriched})


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
@auth_required
def booking_detail(request, booking_id):
    db = get_db()
    try:
        booking = db.bookings.find_one({'_id': ObjectId(booking_id)})
    except:
        return JsonResponse({'error': 'Invalid booking ID'}, status=400)

    if not booking:
        return JsonResponse({'error': 'Booking not found'}, status=404)

    if request.method == 'GET':
        show = db.shows.find_one({'_id': ObjectId(booking['showId'])}) if booking.get('showId') else None
        movie = db.movies.find_one({'_id': ObjectId(show['movieId'])}) if show and show.get('movieId') else None
        theatre = db.theatres.find_one({'_id': ObjectId(show['theatreId'])}) if show and show.get('theatreId') else None
        screen = db.screens.find_one({'_id': ObjectId(show['screenId'])}) if show and show.get('screenId') else None
        user = db.users.find_one({'_id': ObjectId(booking['userId'])}) if booking.get('userId') else None

        b_data = serialize(booking)
        b_data['movieTitle'] = movie['title'] if movie else ''
        b_data['showDate'] = show.get('showDate', '') if show else ''
        b_data['showTime'] = show.get('showTime', '') if show else ''
        b_data['theatreName'] = theatre['theatreName'] if theatre else ''
        b_data['screenName'] = screen['screenName'] if screen else ''
        b_data['userName'] = user['name'] if user else ''
        return JsonResponse({'booking': b_data})

    elif request.method == 'PUT':
        data = parse_body(request)
        update_fields = {}
        if 'status' in data:
            update_fields['status'] = data['status']
        if update_fields:
            db.bookings.update_one({'_id': ObjectId(booking_id)}, {'$set': update_fields})
        updated = db.bookings.find_one({'_id': ObjectId(booking_id)})
        return JsonResponse({'message': 'Booking updated', 'booking': serialize(updated)})

    elif request.method == 'DELETE':
        db.bookings.delete_one({'_id': ObjectId(booking_id)})
        return JsonResponse({'message': 'Booking deleted'})


@csrf_exempt
@require_http_methods(["POST"])
@auth_required
def create_booking(request):
    return book_seats(request)


# ==================== DASHBOARD APIs ====================

@require_http_methods(["GET"])
@admin_required
def dashboard(request):
    db = get_db()
    total_movies = db.movies.count_documents({})
    total_theatres = db.theatres.count_documents({})
    total_screens = db.screens.count_documents({})
    total_shows = db.shows.count_documents({})
    total_bookings = db.bookings.count_documents({})
    total_users = db.users.count_documents({'role': 'customer'})

    today = datetime.datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    pipeline_today = [
        {'$match': {'createdAt': {'$gte': today}}},
        {'$group': {'_id': None, 'total': {'$sum': '$totalAmount'}}}
    ]
    today_result = list(db.bookings.aggregate(pipeline_today))
    today_revenue = today_result[0]['total'] if today_result else 0

    month_start = today.replace(day=1)
    pipeline_month = [
        {'$match': {'createdAt': {'$gte': month_start}}},
        {'$group': {'_id': None, 'total': {'$sum': '$totalAmount'}}}
    ]
    month_result = list(db.bookings.aggregate(pipeline_month))
    monthly_revenue = month_result[0]['total'] if month_result else 0

    return JsonResponse({
        'totalMovies': total_movies,
        'totalTheatres': total_theatres,
        'totalScreens': total_screens,
        'totalShows': total_shows,
        'totalBookings': total_bookings,
        'totalUsers': total_users,
        'todayRevenue': today_revenue,
        'monthlyRevenue': monthly_revenue
    })


@require_http_methods(["GET"])
@admin_required
def dashboard_revenue(request):
    db = get_db()
    pipeline = [
        {'$group': {
            '_id': {'$dateToString': {'format': '%Y-%m-%d', 'date': '$createdAt'}},
            'revenue': {'$sum': '$totalAmount'},
            'count': {'$sum': 1}
        }},
        {'$sort': {'_id': -1}},
        {'$limit': 30}
    ]
    results = list(db.bookings.aggregate(pipeline))
    revenue_data = [{'date': r['_id'], 'revenue': r['revenue'], 'count': r['count']} for r in results]
    return JsonResponse({'revenue': revenue_data})


@require_http_methods(["GET"])
@admin_required
def dashboard_top_movies(request):
    db = get_db()
    pipeline = [
        {'$lookup': {'from': 'shows', 'localField': 'showId', 'foreignField': '_id', 'as': 'show'}},
        {'$unwind': '$show'},
        {'$group': {
            '_id': '$show.movieId',
            'bookings': {'$sum': 1},
            'revenue': {'$sum': '$totalAmount'}
        }},
        {'$sort': {'bookings': -1}},
        {'$limit': 10}
    ]
    results = list(db.bookings.aggregate(pipeline))
    top_movies = []
    for r in results:
        movie = db.movies.find_one({'_id': ObjectId(r['_id'])}) if r['_id'] else None
        top_movies.append({
            'movieTitle': movie['title'] if movie else 'Unknown',
            'bookings': r['bookings'],
            'revenue': r['revenue']
        })
    return JsonResponse({'topMovies': top_movies})


# ==================== USER MANAGEMENT (Admin) ====================

@require_http_methods(["GET"])
@admin_required
def users_list(request):
    db = get_db()
    users = list(db.users.find({}, {'password': 0}).sort('createdAt', -1))
    return JsonResponse({'users': serialize(users)})


@csrf_exempt
@require_http_methods(["PUT"])
@admin_required
def user_toggle_block(request, user_id):
    db = get_db()
    try:
        user = db.users.find_one({'_id': ObjectId(user_id)})
    except:
        return JsonResponse({'error': 'Invalid user ID'}, status=400)

    if not user:
        return JsonResponse({'error': 'User not found'}, status=404)

    new_status = 'blocked' if user.get('status') != 'blocked' else 'active'
    db.users.update_one({'_id': ObjectId(user_id)}, {'$set': {'status': new_status}})
    return JsonResponse({'message': f'User {new_status}', 'status': new_status})


@csrf_exempt
@require_http_methods(["DELETE"])
@admin_required
def user_delete(request, user_id):
    db = get_db()
    db.users.delete_one({'_id': ObjectId(user_id)})
    return JsonResponse({'message': 'User deleted'})
