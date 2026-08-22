import random
from decimal import Decimal
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.hashers import make_password

from currency.models import Currency
from nation.models import Country, City
from category.models import Category
from attribute.models import Attribute, Choice
from payment.models import PaymentMethod
from users.models import User
from user_profile.models import UserProfile
from shop.models import Shop, ShopEmployee
from address.models import Address
from product.models import Product, ProductImage, ProductValue, FavoriteProduct
from banner.models import Banner
from cart.models import Cart, CartItem
from order.models import Order, OrderItem
from transaction.models import Transaction
from feedback.models import Feedback
from notification.models import Notification
from system_info.models import SystemInfo


random.seed(42)

# One image and one SVG, reused everywhere an image/icon is needed — these
# already exist on disk under MEDIA_ROOT from earlier manual testing.
IMAGE = 'products/images/OIP.jpeg'
SHOP_IMAGE = 'shop_images/House-3--Streamline-Ultimate.png'
ID_DOC_IMAGE = 'shop_images/Anil_Kumar_id_card.png'
SVG_ICON = 'attributes/icons/icon.svg'

PASSWORD = 'Password123!'


class Command(BaseCommand):
    help = 'Seed realistic demo data across the whole app for frontend testing.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding reference data...')
        currencies = self.seed_currencies()
        country, cities = self.seed_nation()
        shop_categories = self.seed_shop_categories()
        product_categories = self.seed_product_categories()
        attributes = self.seed_attributes(product_categories)
        payment_methods = self.seed_payment_methods()
        self.seed_system_info()

        self.stdout.write('Seeding users...')
        admin = self.seed_admin()
        owners = self.seed_owners(cities)
        drivers = self.seed_drivers()
        customers = self.seed_customers(cities)

        self.stdout.write('Seeding shops...')
        shops = self.seed_shops(owners, shop_categories, product_categories)
        employees = self.seed_employees(shops, cities)

        self.stdout.write('Seeding products...')
        products = self.seed_products(shops, product_categories, currencies, attributes)
        self.seed_extra_attribute_values(products, attributes)

        self.stdout.write('Seeding banners...')
        self.seed_banners(product_categories, products)

        self.stdout.write('Seeding addresses...')
        self.seed_addresses(customers, cities)

        self.stdout.write('Seeding carts & favorites...')
        self.seed_carts(customers, products)
        self.seed_favorites(customers, products)

        self.stdout.write('Seeding orders, transactions & reviews...')
        self.seed_orders(customers, drivers, payment_methods, products)

        self.stdout.write('Seeding notifications...')
        self.seed_notifications(customers, owners)

        self.stdout.write(self.style.SUCCESS('Done seeding demo data.'))

    # -----------------------------------------------------------------
    # Reference data
    # -----------------------------------------------------------------

    def seed_currencies(self):
        primary = Currency.objects.filter(is_primary=True).first()
        if not primary:
            primary = Currency.objects.create(
                name='Syrian Pound', symbol='SYP', exchange_rate=Decimal('1'), is_primary=True,
            )

        usd, _ = Currency.objects.get_or_create(
            symbol='USD',
            defaults={'name': 'US Dollar', 'exchange_rate': Decimal('130'), 'is_primary': False},
        )
        return [primary, usd]

    def seed_nation(self):
        country, _ = Country.objects.get_or_create(
            short_code='SY', defaults={'name': 'Syria'},
        )
        country.name_en = 'Syria'
        country.name_ar = 'سوريا'
        country.save()

        city_names = [
            ('Damascus', 'دمشق'),
            ('Aleppo', 'حلب'),
            ('Homs', 'حمص'),
            ('Lattakia', 'اللاذقية'),
            ('Hama', 'حماة'),
            ('Tartus', 'طرطوس'),
            ('Daraa', 'درعا'),
            ('Idlib', 'إدلب'),
        ]
        cities = []
        for name_en, name_ar in city_names:
            city, _ = City.objects.get_or_create(
                name_en=name_en, country=country, defaults={'name': name_en},
            )
            city.name_ar = name_ar
            city.save()
            cities.append(city)
        return country, cities

    def seed_shop_categories(self):
        data = [
            ('Electronics Store', 'متجر إلكترونيات'),
            ('Fashion Boutique', 'بوتيك أزياء'),
            ('Supermarket', 'سوبر ماركت'),
            ('Home & Furniture', 'المنزل والأثاث'),
            ('Beauty & Care', 'الجمال والعناية'),
            ('Sports Store', 'متجر رياضي'),
            ('Bookstore', 'مكتبة'),
        ]
        categories = []
        for name_en, name_ar in data:
            cat, created = Category.objects.get_or_create(
                name_en=name_en,
                related_to_shop=True,
                defaults={
                    'name': name_en,
                    'description_en': f'{name_en} shops on the platform.',
                    'description_ar': f'متاجر {name_ar} على المنصة.',
                    'icon': SVG_ICON,
                    'related_to_product': False,
                },
            )
            if created:
                cat.name_ar = name_ar
                cat.save()
            categories.append(cat)
        return categories

    def seed_product_categories(self):
        tree = [
            ('Electronics', 'إلكترونيات', [
                ('Mobile Phones', 'هواتف محمولة'),
                ('Laptops & Computers', 'حواسيب ولابتوبات'),
                ('Electronics Accessories', 'إكسسوارات إلكترونية'),
            ]),
            ('Fashion', 'أزياء', [
                ("Men's Clothing", 'ملابس رجالية'),
                ("Women's Clothing", 'ملابس نسائية'),
                ('Shoes', 'أحذية'),
            ]),
            ('Home & Kitchen', 'المنزل والمطبخ', [
                ('Furniture', 'أثاث'),
                ('Kitchen Appliances', 'أجهزة مطبخ'),
            ]),
            ('Beauty & Personal Care', 'الجمال والعناية الشخصية', []),
            ('Groceries', 'بقالة', []),
            ('Sports & Outdoors', 'رياضة وأنشطة خارجية', []),
            ('Books & Stationery', 'كتب وقرطاسية', []),
        ]

        categories = {}
        for top_en, top_ar, children in tree:
            top, created = Category.objects.get_or_create(
                name_en=top_en,
                related_to_product=True,
                parent=None,
                defaults={
                    'name': top_en,
                    'description_en': f'{top_en} products.',
                    'description_ar': f'منتجات {top_ar}.',
                    'icon': SVG_ICON,
                    'related_to_shop': False,
                },
            )
            if created:
                top.name_ar = top_ar
                top.save()
            categories[top_en] = top

            for child_en, child_ar in children:
                child, created = Category.objects.get_or_create(
                    name_en=child_en,
                    parent=top,
                    defaults={
                        'name': child_en,
                        'description_en': f'{child_en} under {top_en}.',
                        'description_ar': f'{child_ar} ضمن {top_ar}.',
                        'icon': SVG_ICON,
                        'related_to_product': True,
                        'related_to_shop': False,
                    },
                )
                if created:
                    child.name_ar = child_ar
                    child.save()
                categories[child_en] = child

        return categories

    def seed_attributes(self, product_categories):
        def make_attribute(name_en, name_ar, category, attr_type, is_base=False, choices=None):
            attribute, created = Attribute.objects.get_or_create(
                name_en=name_en,
                category=category,
                defaults={
                    'name': name_en,
                    'icon': SVG_ICON,
                    'type': attr_type,
                    'is_base': is_base,
                    'is_active': True,
                },
            )
            if created:
                attribute.name_ar = name_ar
                attribute.save()
                for choice_value in (choices or []):
                    Choice.objects.get_or_create(attribute=attribute, value=choice_value)
            return attribute

        attributes = {}
        attributes['brand'] = make_attribute(
            'Brand', 'العلامة التجارية', product_categories['Electronics'], Attribute.TYPE_STRING,
        )
        attributes['phone_storage'] = make_attribute(
            'Storage', 'سعة التخزين', product_categories['Mobile Phones'], Attribute.TYPE_SELECT,
            is_base=True, choices=['64GB', '128GB', '256GB', '512GB'],
        )
        attributes['phone_color'] = make_attribute(
            'Color', 'اللون', product_categories['Mobile Phones'], Attribute.TYPE_SELECT,
            is_base=True, choices=['Black', 'White', 'Blue', 'Green', 'Gold'],
        )
        attributes['laptop_ram'] = make_attribute(
            'RAM', 'الذاكرة العشوائية', product_categories['Laptops & Computers'], Attribute.TYPE_SELECT,
            is_base=True, choices=['8GB', '16GB', '32GB'],
        )
        attributes['laptop_storage'] = make_attribute(
            'Storage', 'سعة التخزين', product_categories['Laptops & Computers'], Attribute.TYPE_SELECT,
            choices=['256GB SSD', '512GB SSD', '1TB SSD'],
        )
        attributes['material'] = make_attribute(
            'Material', 'الخامة', product_categories['Fashion'], Attribute.TYPE_STRING,
        )
        attributes['men_size'] = make_attribute(
            'Size', 'المقاس', product_categories["Men's Clothing"], Attribute.TYPE_SELECT,
            is_base=True, choices=['S', 'M', 'L', 'XL', 'XXL'],
        )
        attributes['women_size'] = make_attribute(
            'Size', 'المقاس', product_categories["Women's Clothing"], Attribute.TYPE_SELECT,
            is_base=True, choices=['S', 'M', 'L', 'XL', 'XXL'],
        )
        attributes['shoe_size'] = make_attribute(
            'Size', 'المقاس', product_categories['Shoes'], Attribute.TYPE_SELECT,
            is_base=True, choices=['38', '39', '40', '41', '42', '43', '44', '45'],
        )

        # One of every remaining Attribute.TYPE_* — SELECT/STRING already
        # covered above, this fills in the rest so every type has at least
        # one real example wired to a category and a product.
        attributes['is_waterproof'] = make_attribute(
            'Is Waterproof', 'مقاوم للماء', product_categories['Electronics Accessories'], Attribute.TYPE_BOOLEAN,
        )
        attributes['weight_kg'] = make_attribute(
            'Weight (kg)', 'الوزن (كغ)', product_categories['Furniture'], Attribute.TYPE_NUMBER,
        )
        attributes['care_instructions'] = make_attribute(
            'Care Instructions', 'تعليمات العناية', product_categories["Women's Clothing"], Attribute.TYPE_STRING,
        )
        attributes['release_date'] = make_attribute(
            'Release Date', 'تاريخ الإصدار', product_categories['Mobile Phones'], Attribute.TYPE_DATE,
        )
        attributes['fresh_stock_time'] = make_attribute(
            'Fresh Stock Time', 'وقت التجهيز اليومي', product_categories['Groceries'], Attribute.TYPE_TIME,
        )
        attributes['next_restock_at'] = make_attribute(
            'Next Restock At', 'موعد إعادة التخزين القادم', product_categories['Kitchen Appliances'], Attribute.TYPE_DATETIME,
        )
        attributes['accent_color'] = make_attribute(
            'Accent Color', 'اللون المميز', product_categories['Furniture'], Attribute.TYPE_COLOR,
        )
        attributes['battery_life'] = make_attribute(
            'Battery Life (hours)', 'عمر البطارية (ساعات)', product_categories['Laptops & Computers'], Attribute.TYPE_NUMBER_RANGE,
        )
        attributes['warranty_period'] = make_attribute(
            'Warranty Period', 'فترة الضمان', product_categories['Electronics'], Attribute.TYPE_DATE_RANGE,
        )
        attributes['delivery_window'] = make_attribute(
            'Delivery Time Window', 'فترة التوصيل', product_categories['Groceries'], Attribute.TYPE_TIME_RANGE,
        )
        attributes['flash_sale_period'] = make_attribute(
            'Flash Sale Period', 'فترة التخفيض السريع', product_categories['Fashion'], Attribute.TYPE_DATETIME_RANGE,
        )

        return attributes

    def seed_payment_methods(self):
        methods = {}
        methods['cash'], _ = PaymentMethod.objects.get_or_create(
            type=PaymentMethod.TYPE_CASH,
            defaults={'name': 'Cash', 'name_ar': 'نقدًا', 'description_en': 'Pay in cash on delivery.',
                       'description_ar': 'الدفع نقدًا عند الاستلام.', 'icon': SVG_ICON, 'active': True},
        )
        methods['bank'], _ = PaymentMethod.objects.get_or_create(
            type=PaymentMethod.TYPE_BANK,
            defaults={'name': 'Bank Transfer', 'name_ar': 'تحويل بنكي',
                       'description_en': 'Pay via bank transfer.', 'description_ar': 'الدفع عبر تحويل بنكي.',
                       'bank_details': 'Bank: Demo Bank — IBAN: SY00 0000 0000 0000 0000 — Account: Demo Store',
                       'icon': SVG_ICON, 'active': True},
        )
        methods['sham_cash'], _ = PaymentMethod.objects.get_or_create(
            type=PaymentMethod.TYPE_SHAM_CASH,
            defaults={'name': 'Sham Cash', 'name_ar': 'شام كاش', 'description_en': 'Pay with Sham Cash wallet.',
                       'description_ar': 'الدفع عبر محفظة شام كاش.', 'icon': SVG_ICON, 'active': True},
        )
        methods['stripe'], _ = PaymentMethod.objects.get_or_create(
            type=PaymentMethod.TYPE_STRIPE,
            defaults={'name': 'Card Payment', 'name_ar': 'الدفع بالبطاقة',
                       'description_en': 'Pay by credit/debit card.', 'description_ar': 'الدفع ببطاقة ائتمان.',
                       'icon': SVG_ICON, 'active': True},
        )
        return methods

    def seed_system_info(self):
        if SystemInfo.objects.exists():
            return
        SystemInfo.objects.create(
            privacy_policy='This is a demo privacy policy for the platform. We respect your data and only use it to operate the service.',
            term_of_us='These are demo terms of use. By using this app you agree to the standard terms of the platform.',
            about_us='This is a demo e-commerce platform connecting local shops, customers, and delivery drivers.',
        )

    # -----------------------------------------------------------------
    # Users
    # -----------------------------------------------------------------

    def phone(self, n):
        return f'+9639{n:08d}'

    def get_or_create_user(self, phone_number, email, extra, profile=None):
        user = User.objects.filter(phone_number=phone_number).first()
        if not user:
            data = {'phone_number': phone_number, 'email': email, **extra}
            user = User.objects.create_user(**data)
        if profile is not None:
            UserProfile.objects.get_or_create(user=user, defaults=profile)
        return user

    def seed_admin(self):
        return self.get_or_create_user(
            self.phone(1), 'admin@demo-shop.com',
            {
                'password': PASSWORD,
                'is_admin': True,
                'is_staff': True,
                'is_superuser': True,
                'is_customer': False,
                'email_verified': True,
                'phone_number_verified': True,
            },
            profile={'first_name': 'Platform', 'last_name': 'Admin', 'gender': UserProfile.GENDER_MALE},
        )

    OWNERS_DATA = [
        ('Ahmad', 'Al-Khatib', 'أحمد', 'الخطيب', UserProfile.GENDER_MALE),
        ('Sara', 'Youssef', 'سارة', 'يوسف', UserProfile.GENDER_FEMALE),
        ('Khaled', 'Mansour', 'خالد', 'منصور', UserProfile.GENDER_MALE),
        ('Lina', 'Haddad', 'لينا', 'حداد', UserProfile.GENDER_FEMALE),
        ('Omar', 'Suleiman', 'عمر', 'سليمان', UserProfile.GENDER_MALE),
    ]

    def seed_owners(self, cities):
        owners = []
        for idx, (first_en, last_en, first_ar, last_ar, gender) in enumerate(self.OWNERS_DATA):
            phone = self.phone(100 + idx)
            user = self.get_or_create_user(
                phone, f'{first_en.lower()}.{last_en.lower()}@demo-shop.com',
                {
                    'password': PASSWORD,
                    'is_staff': True,
                    'staff_type': User.STAFF_OWNER,
                    'status_as_staff': User.STATUS_AS_STAFF_ACCEPTED,
                    'id_image': ID_DOC_IMAGE,
                    'paperwork_image': ID_DOC_IMAGE,
                    'email_verified': True,
                    'phone_number_verified': True,
                },
                profile={'first_name': first_en, 'last_name': last_en, 'gender': gender,
                         'birth_date': timezone.now().date() - timedelta(days=365 * random.randint(25, 50))},
            )
            owners.append(user)
        return owners

    EMPLOYEES_DATA = [
        ('Yousef', 'Nabil', UserProfile.GENDER_MALE),
        ('Rana', 'Idris', UserProfile.GENDER_FEMALE),
        ('Dana', 'Kassab', UserProfile.GENDER_FEMALE),
        ('Fares', 'Zeitoun', UserProfile.GENDER_MALE),
    ]

    def seed_employees(self, shops, cities):
        employees = []
        for idx, (first_en, last_en, gender) in enumerate(self.EMPLOYEES_DATA):
            if idx >= len(shops):
                break
            phone = self.phone(200 + idx)
            user = self.get_or_create_user(
                phone, f'{first_en.lower()}.{last_en.lower()}@demo-shop.com',
                {
                    'password': PASSWORD,
                    'is_staff': True,
                    'staff_type': User.STAFF_EMPLOYEE,
                    'status_as_staff': User.STATUS_AS_STAFF_ACCEPTED,
                    'email_verified': True,
                    'phone_number_verified': True,
                },
                profile={'first_name': first_en, 'last_name': last_en, 'gender': gender,
                         'birth_date': timezone.now().date() - timedelta(days=365 * random.randint(20, 40))},
            )
            shop = shops[idx]
            ShopEmployee.objects.get_or_create(shop=shop, user_profile=user.user_profile)
            employees.append(user)
        return employees

    DRIVERS_DATA = [
        ('Nabil', 'Saleh', UserProfile.GENDER_MALE),
        ('Fadi', 'Antoun', UserProfile.GENDER_MALE),
        ('Marwan', 'Deeb', UserProfile.GENDER_MALE),
    ]

    def seed_drivers(self):
        drivers = []
        for idx, (first_en, last_en, gender) in enumerate(self.DRIVERS_DATA):
            phone = self.phone(300 + idx)
            user = self.get_or_create_user(
                phone, f'{first_en.lower()}.{last_en.lower()}@demo-shop.com',
                {
                    'password': PASSWORD,
                    'is_driver': True,
                    'email_verified': True,
                    'phone_number_verified': True,
                },
                profile={'first_name': first_en, 'last_name': last_en, 'gender': gender,
                         'birth_date': timezone.now().date() - timedelta(days=365 * random.randint(22, 45))},
            )
            drivers.append(user)
        return drivers

    CUSTOMER_FIRST_NAMES = [
        ('Mohammad', 'محمد'), ('Ali', 'علي'), ('Hussein', 'حسين'), ('Yara', 'يارا'),
        ('Mariam', 'مريم'), ('Layla', 'ليلى'), ('Karim', 'كريم'), ('Nour', 'نور'),
        ('Rami', 'رامي'), ('Hala', 'هالة'), ('Bassel', 'باسل'), ('Dima', 'ديمة'),
        ('Tarek', 'طارق'), ('Rasha', 'رشا'), ('Samer', 'سامر'), ('Reem', 'ريم'),
        ('Ziad', 'زياد'), ('Salma', 'سلمى'), ('Firas', 'فراس'), ('Nada', 'ندى'),
    ]
    CUSTOMER_LAST_NAMES = [
        'Sabbagh', 'Homsi', 'Kurdi', 'Najjar', 'Barakat', 'Sharif', 'Zein',
        'Ghannam', 'Aswad', 'Rifai', 'Turkmani', 'Hamwi', 'Asaad', 'Younis',
    ]

    def seed_customers(self, cities):
        customers = []
        for idx, (first_en, first_ar) in enumerate(self.CUSTOMER_FIRST_NAMES):
            last_en = self.CUSTOMER_LAST_NAMES[idx % len(self.CUSTOMER_LAST_NAMES)]
            phone = self.phone(1000 + idx)
            verified = idx % 5 != 0  # most verified, a few not, for realism
            user = self.get_or_create_user(
                phone, f'{first_en.lower()}.{last_en.lower()}{idx}@demo-mail.com',
                {
                    'email_verified': verified,
                    'phone_number_verified': verified,
                },
                profile={'first_name': first_en, 'last_name': last_en,
                         'gender': UserProfile.GENDER_MALE if idx % 2 == 0 else UserProfile.GENDER_FEMALE,
                         'birth_date': timezone.now().date() - timedelta(days=365 * random.randint(18, 55))},
            )
            customers.append(user)
        return customers

    # -----------------------------------------------------------------
    # Shops
    # -----------------------------------------------------------------

    def seed_shops(self, owners, shop_categories, product_categories):
        cat_by_name = {c.name_en: c for c in shop_categories}

        def make_shop(owner, name, description, category_name, address, lat, lng, parent=None):
            shop = Shop.objects.filter(name=name, user_profile=owner.user_profile).first()
            if shop:
                return shop
            shop = Shop(
                user_profile=owner.user_profile,
                parent=parent,
                name=name,
                description=description,
                image=SHOP_IMAGE,
                address_description=address,
                latitude=Decimal(str(lat)),
                longitude=Decimal(str(lng)),
                is_active=True,
                is_base=(parent is None),
            )
            shop.save()
            shop.categories.set([cat_by_name[category_name]])
            return shop

        techzone = make_shop(
            owners[0], 'TechZone Electronics',
            'Your one-stop shop for phones, laptops, and electronics accessories.',
            'Electronics Store', 'Al-Mazzeh, Damascus', 33.5024, 36.2560,
        )
        fashion_house = make_shop(
            owners[1], 'Fashion House',
            'Trendy clothing and shoes for men and women.',
            'Fashion Boutique', 'Al-Aziziyah, Aleppo', 36.1955, 37.1602,
        )
        fresh_mart = make_shop(
            owners[2], 'Fresh Mart',
            'Fresh groceries delivered to your door.',
            'Supermarket', 'Al-Malki, Damascus', 33.5138, 36.2765,
        )
        fresh_mart_homs = make_shop(
            owners[2], 'Fresh Mart - Homs Branch',
            'Fresh groceries delivered to your door — Homs branch.',
            'Supermarket', 'Al-Waer, Homs', 34.7324, 36.6890,
            parent=fresh_mart,
        )
        home_comfort = make_shop(
            owners[3], 'Home Comfort',
            'Furniture and kitchen appliances for a cozy home.',
            'Home & Furniture', 'Al-Sheikh Daher, Lattakia', 35.5317, 35.7797,
        )
        glow_beauty = make_shop(
            owners[4], 'Glow Beauty',
            'Skincare, haircare, and fragrances.',
            'Beauty & Care', 'Al-Shaalan, Damascus', 33.5117, 36.2913,
        )

        return [techzone, fashion_house, fresh_mart, fresh_mart_homs, home_comfort, glow_beauty]

    # -----------------------------------------------------------------
    # Products
    # -----------------------------------------------------------------

    def seed_products(self, shops, cats, currencies, attrs):
        techzone, fashion_house, fresh_mart, fresh_mart_homs, home_comfort, glow_beauty = shops
        primary_currency = currencies[0]
        now = timezone.now()

        catalog = [
            # (shop, category_key, name_en, name_ar, price, quantity, status, attribute_values)
            (techzone, 'Mobile Phones', 'Galaxy Note Smartphone 128GB', 'هاتف جالاكسي نوت 128 جيجا', 299, 20, Product.STATUS_ACCEPTED,
                {'brand': 'Nova Tech', 'phone_storage': '128GB', 'phone_color': 'Black'}),
            (techzone, 'Mobile Phones', 'Nova Smartphone 256GB', 'هاتف نوفا 256 جيجا', 459, 15, Product.STATUS_ACCEPTED,
                {'brand': 'Nova Tech', 'phone_storage': '256GB', 'phone_color': 'Blue'}),
            (techzone, 'Mobile Phones', 'Nova Smartphone Lite 64GB', 'هاتف نوفا لايت 64 جيجا', 179, 0, Product.STATUS_OUT_OF_STOCK,
                {'brand': 'Nova Tech', 'phone_storage': '64GB', 'phone_color': 'White'}),
            (techzone, 'Laptops & Computers', 'UltraBook Pro 14 Laptop', 'لابتوب ألترابوك برو 14', 899, 10, Product.STATUS_ACCEPTED,
                {'brand': 'Nova Tech', 'laptop_ram': '16GB', 'laptop_storage': '512GB SSD'}),
            (techzone, 'Laptops & Computers', 'AirLight Laptop 13', 'لابتوب إيرلايت 13', 749, 12, Product.STATUS_ACCEPTED,
                {'brand': 'Nova Tech', 'laptop_ram': '8GB', 'laptop_storage': '256GB SSD'}),
            (techzone, 'Electronics Accessories', 'Wireless Earbuds Pro', 'سماعات لاسلكية برو', 59, 40, Product.STATUS_ACCEPTED,
                {'brand': 'Nova Tech'}),
            (techzone, 'Electronics Accessories', 'Fast Charger 65W', 'شاحن سريع 65 واط', 25, 60, Product.STATUS_ACCEPTED,
                {'brand': 'Nova Tech'}),
            (techzone, 'Electronics Accessories', 'Bluetooth Speaker Mini', 'مكبر صوت بلوتوث صغير', 39, 30, Product.STATUS_PENDING, {}),

            (fashion_house, "Men's Clothing", "Classic Men's Shirt", 'قميص رجالي كلاسيكي', 22, 50, Product.STATUS_ACCEPTED,
                {'material': 'Cotton', 'men_size': 'L'}),
            (fashion_house, "Men's Clothing", 'Slim Fit Jeans', 'جينز ضيق', 35, 45, Product.STATUS_ACCEPTED,
                {'material': 'Denim', 'men_size': 'M'}),
            (fashion_house, "Women's Clothing", 'Summer Dress', 'فستان صيفي', 40, 25, Product.STATUS_ACCEPTED,
                {'material': 'Linen', 'women_size': 'M'}),
            (fashion_house, "Women's Clothing", 'Casual Blouse', 'بلوزة كاجوال', 28, 30, Product.STATUS_ACCEPTED,
                {'material': 'Cotton', 'women_size': 'S'}),
            (fashion_house, 'Shoes', 'Running Sneakers', 'حذاء رياضي', 55, 35, Product.STATUS_ACCEPTED,
                {'material': 'Mesh', 'shoe_size': '42'}),
            (fashion_house, 'Shoes', 'Leather Loafers', 'حذاء جلدي', 65, 20, Product.STATUS_REJECTED,
                {'material': 'Leather', 'shoe_size': '43'}),
            (fashion_house, "Women's Clothing", 'Evening Gown', 'فستان سهرة', 90, 8, Product.STATUS_DRAFT, {}),

            (fresh_mart, 'Groceries', 'Basmati Rice 5kg', 'أرز بسمتي 5 كغ', 8, 100, Product.STATUS_ACCEPTED, {}),
            (fresh_mart, 'Groceries', 'Olive Oil 1L', 'زيت زيتون 1 لتر', 12, 80, Product.STATUS_ACCEPTED, {}),
            (fresh_mart, 'Groceries', 'Green Tea Pack', 'شاي أخضر', 4, 120, Product.STATUS_ACCEPTED, {}),
            (fresh_mart, 'Groceries', 'Mixed Nuts 500g', 'مكسرات مشكلة 500غ', 9, 70, Product.STATUS_ACCEPTED, {}),
            (fresh_mart, 'Groceries', 'Honey Jar 1kg', 'عسل 1 كغ', 15, 40, Product.STATUS_ACCEPTED, {}),

            (fresh_mart_homs, 'Groceries', 'Basmati Rice 5kg (Homs)', 'أرز بسمتي 5 كغ (حمص)', 8.5, 60, Product.STATUS_ACCEPTED, {}),
            (fresh_mart_homs, 'Groceries', 'Fresh Dates 1kg', 'تمر طازج 1 كغ', 10, 50, Product.STATUS_ACCEPTED, {}),

            (home_comfort, 'Furniture', '3-Seat Sofa', 'كنبة ثلاثية', 450, 6, Product.STATUS_ACCEPTED, {}),
            (home_comfort, 'Furniture', 'Wooden Dining Table', 'طاولة طعام خشبية', 320, 5, Product.STATUS_ACCEPTED, {}),
            (home_comfort, 'Kitchen Appliances', 'Electric Kettle', 'غلاية كهربائية', 18, 45, Product.STATUS_ACCEPTED, {}),
            (home_comfort, 'Kitchen Appliances', 'Blender 500W', 'خلاط 500 واط', 34, 25, Product.STATUS_ACCEPTED, {}),
            (home_comfort, 'Kitchen Appliances', 'Non-Stick Pan Set', 'طقم مقالي غير لاصقة', 42, 20, Product.STATUS_PENDING, {}),

            (glow_beauty, 'Beauty & Personal Care', 'Hydrating Face Cream', 'كريم ترطيب الوجه', 16, 55, Product.STATUS_ACCEPTED, {}),
            (glow_beauty, 'Beauty & Personal Care', 'Vitamin C Serum', 'سيروم فيتامين سي', 24, 40, Product.STATUS_ACCEPTED, {}),
            (glow_beauty, 'Beauty & Personal Care', 'Shampoo & Conditioner Set', 'طقم شامبو وبلسم', 19, 35, Product.STATUS_ACCEPTED, {}),
            (glow_beauty, 'Beauty & Personal Care', 'Perfume 50ml', 'عطر 50 مل', 45, 18, Product.STATUS_ACCEPTED, {}),
        ]

        products = []
        for shop, cat_key, name_en, name_ar, price, qty, status, attr_values in catalog:
            existing = Product.objects.filter(shop=shop, name_en=name_en).first()
            if existing:
                products.append(existing)
                continue

            product = Product(
                shop=shop,
                category=cats[cat_key],
                name_en=name_en,
                name_ar=name_ar,
                description_en=f'{name_en} — great quality, available now at {shop.name}.',
                description_ar=f'{name_ar} — جودة عالية، متوفر الآن في {shop.name}.',
                cover_image=IMAGE,
                status=status,
                price=Decimal(str(price)),
                currency=primary_currency,
                quantity=qty,
            )
            if status in (Product.STATUS_ACCEPTED, Product.STATUS_OUT_OF_STOCK):
                product.submitted_at = now - timedelta(days=10)
                product.accepted_at = now - timedelta(days=9)
            elif status == Product.STATUS_PENDING:
                product.submitted_at = now - timedelta(hours=6)
            elif status == Product.STATUS_REJECTED:
                product.submitted_at = now - timedelta(days=5)
                product.rejected_at = now - timedelta(days=4)
                product.rejection_message = 'Product photos do not meet quality guidelines. Please resubmit with clearer images.'

            product.save()

            ProductImage.objects.create(product=product, image=IMAGE)

            for attr_key, value in attr_values.items():
                attribute = attrs[attr_key]
                ProductValue.objects.create(product=product, attribute=attribute, value=value)

            products.append(product)

        return products

    def seed_extra_attribute_values(self, products, attrs):
        '''
        Adds one real value for every remaining Attribute.TYPE_* (boolean,
        number, date, time, datetime, color, and all four *_range types) on
        a handful of already-seeded products, so each type actually shows up
        somewhere instead of just existing as an unused Attribute row.

        Note: min/max on a *_RANGE attribute are compared as plain strings by
        product/attribute_validators.py (not parsed to int/date first), so
        e.g. '6' vs '10' would wrongly fail as "6 is bigger than 10" — zero
        padding (or same digit-count values) sidesteps that.
        '''
        by_name = {p.name_en: p for p in products}

        def set_value(product_name, attribute_key, value=None, min=None, max=None):
            product = by_name.get(product_name)
            if not product:
                return
            attribute = attrs[attribute_key]
            if ProductValue.objects.filter(product=product, attribute=attribute).exists():
                return
            ProductValue.objects.create(product=product, attribute=attribute, value=value, min=min, max=max)

        set_value('Wireless Earbuds Pro', 'is_waterproof', value='true')
        set_value('Fast Charger 65W', 'is_waterproof', value='false')

        set_value('3-Seat Sofa', 'weight_kg', value='45.5')
        set_value('Wooden Dining Table', 'weight_kg', value='32')

        set_value('Summer Dress', 'care_instructions', value='Hand wash cold, hang dry.')
        set_value('Casual Blouse', 'care_instructions', value='Machine wash gentle cycle, do not bleach.')

        set_value('Galaxy Note Smartphone 128GB', 'release_date', value='2025-03-15')
        set_value('Nova Smartphone 256GB', 'release_date', value='2025-09-10')

        set_value('Basmati Rice 5kg', 'fresh_stock_time', value='07:30:00')

        set_value('Blender 500W', 'next_restock_at', value='2026-09-01 10:00:00')

        set_value('3-Seat Sofa', 'accent_color', value='#8B4513')
        set_value('Wooden Dining Table', 'accent_color', value='#5C4033')

        set_value('UltraBook Pro 14 Laptop', 'battery_life', min='08', max='12')
        set_value('AirLight Laptop 13', 'battery_life', min='06', max='09')

        set_value('Galaxy Note Smartphone 128GB', 'warranty_period', min='2025-03-15', max='2027-03-15')
        set_value('UltraBook Pro 14 Laptop', 'warranty_period', min='2025-01-01', max='2027-01-01')

        set_value('Basmati Rice 5kg', 'delivery_window', min='09:00:00', max='12:00:00')
        set_value('Olive Oil 1L', 'delivery_window', min='13:00:00', max='17:00:00')

        set_value('Summer Dress', 'flash_sale_period', min='2026-08-20 00:00:00', max='2026-08-27 23:59:59')
        set_value('Casual Blouse', 'flash_sale_period', min='2026-08-20 00:00:00', max='2026-08-27 23:59:59')

    # -----------------------------------------------------------------
    # Banners
    # -----------------------------------------------------------------

    def seed_banners(self, cats, products):
        now = timezone.now()
        accepted_products = [p for p in products if p.status == Product.STATUS_ACCEPTED]

        banners = [
            ('Electronics Sale', 'تخفيضات الإلكترونيات', cats.get('Electronics'), None, now + timedelta(days=30)),
            ('Fashion Week', 'أسبوع الموضة', cats.get('Fashion'), None, now + timedelta(days=20)),
            ('Grocery Deals', 'عروض البقالة', cats.get('Groceries'), None, None),
            ('Beauty Specials', 'عروض الجمال', cats.get('Beauty & Personal Care'), None, now + timedelta(days=15)),
        ]
        for name_en, name_ar, category, product, expires in banners:
            if Banner.objects.filter(title=name_en).exists():
                continue
            Banner.objects.create(
                title=name_en,
                image=IMAGE,
                category_id=category,
                is_active=True,
                expired_at=expires,
            )

        if accepted_products:
            featured = accepted_products[0]
            if not Banner.objects.filter(title=f'Featured: {featured.name_en}').exists():
                Banner.objects.create(
                    title=f'Featured: {featured.name_en}',
                    image=IMAGE,
                    product_id=featured,
                    is_active=True,
                )

    # -----------------------------------------------------------------
    # Addresses
    # -----------------------------------------------------------------

    def seed_addresses(self, customers, cities):
        street_names = ['Main St', 'Market St', 'Garden Ave', 'Palm Rd', 'Sunset Blvd', 'Old Town St']
        for idx, customer in enumerate(customers):
            profile = customer.user_profile
            if profile.addresses.exists():
                continue
            city = cities[idx % len(cities)]
            Address.objects.create(
                user_profile=profile,
                country=city.country,
                city=city,
                street=f'{10 + idx} {street_names[idx % len(street_names)]}',
                apartment=f'Apt {idx + 1}' if idx % 3 == 0 else None,
                name='Home',
                is_primary=True,
            )
            if idx % 4 == 0:
                other_city = cities[(idx + 1) % len(cities)]
                Address.objects.create(
                    user_profile=profile,
                    country=other_city.country,
                    city=other_city,
                    street=f'{20 + idx} {street_names[(idx + 1) % len(street_names)]}',
                    name='Work',
                    is_primary=False,
                )

    # -----------------------------------------------------------------
    # Carts & favorites
    # -----------------------------------------------------------------

    def seed_carts(self, customers, products):
        purchasable = [p for p in products if p.status == Product.STATUS_ACCEPTED]
        now = timezone.now()

        # A few customers with a *fresh* cart (recent activity).
        for customer in customers[:4]:
            cart, _ = Cart.objects.get_or_create(user=customer)
            if cart.items.exists():
                continue
            chosen = random.sample(purchasable, k=min(2, len(purchasable)))
            for product in chosen:
                CartItem.objects.get_or_create(cart=cart, product=product, defaults={'quantity': random.randint(1, 2)})
            cart.last_activity_at = now - timedelta(hours=1)
            cart.reminder_count = 0
            cart.last_reminder_sent_at = None
            cart.save()

        # A few customers with an *abandoned* cart (due for a reminder).
        for customer in customers[4:7]:
            cart, _ = Cart.objects.get_or_create(user=customer)
            if cart.items.exists():
                continue
            chosen = random.sample(purchasable, k=min(2, len(purchasable)))
            for product in chosen:
                CartItem.objects.get_or_create(cart=cart, product=product, defaults={'quantity': 1})
            cart.last_activity_at = now - timedelta(hours=30)
            cart.reminder_count = 0
            cart.last_reminder_sent_at = None
            cart.save()

    def seed_favorites(self, customers, products):
        purchasable = [p for p in products if p.status == Product.STATUS_ACCEPTED]
        for customer in customers[:10]:
            chosen = random.sample(purchasable, k=min(3, len(purchasable)))
            for product in chosen:
                FavoriteProduct.objects.get_or_create(user=customer, product=product)

    # -----------------------------------------------------------------
    # Orders, transactions & reviews
    # -----------------------------------------------------------------

    REVIEW_BODIES = [
        'Great quality, exactly as described. Would buy again.',
        'Good product overall, delivery was a bit slow.',
        'Excellent! Highly recommend this shop.',
        'Decent for the price, nothing special.',
        'Not bad, but packaging could be better.',
        '',  # some reviews are rating-only
    ]

    def make_order(self, customer, driver, address, payment_method, status, days_ago, items, hours_between_steps=2):
        now = timezone.now()
        created_at = now - timedelta(days=days_ago)

        total = sum(product.price * qty for product, qty in items)
        order = Order.objects.create(
            user=customer,
            driver=driver,
            address=address,
            payment_method=payment_method,
            status=status,
            total=total,
            notes='',
        )
        Order.objects.filter(id=order.id).update(created_at=created_at)

        for product, qty in items:
            OrderItem.objects.create(
                order=order,
                product=product,
                shop=product.shop,
                product_name=product.name_en,
                price=product.price,
                quantity=qty,
                subtotal=product.price * qty,
            )

        payment_status = Transaction.STATUS_PENDING
        reference = None
        client_secret = None

        if payment_method.type == PaymentMethod.TYPE_STRIPE:
            reference = f'pi_demo_{order.order_number.lower()}'
            if status != Order.STATUS_PENDING:
                payment_status = Transaction.STATUS_SUCCESS
            else:
                client_secret = f'pi_demo_{order.order_number.lower()}_secret'
        elif payment_method.type == PaymentMethod.TYPE_SHAM_CASH:
            reference = f'sc_demo_{order.order_number.lower()}'
            if status != Order.STATUS_PENDING:
                payment_status = Transaction.STATUS_SUCCESS
        elif payment_method.type == PaymentMethod.TYPE_CASH:
            if status == Order.STATUS_DELIVERED:
                payment_status = Transaction.STATUS_SUCCESS  # driver collected on delivery
        elif payment_method.type == PaymentMethod.TYPE_BANK:
            if status != Order.STATUS_PENDING:
                payment_status = Transaction.STATUS_SUCCESS

        payment_tx = Transaction.objects.create(
            order=order,
            amount=total,
            type=Transaction.TYPE_PAYMENT,
            payment_type=payment_method.type,
            status=payment_status,
            reference=reference,
            client_secret=client_secret,
        )
        Transaction.objects.filter(id=payment_tx.id).update(created_at=created_at)

        if status == Order.STATUS_CANCELLED:
            refund_status = Transaction.STATUS_SUCCESS if payment_status == Transaction.STATUS_SUCCESS else Transaction.STATUS_PENDING
            refund_notes = 'Refund processed.' if refund_status == Transaction.STATUS_SUCCESS else 'Refund pending manual processing.'
            refund_tx = Transaction.objects.create(
                order=order,
                amount=total,
                type=Transaction.TYPE_REFUND,
                payment_type=payment_method.type,
                status=refund_status,
                notes=refund_notes,
            )
            Transaction.objects.filter(id=refund_tx.id).update(created_at=now - timedelta(days=max(days_ago - 1, 0)))

        return order

    def seed_orders(self, customers, drivers, payment_methods, products):
        # seed_orders isn't naturally idempotent the way get_or_create-based
        # methods are (an Order has no natural lookup key back to a "plan"
        # row) — so guard the whole batch instead, otherwise re-running the
        # command doubles every order/item/transaction.
        if Order.objects.filter(user__in=customers).exists():
            return

        purchasable = [p for p in products if p.status == Product.STATUS_ACCEPTED]
        cash, bank, sham_cash, stripe = (
            payment_methods['cash'], payment_methods['bank'],
            payment_methods['sham_cash'], payment_methods['stripe'],
        )

        def pick(n):
            chosen = random.sample(purchasable, k=min(n, len(purchasable)))
            return [(p, random.randint(1, 2)) for p in chosen]

        def address_for(customer):
            return customer.user_profile.addresses.first()

        plans = [
            # (customer_idx, driver, payment_method, status, days_ago, n_items)
            (0, drivers[0], cash, Order.STATUS_DELIVERED, 12, 2),
            (1, drivers[1], stripe, Order.STATUS_DELIVERED, 9, 1),
            (2, drivers[0], sham_cash, Order.STATUS_DELIVERED, 7, 3),
            (0, drivers[2], cash, Order.STATUS_DELIVERED, 5, 1),
            (3, drivers[1], stripe, Order.STATUS_DELIVERED, 4, 2),
            (4, drivers[0], cash, Order.STATUS_ON_THE_WAY, 1, 2),
            (5, drivers[2], sham_cash, Order.STATUS_ON_THE_WAY, 1, 1),
            (1, drivers[1], stripe, Order.STATUS_ON_THE_WAY, 0, 1),
            (6, drivers[0], cash, Order.STATUS_PICKED_UP, 1, 2),
            (7, drivers[2], bank, Order.STATUS_PICKED_UP, 2, 1),
            (8, drivers[1], sham_cash, Order.STATUS_CONFIRMED, 0, 1),
            (9, drivers[0], cash, Order.STATUS_CONFIRMED, 0, 2),
            (2, drivers[2], stripe, Order.STATUS_CONFIRMED, 0, 1),
            (10, None, stripe, Order.STATUS_PENDING, 0, 1),
            (11, None, cash, Order.STATUS_PENDING, 0, 2),
            (12, None, sham_cash, Order.STATUS_PENDING, 0, 1),
            (3, None, cash, Order.STATUS_CANCELLED, 6, 1),
            (4, drivers[1], stripe, Order.STATUS_CANCELLED, 3, 1),
        ]

        delivered_orders = []
        for customer_idx, driver, payment_method, status, days_ago, n_items in plans:
            customer = customers[customer_idx]
            address = address_for(customer)
            if not address or not purchasable:
                continue
            order = self.make_order(
                customer=customer, driver=driver, address=address,
                payment_method=payment_method, status=status, days_ago=days_ago,
                items=pick(n_items),
            )
            if status == Order.STATUS_DELIVERED:
                delivered_orders.append(order)

        # Reviews — only for products the customer actually bought and received,
        # matching FeedbackWriteSerializer's own rule.
        review_idx = 0
        for order in delivered_orders:
            for item in order.items.select_related('product'):
                if Feedback.objects.filter(user=order.user, product=item.product).exists():
                    continue
                rating = random.choice([Decimal('3.0'), Decimal('3.5'), Decimal('4.0'), Decimal('4.5'), Decimal('5.0')])
                body = self.REVIEW_BODIES[review_idx % len(self.REVIEW_BODIES)]
                review_idx += 1
                Feedback.objects.create(
                    user=order.user,
                    product=item.product,
                    rating=rating,
                    body=body or None,
                )

    # -----------------------------------------------------------------
    # Notifications
    # -----------------------------------------------------------------

    def seed_notifications(self, customers, owners):
        samples = [
            ('Welcome!', 'أهلاً بك!', 'Thanks for joining the platform — start exploring shops near you.', 'شكرًا لانضمامك إلى المنصة — ابدأ باستكشاف المتاجر القريبة منك.'),
            ('Order update', 'تحديث الطلب', 'One of your recent orders has a status update.', 'أحد طلباتك الأخيرة لديه تحديث في الحالة.'),
        ]
        for customer in customers[:6]:
            for idx, (title_en, title_ar, body_en, body_ar) in enumerate(samples):
                if Notification.objects.filter(user=customer, title_en=title_en).exists():
                    continue
                Notification.objects.create(
                    user=customer, title=title_en, title_ar=title_ar, body=body_en, body_ar=body_ar,
                    is_viewed=idx == 0,
                )

        for owner in owners[:3]:
            if Notification.objects.filter(user=owner, title_en='Welcome, owner!').exists():
                continue
            Notification.objects.create(
                user=owner, title='Welcome, owner!', title_ar='أهلاً بك أيها المالك!',
                body='Your shop is set up — orders will show up here as they come in.',
                body_ar='تم إعداد متجرك - ستظهر الطلبات هنا فور ورودها.',
                is_viewed=False,
            )
