import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction

from electronicsnetwork.apps.network.models import Contact, Product, NetworkNode


class Command(BaseCommand):
    help = "Populate the database with test data for Contacts, Products, and Network Nodes"

    def add_arguments(self, parser):
        parser.add_argument("--contacts", type=int, default=20, help="Number of contacts to create")
        parser.add_argument("--products", type=int, default=30, help="Number of products to create")
        parser.add_argument("--nodes", type=int, default=40, help="Number of network nodes to create")
        parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(options["seed"])

        num_contacts = options["contacts"]
        num_products = options["products"]
        num_nodes = options["nodes"]

        self.stdout.write(self.style.MIGRATE_HEADING("Creating contacts..."))
        contacts = self._create_contacts(num_contacts)

        self.stdout.write(self.style.MIGRATE_HEADING("Creating products..."))
        products = self._create_products(num_products)

        self.stdout.write(self.style.MIGRATE_HEADING("Creating network nodes..."))
        self._create_nodes(num_nodes, contacts, products)

        self.stdout.write(self.style.SUCCESS("Seeding completed successfully."))

    def _create_contacts(self, count):
        countries = ["Россия", "Казахстан", "Беларусь", "Армения", "Грузия"]
        cities = [
            ["Москва", "Санкт-Петербург", "Казань", "Новосибирск", "Екатеринбург"],
            ["Астана", "Алматы", "Шымкент", "Караганда"],
            ["Минск", "Гомель", "Могилев"],
            ["Ереван", "Гюмри"],
            ["Тбилиси", "Батуми"],
        ]
        streets = ["Ленина", "Советская", "Молодежная", "Центральная", "Мира", "Победы"]

        contacts = []
        for i in range(count):
            ci = random.randrange(len(countries))
            contact = Contact.objects.create(
                email=f"user{i}@example.com",
                country=countries[ci],
                city=random.choice(cities[ci]),
                street=random.choice(streets),
                house_number=str(random.randint(1, 200)),
            )
            contacts.append(contact)
        return contacts

    def _create_products(self, count):
        names = [
            "Смартфон",
            "Ноутбук",
            "Планшет",
            "Наушники",
            "Смарт-часы",
            "Монитор",
            "Телевизор",
            "Колонка",
        ]

        products = []
        for i in range(count):
            name = random.choice(names)
            model_suffix = random.choice(["Pro", "Max", "Ultra", "Air", "Mini", "Plus"]) if random.random() < 0.6 else ""
            model = f"{random.randint(100, 999)}{random.choice(['A','B','C'])}{('-' + model_suffix) if model_suffix else ''}"
            release = date.today() - timedelta(days=random.randint(100, 2500))
            products.append(
                Product.objects.create(
                    name=name,
                    model=model,
                    release_date=release,
                )
            )
        return products

    def _create_nodes(self, count, contacts, products):
        # Подготовим пул уникальных контактов для узлов
        contacts_pool = list(contacts)
        random.shuffle(contacts_pool)

        def make_extra_contact(idx: int) -> Contact:
            # Автодосоздаём контакт при нехватке исходных
            return Contact.objects.create(
                email=f"auto{idx}@example.com",
                country=random.choice(["Россия", "Казахстан", "Беларусь", "Армения", "Грузия"]),
                city=random.choice(["Москва", "Санкт-Петербург", "Казань", "Минск", "Ереван", "Тбилиси"]),
                street=random.choice(["Ленина", "Советская", "Молодежная", "Центральная", "Мира", "Победы"]),
                house_number=str(random.randint(1, 200)),
            )

        def next_contact(i: int) -> Contact:
            if contacts_pool:
                return contacts_pool.pop()
            return make_extra_contact(i)

        # Несколько корней (заводы), от которых пойдут сети и ИП
        roots = []
        num_roots = max(1, count // 10)
        for i in range(num_roots):
            roots.append(
                NetworkNode.objects.create(
                    name=f"Завод #{i+1}",
                    node_type=NetworkNode.NodeType.FACTORY,
                    contact=next_contact(i),
                    supplier=None,
                    debt=0,
                )
            )

        # Розничные сети, поставщик — один из заводов
        retailers = []
        num_retailers = max(2, count // 5)
        for i in range(num_retailers):
            retailers.append(
                NetworkNode.objects.create(
                    name=f"Розничная сеть #{i+1}",
                    node_type=NetworkNode.NodeType.RETAIL_NETWORK,
                    contact=next_contact(num_roots + i),
                    supplier=random.choice(roots),
                    debt=random.randint(0, 500000) / 100,
                )
            )

        # Индивидуальные предприниматели, поставщик — сеть или завод
        for i in range(count - len(roots) - len(retailers)):
            node = NetworkNode.objects.create(
                name=f"ИП #{i+1}",
                node_type=NetworkNode.NodeType.INDIVIDUAL_ENTREPRENEUR,
                contact=next_contact(num_roots + num_retailers + i),
                supplier=random.choice(retailers + roots),
                debt=random.randint(0, 200000) / 100,
            )
            # Привяжем случайный набор продуктов (1..5)
            attach = random.sample(products, k=random.randint(1, min(5, len(products))))
            node.products.set(attach)
            node.save()

        # Продукты для заводов и сетей тоже зададим
        for node in roots + retailers:
            attach = random.sample(products, k=random.randint(3, min(10, len(products))))
            node.products.set(attach)
            node.save()


