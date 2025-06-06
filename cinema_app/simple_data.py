import os
import django
import random
from datetime import timedelta
from django.utils import timezone
from django.utils.text import slugify
from django.contrib.auth.models import User

# Django sozlamalarini o'rnatish
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'news.settings')
django.setup()

# Modellarni import qilish
from cinema_app.models import Movie, Genre

def malumot_qosh():
    # Foydalanuvchilar yaratish
    users = []
    for i in range(1, 10):
        user, created = User.objects.get_or_create(
            username=f'foydalanuvchi{i}',
            defaults={'password': 'parol123', 'email': f'foydalanuvchi{i}@example.com'}
        )
        
        users.append(user)

    # Kategoriyalar (inglizcha, o'zbekcha, ruscha nomlar bilan)
    category_names = [
        ('politics', 'Siyosat', 'Политика'),
        ('technology', 'Texnologiya', 'Технологии'),
        ('gadgets', 'Gadjet', 'Гаджеты'),
        ('travel', 'Sayohat', 'Путешествия'),
        ('business', 'Biznes', 'Бизнес'),
        ('sport', 'Sport', 'Спорт'),
        ('life-style', 'Turmush tarzi', 'Стиль жизни')
    ]
    categories = []
    for en_name, uz_name, ru_name in category_names:
        category, _ = Genre.objects.get_or_create(slug=slugify(en_name))
        category.save()
        categories.append(category)


    # Blog sarlavhalari (inglizcha, o'zbekcha, ruscha)
    blog_titles = {
        'Sarguzasht': [
            ('Yangi siyosat parlamentda bahs-munozaraga sabab bo\'ldi'),
            ('Saylov natijalari milliy kelajakni shakllantiradi'),
            ('Global sammit iqlim inqirozini muhokama qildi'),
            ('Savdo kelishuvi qarshilikka duch keldi'),
            ('Qonunchilik islohoti jadal davom etmoqda'),
            ('Diplomatik muzokaralar keskinlikni yumshatdi'),
            ('Byudjet rejasi sinchkovlik bilan tekshirilmoqda'),
        ],
        'jANGARI': [
            ('kino sanoati yangi texnologiyalar bilan rivojlanmoqda'),
            ('Yangi filmning premyerasi katta qiziqish uyg\'otdi'),
            ('O\'zbek kino yulduzlari xalqaro festivalda ishtirok etdi'),
            ('Texnologik yangiliklar kino sanoatiga ta\'sir qiladi'),
            ('Kino sanoatida yangi trendlarga e\'tibor qaratildi'),
            ('Film ishlab chiqarish jarayonlari haqida ma\'lumotlar'),
            ('Kino sanoatidagi innovatsiyalar va ularning ta\'siri'),
        ],
    }

    # Blog uchun namunaviy matn (uchta tilda)
    sample_text = {
        'en': (
            "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. "
            "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat."
        )
    }

    # Bloglar va izohlar yaratish
    for category in categories:
        category_name = category.safe_translation_getter('name', language_code='en')
        for i in range(10):
            # Blog obyektini yaratish (lekin hali saqlamaymiz)
            blog = Movie(
                category=category,
                status=Movie.StatusEnum.PUBLISHED if i % 2 == 0 else Movie.StatusEnum.DRAFT,
                datetime=timezone.now() - timedelta(days=i)
            )
            # Tarjimalarni o'rnatish
            blog.set_current_language('en')
            blog.title = blog_titles[category_name][i][0]
            blog.text = f"{blog_titles[category_name][i][0]}\n\n{sample_text['en']}"
            
            blog.save()
            # Bog'lanishlarni o'rnatish
            blog.like.set(random.sample(users, k=random.randint(0, 3)))
            blog.seen.set(random.sample(users, k=random.randint(1, 4)))

            blog.save()
            print(f"Blog '{blog.title}' yaratildi va saqlandi.")

    print("Namunaviy ma'lumotlar muvaffaqiyatli qo'shildi!")