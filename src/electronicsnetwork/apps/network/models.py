from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Contact(models.Model):
    """Модель контактной информации"""
    email = models.EmailField(verbose_name='Email')
    country = models.CharField(max_length=100, verbose_name='Страна')
    city = models.CharField(max_length=100, verbose_name='Город')
    street = models.CharField(max_length=100, verbose_name='Улица')
    house_number = models.CharField(max_length=10, verbose_name='Номер дома')

    class Meta:
        verbose_name = 'Контакт'
        verbose_name_plural = 'Контакты'

    def __str__(self):
        return f"{self.country}, {self.city}, {self.street}, {self.house_number}"


class Product(models.Model):
    """Модель продукта"""
    name = models.CharField(max_length=255, verbose_name='Название продукта')
    model = models.CharField(max_length=255, verbose_name='Модель')
    release_date = models.DateField(verbose_name='Дата выхода на рынок')

    class Meta:
        verbose_name = 'Продукт'
        verbose_name_plural = 'Продукты'

    def __str__(self):
        return f"{self.name} ({self.model})"


class NetworkNode(models.Model):
    """Модель звена сети по продаже электроники"""
    
    class NodeType(models.TextChoices):
        FACTORY = 'factory', 'Завод'
        RETAIL_NETWORK = 'retail', 'Розничная сеть'
        INDIVIDUAL_ENTREPRENEUR = 'entrepreneur', 'Индивидуальный предприниматель'

    name = models.CharField(max_length=255, verbose_name='Название звена')
    node_type = models.CharField(
        max_length=20,
        choices=NodeType.choices,
        verbose_name='Тип звена'
    )
    contact = models.OneToOneField(
        Contact,
        on_delete=models.CASCADE,
        verbose_name='Контактная информация'
    )
    products = models.ManyToManyField(
        Product,
        related_name='network_nodes',
        verbose_name='Продукты'
    )
    supplier = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='Поставщик'
    )
    debt = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name='Задолженность перед поставщиком'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Время создания'
    )

    class Meta:
        verbose_name = 'Звено сети'
        verbose_name_plural = 'Звенья сети'
        indexes = [
            models.Index(fields=['node_type']),
            models.Index(fields=['supplier']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.get_node_type_display()}: {self.name}"

    @property
    def hierarchy_level(self):
        """Вычисление уровня иерархии"""
        if self.supplier is None:
            return 0
        return self.supplier.hierarchy_level + 1

    def clean(self):
        """Валидация для предотвращения циклических связей"""
        from django.core.exceptions import ValidationError
        
        # У завода не может быть поставщика по бизнес-правилам
        if self.node_type == self.NodeType.FACTORY and self.supplier is not None:
            raise ValidationError('У завода не может быть поставщика')

        if self.supplier and self.supplier == self:
            raise ValidationError('Звено не может быть своим собственным поставщиком')
        
        # Проверка на циклические связи
        current = self.supplier
        while current:
            if current == self:
                raise ValidationError('Обнаружена циклическая связь в цепочке поставщиков')
            current = current.supplier

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)