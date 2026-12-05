import yaml
from django.core.management.base import BaseCommand
from backend.models import Shop, Category, Product, ProductInfo, Parameter, ProductParameter


class Command(BaseCommand):
    help = 'Импорт товаров из YAML файла'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Путь к YAML файлу')

    def handle(self, *args, **options):
        file_path = options['file_path']

        with open(file_path, 'r', encoding='utf-8') as file:
            data = yaml.safe_load(file)

        # 1. Создаем или обновляем магазин
        shop_name = data['shop']
        shop, _ = Shop.objects.get_or_create(name=shop_name)
        self.stdout.write(f"Магазин: {shop_name}")

        # 2. Создаем категории и запоминаем их в словаре
        category_map = {}
        for category_data in data['categories']:
            category, _ = Category.objects.get_or_create(
                id=category_data['id'],
                defaults={'name': category_data['name']}
            )
            category.shops.add(shop)  # Привязываем категорию к магазину
            category_map[category_data['id']] = category

        # 3. Проходим по товарам (они в ключе 'goods')
        for product_data in data.get('goods', []):
            # Находим категорию для товара по её id
            category = category_map.get(product_data['category'])
            if not category:
                continue

            # Создаем или обновляем товар
            product, _ = Product.objects.get_or_create(
                name=product_data['name'],
                category=category
            )

            # Создаем или обновляем информацию о товаре
            product_info, created = ProductInfo.objects.update_or_create(
                product=product,
                shop=shop,
                external_id=product_data['id'],
                defaults={
                    'price': product_data['price'],
                    'quantity': product_data['quantity'],
                    'price_rrc': product_data.get('price_rrc', product_data['price']),
                    'model': product_data.get('model', '')
                }
            )

            # Обрабатываем параметры (характеристики) товара
            if 'parameters' in product_data:
                for param_name, param_value in product_data['parameters'].items():
                    parameter, _ = Parameter.objects.get_or_create(name=param_name)
                    ProductParameter.objects.update_or_create(
                        product_info=product_info,
                        parameter=parameter,
                        defaults={'value': str(param_value)}
                    )

        self.stdout.write(self.style.SUCCESS('Импорт завершен успешно!'))
