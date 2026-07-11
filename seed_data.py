import os
import sys
import django
import datetime
import bcrypt
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'movie_booking.settings')
django.setup()

from api.db import get_db, init_db


def seed():
    db = get_db()
    init_db()

    db.users.drop()
    db.movies.drop()
    db.theatres.drop()
    db.screens.drop()
    db.shows.drop()
    db.bookings.drop()

    print("Seeding users...")
    admin_pw = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    rahul_pw = bcrypt.hashpw('rahul123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    priya_pw = bcrypt.hashpw('priya123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    users = [
        {'name': 'Admin', 'email': 'admin@movies.com', 'phone': '9999999999', 'password': admin_pw, 'role': 'admin', 'createdAt': datetime.datetime.utcnow()},
        {'name': 'Rahul Sharma', 'email': 'rahul@gmail.com', 'phone': '9876543210', 'password': rahul_pw, 'role': 'customer', 'createdAt': datetime.datetime.utcnow()},
        {'name': 'Priya Verma', 'email': 'priya@gmail.com', 'phone': '9876543211', 'password': priya_pw, 'role': 'customer', 'createdAt': datetime.datetime.utcnow()},
    ]
    user_ids = []
    for u in users:
        r = db.users.insert_one(u)
        user_ids.append(str(r.inserted_id))
    print(f"  Inserted {len(users)} users")

    print("Seeding movies...")
    movies = [
        # Action
        {'title': 'Leo', 'genre': 'Action', 'language': 'Tamil', 'duration': '2h 44m', 'rating': '8.2', 'releaseDate': '2025-10-19', 'poster': 'https://image.tmdb.org/t/p/w500/2XUHC4lp3tDsgfFLFygNZ2x2Um9.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/MSNYxWe4u4en9vQ3oZIKQWKYHu.jpg', 'trailer': 'https://www.youtube.com/watch?v=Po3jStA673E', 'description': 'A man\'s mysterious past catches up with him when he is drawn into a bloody gang war.', 'cast': 'Vijay, Sanjay Dutt, Trisha', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Pushpa 2', 'genre': 'Action', 'language': 'Telugu', 'duration': '3h 10m', 'rating': '8.5', 'releaseDate': '2025-12-05', 'poster': 'https://image.tmdb.org/t/p/w500/bhxZj3y59cK7JtGdV285dhDRaMe.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/keC82cQ8q0ZHthrbvzWq04kGnbv.jpg', 'trailer': 'https://www.youtube.com/watch?v=BoeraGmxMUs', 'description': 'Pushpa Raj returns to face his greatest enemy SP Bhanwar Singh Shekhawat.', 'cast': 'Allu Arjun, Rashmika Mandanna, Fahadh Faasil', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Jawan', 'genre': 'Action', 'language': 'Hindi', 'duration': '2h 50m', 'rating': '8.3', 'releaseDate': '2025-09-07', 'poster': 'https://image.tmdb.org/t/p/w500/jFt1gS4BGHlK8xt76Y81Alp4dbt.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/5LtSjMNw6j3LkG29Oa4O0iY5U8.jpg', 'trailer': 'https://www.youtube.com/watch?v=COv52Qyctws', 'description': 'A man driven by a personal vendetta undertakes an audacious mission against a ruthless businessman.', 'cast': 'Shah Rukh Khan, Nayanthara, Vijay Sethupathi', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Pathaan', 'genre': 'Action', 'language': 'Hindi', 'duration': '2h 26m', 'rating': '7.8', 'releaseDate': '2025-01-25', 'poster': 'https://image.tmdb.org/t/p/w500/arf00BkwvXo0CFKbaD9OpqdE4Nu.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/9wRAIQeOv2qzcgpfvA4dYZKeezl.jpg', 'trailer': 'https://www.youtube.com/watch?v=vqu4z34wENw', 'description': 'An Indian spy takes on a ruthless mercenary who plans to attack India.', 'cast': 'Shah Rukh Khan, Deepika Padukone, John Abraham', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'RRR', 'genre': 'Action', 'language': 'Telugu', 'duration': '3h 7m', 'rating': '8.8', 'releaseDate': '2025-03-25', 'poster': 'https://image.tmdb.org/t/p/w500/u0XUBNQWlOvrh0Gd97ARGpIkL0.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/i0Y0wP8H6SRgjr6QmuwbtQbS24D.jpg', 'trailer': 'https://www.youtube.com/watch?v=NgBoMJy386M', 'description': 'A fictional story about two legendary Indian revolutionaries and their journey.', 'cast': 'Ram Charan, Jr. NTR, Alia Bhatt', 'createdAt': datetime.datetime.utcnow()},
        # Sci-Fi
        {'title': 'Kalki 2898 AD', 'genre': 'Sci-Fi', 'language': 'Telugu', 'duration': '3h', 'rating': '8.9', 'releaseDate': '2025-06-27', 'poster': 'https://image.tmdb.org/t/p/w500/rstcAnBeCkxNQjNp3YXrF6IP1tW.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/o8XSR1SONnjcsv84NRu6Mwsl5io.jpg', 'trailer': 'https://www.youtube.com/watch?v=kQDd1AhGIHk', 'description': 'In a dystopian future, a modern-day avatar of Vishnu embarks on an epic journey.', 'cast': 'Prabhas, Deepika Padukone, Amitabh Bachchan', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Avatar: The Way of Water', 'genre': 'Sci-Fi', 'language': 'English', 'duration': '3h 12m', 'rating': '8.7', 'releaseDate': '2025-12-16', 'poster': 'https://image.tmdb.org/t/p/w500/t6HIqrRAclMCA60NsSmeqe9RmNV.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/kJsPVzdyBrYHLomuNv5SJDXUQ2f.jpg', 'trailer': 'https://www.youtube.com/watch?v=d9MyW72ELq0', 'description': 'Jake Sully and Neytiri must protect their family and the Na\'vi from a returning threat.', 'cast': 'Sam Worthington, Zoe Saldaña, Sigourney Weaver', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Interstellar', 'genre': 'Sci-Fi', 'language': 'English', 'duration': '2h 49m', 'rating': '9.1', 'releaseDate': '2025-07-18', 'poster': 'https://image.tmdb.org/t/p/w500/yQvGrMoipbRoddT0ZR8tPoR7NfX.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/2ssWTSVklAEc98frZUQhgtGHx7s.jpg', 'trailer': 'https://www.youtube.com/watch?v=zSWdZVtXT7E', 'description': 'A team of explorers travel through a wormhole in space to ensure humanity\'s survival.', 'cast': 'Matthew McConaughey, Anne Hathaway, Jessica Chastain', 'createdAt': datetime.datetime.utcnow()},
        # Drama
        {'title': 'Baahubali 2', 'genre': 'Drama', 'language': 'Telugu', 'duration': '2h 47m', 'rating': '9.0', 'releaseDate': '2025-04-28', 'poster': 'https://image.tmdb.org/t/p/w500/21sC2assImQIYCEDA84Qh9d1RsK.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/whNjsTOUVg2lZLCKgGhnACnmV8E.jpg', 'trailer': 'https://www.youtube.com/watch?v=G62HrubdD6o', 'description': 'Shiva sets out to learn the truth about his father\'s death and claim his rightful throne.', 'cast': 'Prabhas, Rana Daggubati, Anushka Shetty', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'The Shawshank Redemption', 'genre': 'Drama', 'language': 'English', 'duration': '2h 22m', 'rating': '9.3', 'releaseDate': '2025-05-10', 'poster': 'https://image.tmdb.org/t/p/w500/9cqNxx0GxF0bflZmeSMuL5tnGzr.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/zfbjgQE1uSd9wiPTX4VzsLi0rGG.jpg', 'trailer': 'https://www.youtube.com/watch?v=PLl99DlL6b4', 'description': 'Two imprisoned men bond over a number of years, finding solace and eventual redemption through acts of common decency.', 'cast': 'Tim Robbins, Morgan Freeman', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Taare Zameen Par', 'genre': 'Drama', 'language': 'Hindi', 'duration': '2h 45m', 'rating': '8.7', 'releaseDate': '2025-08-15', 'poster': 'https://image.tmdb.org/t/p/w500/puHRt6Raovm5ujGCdwLWvRv4NHU.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/bPwdy3zaNnMdZ22u0WCcYu0xxgt.jpg', 'trailer': 'https://www.youtube.com/watch?v=64xV9l7O3cg', 'description': 'A young boy struggling with dyslexia finds an unlikely ally in his new art teacher.', 'cast': 'Darsheel Safary, Aamir Khan', 'createdAt': datetime.datetime.utcnow()},
        # Comedy
        {'title': '3 Idiots', 'genre': 'Comedy', 'language': 'Hindi', 'duration': '2h 50m', 'rating': '8.8', 'releaseDate': '2025-06-15', 'poster': 'https://image.tmdb.org/t/p/w500/66A9MqXOyVFCssoloscw79z8Tew.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/8gT3UKtglLVpu0YfccwbmXZ5Eis.jpg', 'trailer': 'https://www.youtube.com/watch?v=xvszmNXdM4w', 'description': 'Two friends embark on a quest to find their long-lost college buddy, reflecting on their student days.', 'cast': 'Aamir Khan, R. Madhavan, Sharman Joshi', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Hera Pheri', 'genre': 'Comedy', 'language': 'Hindi', 'duration': '2h 36m', 'rating': '8.5', 'releaseDate': '2025-07-20', 'poster': 'https://image.tmdb.org/t/p/w500/23MKGUPT5laTStim4TaGhfgSltu.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/AkfqKaD1KqfIqytxLvWlyKJRlEi.jpg', 'trailer': 'https://www.youtube.com/watch?v=WYmuqCPWLBg', 'description': 'Three broke men hatch a scheme to kidnap a baby for ransom, but things go hilariously wrong.', 'cast': 'Akshay Kumar, Suniel Shetty, Paresh Rawal', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Premam', 'genre': 'Comedy', 'language': 'Malayalam', 'duration': '2h 37m', 'rating': '8.3', 'releaseDate': '2025-09-05', 'poster': 'https://image.tmdb.org/t/p/w500/wfMgsfDrtouYOM6MbrkHtU96Xij.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/4vkgstaV6dWAJhGaBAH1MtgZsEK.jpg', 'trailer': 'https://www.youtube.com/watch?v=i6TSrhiuSJA', 'description': 'A young man navigates love and life through three different stages, each with a different woman.', 'cast': 'Nivin Pauly, Sai Pallavi, Madonna Sebastian', 'createdAt': datetime.datetime.utcnow()},
        # Horror
        {'title': 'Stree', 'genre': 'Horror', 'language': 'Hindi', 'duration': '2h 8m', 'rating': '7.9', 'releaseDate': '2025-08-30', 'poster': 'https://image.tmdb.org/t/p/w500/euhgW6hpDYw7nxFDjqHn0eKvQPX.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/4qgK44Ee1iRXTRp6w9LvMz76LJw.jpg', 'trailer': 'https://www.youtube.com/watch?v=gzeaGcLLl_A', 'description': 'A town is haunted by a female spirit who abducts men at night during a festival, leaving only their clothes behind.', 'cast': 'Rajkummar Rao, Shraddha Kapoor, Pankaj Tripathi', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Tumbbad', 'genre': 'Horror', 'language': 'Hindi', 'duration': '2h 8m', 'rating': '8.5', 'releaseDate': '2025-10-12', 'poster': 'https://image.tmdb.org/t/p/w500/vzjZAKozbDplHWcQXbXo0APKxst.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/l0YKBu3LaehIFzBNjseLjx7MbaN.jpg', 'trailer': 'https://www.youtube.com/watch?v=JZdjTHPULhg', 'description': 'A man\'s greed drives him to uncover a cursed treasure hidden in an ancient village, unleashing unspeakable horrors.', 'cast': 'Sohum Shah, Jyoti Malshe, Mohammad Samad', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Get Out', 'genre': 'Horror', 'language': 'English', 'duration': '1h 44m', 'rating': '8.1', 'releaseDate': '2025-11-01', 'poster': 'https://image.tmdb.org/t/p/w500/tFXcEccSQMf3lfhfXKSU9iRBpa3.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/o8dPH0ZSIyyViP6rjRX1djwCUwI.jpg', 'trailer': 'https://www.youtube.com/watch?v=DzfpyUB60YY', 'description': 'A young African-American visits his white girlfriend\'s parents for the weekend, where his uneasiness grows.', 'cast': 'Daniel Kaluuya, Allison Williams, Bradley Whitford', 'createdAt': datetime.datetime.utcnow()},
        # Thriller
        {'title': 'Kahaani', 'genre': 'Thriller', 'language': 'Hindi', 'duration': '2h 2m', 'rating': '8.5', 'releaseDate': '2025-07-25', 'poster': 'https://image.tmdb.org/t/p/w500/e2eQVOrdQ8k7yYjjHKHP2nlwbTu.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/ycRsscsENS6hTTRPlSv3YyBAkHD.jpg', 'trailer': 'https://www.youtube.com/watch?v=rsjamVgPoI8', 'description': 'A pregnant woman searches for her missing husband in Kolkata, uncovering dark secrets along the way.', 'cast': 'Vidya Balan, Nawazuddin Siddiqui', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Andhadhun', 'genre': 'Thriller', 'language': 'Hindi', 'duration': '2h 18m', 'rating': '8.7', 'releaseDate': '2025-08-10', 'poster': 'https://image.tmdb.org/t/p/w500/dy3K6hNvwE05siGgiLJcEiwgpdO.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/ArvKQJv3nEpnBoVyjWDUT7TtJOL.jpg', 'trailer': 'https://www.youtube.com/watch?v=Yw7ue1e23jM', 'description': 'A blind pianist unwittingly becomes entangled in the murder of a retired film actor.', 'cast': 'Ayushmann Khurrana, Tabu, Radhika Apte', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Gone Girl', 'genre': 'Thriller', 'language': 'English', 'duration': '2h 29m', 'rating': '8.1', 'releaseDate': '2025-09-15', 'poster': 'https://image.tmdb.org/t/p/w500/ts996lKsxvjkO2yiYG0ht4qAicO.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/iWak7wT0j6ycCc8lKr4NBz9c7n5.jpg', 'trailer': 'https://www.youtube.com/watch?v=2-_-1nJf8Vg', 'description': 'A man\'s wife disappears under suspicious circumstances, and media scrutiny reveals dark truths.', 'cast': 'Ben Affleck, Rosamund Pike, Neil Patrick Harris', 'createdAt': datetime.datetime.utcnow()},
        # Romance
        {'title': 'Rockstar', 'genre': 'Romance', 'language': 'Hindi', 'duration': '2h 39m', 'rating': '8.1', 'releaseDate': '2025-06-20', 'poster': 'https://image.tmdb.org/t/p/w500/cJZC9riwrdATBUonkZJZD6y9g40.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/3UseBwzKsUmMN37XcahJSVYRWkf.jpg', 'trailer': 'https://www.youtube.com/watch?v=LoXJpf14j2E', 'description': 'A young man\'s heartbreak transforms him into a legendary musician, as love and pain intertwine.', 'cast': 'Ranbir Kapoor, Nargis Fakhri', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Titanic', 'genre': 'Romance', 'language': 'English', 'duration': '3h 14m', 'rating': '8.6', 'releaseDate': '2025-12-19', 'poster': 'https://image.tmdb.org/t/p/w500/9xjZS2rlVxm8SFx8kPC3aIGCOYQ.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/xnHVX37XZEp33hhCbYlQFq7ux1J.jpg', 'trailer': 'https://www.youtube.com/watch?v=LuPB43YSgCs', 'description': 'A aristocratic woman falls for a poor artist aboard the ill-fated RMS Titanic.', 'cast': 'Leonardo DiCaprio, Kate Winslet', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Geetha Govindam', 'genre': 'Romance', 'language': 'Telugu', 'duration': '2h 31m', 'rating': '7.9', 'releaseDate': '2025-08-05', 'poster': 'https://image.tmdb.org/t/p/w500/sTreb0ajewXqeIqAyZ0IWtafoB5.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/2pJ9xW1mA7zRfrg9On9e8AekrQM.jpg', 'trailer': 'https://www.youtube.com/watch?v=LFRgJPHwN_8', 'description': 'A college lecturer misreads signals and falls for a headstrong woman who plays hard to get.', 'cast': 'Vijay Deverakonda, Rashmika Mandanna', 'createdAt': datetime.datetime.utcnow()},
        # Animation
        {'title': 'Inside Out 2', 'genre': 'Animation', 'language': 'English', 'duration': '1h 36m', 'rating': '8.2', 'releaseDate': '2025-06-14', 'poster': 'https://image.tmdb.org/t/p/w500/vpnVM9B6NMmQpWeZvzLvDESb2QY.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/p5ozvmdgsmbWe0H8Xk7Rc8SCwAB.jpg', 'trailer': 'https://www.youtube.com/watch?v=LEjhY15eCx0', 'description': 'Riley enters puberty and new emotions like Anxiety and Envy complicate her inner world.', 'cast': 'Amy Poehler, Maya Hawke, Ayo Edebiri', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Spider-Man: Across the Spider-Verse', 'genre': 'Animation', 'language': 'English', 'duration': '2h 20m', 'rating': '8.8', 'releaseDate': '2025-07-04', 'poster': 'https://image.tmdb.org/t/p/w500/8Vt6mWEReuy4Of61Lnj5Xj704m8.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/9xfDWXAUbFXQK585JvByT5pEAhe.jpg', 'trailer': 'https://www.youtube.com/watch?v=cqGjhVJWtEg', 'description': 'Miles Morales catapults across the Multiverse, where he encounters a team of Spider-People.', 'cast': 'Shameik Moore, Hailee Steinfeld, Oscar Isaac', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Coco', 'genre': 'Animation', 'language': 'English', 'duration': '1h 45m', 'rating': '8.9', 'releaseDate': '2025-11-22', 'poster': 'https://image.tmdb.org/t/p/w500/6Ryitt95xrO8KXuqRGm1fUuNwqF.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/g7CHF8gTLGooTbP4GznIGwaqAGL.jpg', 'trailer': 'https://www.youtube.com/watch?v=xlnPHQ3TLX8', 'description': 'A young boy journeys to the Land of the Dead to find his musician great-great-grandfather.', 'cast': 'Anthony Gonzalez, Gael García Bernal, Benjamin Bratt', 'createdAt': datetime.datetime.utcnow()},
        # Adventure
        {'title': 'Pirates of the Caribbean', 'genre': 'Adventure', 'language': 'English', 'duration': '2h 23m', 'rating': '8.1', 'releaseDate': '2025-05-20', 'poster': 'https://image.tmdb.org/t/p/w500/poHwCZeWzJCShH7tOjg8RIoyjcw.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/uRNgkJSkNBFbbn9fPsEjDIy8Sh3.jpg', 'trailer': 'https://www.youtube.com/watch?v=naQr0uTrH_s', 'description': 'A swashbuckling pirate captain embarks on epic adventures across the high seas.', 'cast': 'Johnny Depp, Orlando Bloom, Keira Knightley', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Indiana Jones', 'genre': 'Adventure', 'language': 'English', 'duration': '2h 35m', 'rating': '8.4', 'releaseDate': '2025-09-30', 'poster': 'https://image.tmdb.org/t/p/w500/ceG9VzoRAVGwivFU403Wc3AHRys.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/zPACwR32amTNvzId9qyapCWXYDJ.jpg', 'trailer': 'https://www.youtube.com/watch?v=gz4crpFaW4M', 'description': 'A legendary archaeologist races against time to find an ancient relic before the Nazis.', 'cast': 'Harrison Ford, Phoebe Waller-Bridge', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Dora and the Lost City of Gold', 'genre': 'Adventure', 'language': 'English', 'duration': '1h 42m', 'rating': '7.0', 'releaseDate': '2025-08-09', 'poster': 'https://image.tmdb.org/t/p/w500/xvYCZ740XvngXK0FNeSNVTJJJ5v.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/ltt9yiCGmCQZunmxtkhtPxzmDzx.jpg', 'trailer': 'https://www.youtube.com/watch?v=gUTtJjV852c', 'description': 'A teenage explorer navigates the Amazon jungle with her friends to find a lost Incan civilization.', 'cast': 'Isabela Merced, Eugenio Derbez, Michael Peña', 'createdAt': datetime.datetime.utcnow()},
        # Fantasy
        {'title': 'Harry Potter', 'genre': 'Fantasy', 'language': 'English', 'duration': '2h 32m', 'rating': '8.9', 'releaseDate': '2025-11-16', 'poster': 'https://image.tmdb.org/t/p/w500/wuMc08IPKEatf9rnMNXvIDxqP4W.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/1XAC6RPT01UX9EQGy2JVn5c8pgy.jpg', 'trailer': 'https://www.youtube.com/watch?v=l91Km49W9qI', 'description': 'A young wizard discovers his magical heritage and attends a school of witchcraft and wizardry.', 'cast': 'Daniel Radcliffe, Emma Watson, Rupert Grint', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Baahubali: The Beginning', 'genre': 'Fantasy', 'language': 'Telugu', 'duration': '2h 39m', 'rating': '8.2', 'releaseDate': '2025-07-10', 'poster': 'https://image.tmdb.org/t/p/w500/9BAjt8nSSms62uOVYn1t3C3dVto.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/e9ZEuHGHZ06AToHlfN1L7nejJ7W.jpg', 'trailer': 'https://www.youtube.com/watch?v=3NQRhE772b0', 'description': 'A young man raised in a remote waterfall village learns of his royal heritage and battles a tyrannical ruler.', 'cast': 'Prabhas, Rana Daggubati, Tamannaah', 'createdAt': datetime.datetime.utcnow()},
        {'title': 'Pan\'s Labyrinth', 'genre': 'Fantasy', 'language': 'English', 'duration': '1h 58m', 'rating': '8.5', 'releaseDate': '2025-10-20', 'poster': 'https://image.tmdb.org/t/p/w500/z7xXihu5wHuSMWymq5VAulPVuvg.jpg', 'banner': 'https://image.tmdb.org/t/p/w1280/6G6nqSW9S7EHA9HrYl0Z8uo2H7f.jpg', 'trailer': 'https://www.youtube.com/watch?v=jVZRnnVSQ8k', 'description': 'A young girl enters an eerie but captivating fantasy world while living in fascist Spain.', 'cast': 'Ivana Baquero, Sergi López, Maribel Verdú', 'createdAt': datetime.datetime.utcnow()},
    ]
    movie_ids = []
    for m in movies:
        r = db.movies.insert_one(m)
        movie_ids.append(str(r.inserted_id))
    print(f"  Inserted {len(movies)} movies")

    print("Seeding theatres...")
    theatres = [
        {'theatreName': 'PVR Cinemas', 'city': 'Hyderabad', 'address': 'HITEC City, Madhapur', 'screens': 5, 'createdAt': datetime.datetime.utcnow()},
        {'theatreName': 'INOX', 'city': 'Bengaluru', 'address': 'MG Road, Bengaluru', 'screens': 4, 'createdAt': datetime.datetime.utcnow()},
        {'theatreName': 'Cinepolis', 'city': 'Chennai', 'address': 'T. Nagar, Chennai', 'screens': 6, 'createdAt': datetime.datetime.utcnow()},
        {'theatreName': 'AMC Theatres', 'city': 'Hyderabad', 'address': 'Secunderabad', 'screens': 4, 'createdAt': datetime.datetime.utcnow()},
        {'theatreName': 'Sathyam Cinemas', 'city': 'Chennai', 'address': 'Royapettah, Chennai', 'screens': 5, 'createdAt': datetime.datetime.utcnow()},
    ]
    theatre_ids = []
    for t in theatres:
        r = db.theatres.insert_one(t)
        theatre_ids.append(str(r.inserted_id))
    print(f"  Inserted {len(theatres)} theatres")

    print("Seeding screens...")
    screens = []
    screen_ids = []
    for i, tid in enumerate(theatre_ids):
        num_screens = theatres[i]['screens']
        for j in range(1, min(num_screens, 3) + 1):
            s = {'theatreId': tid, 'screenName': f'Screen {j}', 'totalSeats': 120, 'createdAt': datetime.datetime.utcnow()}
            screens.append(s)
            r = db.screens.insert_one(s)
            screen_ids.append(str(r.inserted_id))
    print(f"  Inserted {len(screens)} screens")

    print("Seeding shows...")
    show_times = ['10:00 AM', '1:30 PM', '4:30 PM', '7:30 PM', '10:00 PM']
    dates = ['2026-07-15', '2026-07-16', '2026-07-17', '2026-07-18']
    prices = [250, 280, 300, 320, 350]
    show_ids = []
    for i, mid in enumerate(movie_ids):
        show = {
            'movieId': mid,
            'theatreId': theatre_ids[i % len(theatre_ids)],
            'screenId': screen_ids[i % len(screen_ids)],
            'showDate': dates[i % len(dates)],
            'showTime': show_times[i % len(show_times)],
            'ticketPrice': prices[i % len(prices)],
            'enabled': True,
            'createdAt': datetime.datetime.utcnow()
        }
        r = db.shows.insert_one(show)
        show_ids.append(str(r.inserted_id))
    print(f"  Inserted {len(show_ids)} shows")

    print("Seeding bookings...")
    bookings = [
        {'userId': user_ids[1], 'showId': show_ids[0], 'seats': ['A1', 'A2'], 'totalAmount': 500, 'paymentMethod': 'UPI', 'status': 'Confirmed', 'createdAt': datetime.datetime.utcnow()},
        {'userId': user_ids[2], 'showId': show_ids[1], 'seats': ['C5', 'C6', 'C7'], 'totalAmount': 900, 'paymentMethod': 'Credit Card', 'status': 'Confirmed', 'createdAt': datetime.datetime.utcnow()},
        {'userId': user_ids[1], 'showId': show_ids[2], 'seats': ['B3', 'B4'], 'totalAmount': 600, 'paymentMethod': 'Wallet', 'status': 'Confirmed', 'createdAt': datetime.datetime.utcnow()},
        {'userId': user_ids[2], 'showId': show_ids[3], 'seats': ['D1', 'D2', 'D3'], 'totalAmount': 960, 'paymentMethod': 'UPI', 'status': 'Cancelled', 'createdAt': datetime.datetime.utcnow()},
    ]
    for b in bookings:
        db.bookings.insert_one(b)
    print(f"  Inserted {len(bookings)} bookings")

    print("\nSeed completed successfully!")
    print("=" * 50)
    print("Login credentials:")
    print("  Admin:  admin@movies.com / admin123")
    print("  User 1: rahul@gmail.com / rahul123")
    print("  User 2: priya@gmail.com / priya123")
    print("=" * 50)


if __name__ == '__main__':
    seed()
