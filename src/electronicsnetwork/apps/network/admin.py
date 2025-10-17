from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from .models import Contact, Product, NetworkNode


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['email', 'country', 'city', 'street', 'house_number']
    search_fields = ['email', 'country', 'city']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'model', 'release_date']
    search_fields = ['name', 'model']
    list_filter = ['release_date']


@admin.register(NetworkNode)
class NetworkNodeAdmin(admin.ModelAdmin):
    list_display = ['name', 'node_type', 'supplier_link', 'debt', 'created_at', 'hierarchy_level']
    list_filter = ['node_type', 'created_at', ('contact__city', admin.AllValuesFieldListFilter)]
    search_fields = ['name']
    readonly_fields = ['created_at', 'hierarchy_level', 'supplier_link']
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'node_type', 'contact', 'products', 'supplier', 'supplier_link')
        }),
        ('Финансовая информация', {
            'fields': ('debt',)
        }),
        ('Системная информация', {
            'fields': ('created_at', 'hierarchy_level')
        }),
    )

    actions = ['clear_debt']

    def supplier_link(self, obj):
        if not obj.supplier:
            return '-'
        url = reverse('admin:network_networknode_change', args=[obj.supplier.id])
        return format_html('<a href="{}">{}</a>', url, obj.supplier)
    supplier_link.short_description = 'Поставщик'

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        # Делаем поле supplier read-only для заводов (нельзя назначить поставщика)
        if obj and obj.node_type == obj.NodeType.FACTORY:
            readonly = list(set(readonly + ['supplier']))
        return readonly

    def clear_debt(self, request, queryset):
        updated = queryset.update(debt=0)
        self.message_user(request, f'Обнулена задолженность у {updated} объектов')
    clear_debt.short_description = 'Очистить задолженность перед поставщиком'