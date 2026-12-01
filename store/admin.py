from django.contrib import admin
from .models import Category, Supplier, Product, Supply, Client, Employee, Sale, SaleItem


class SupplyInline(admin.TabularInline):
    model = Supply
    extra = 1


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'phone', 'email', 'created_at']
    search_fields = ['name', 'phone']
    list_filter = ['created_at']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['article', 'name', 'price', 'stock', 'category', 'created_at']
    search_fields = ['article', 'name']
    list_filter = ['category', 'created_at']
    list_editable = ['price', 'stock']
    inlines = [SupplyInline]


@admin.register(Supply)
class SupplyAdmin(admin.ModelAdmin):
    list_display = ['product', 'supplier', 'quantity', 'price', 'date']
    search_fields = ['product__name', 'supplier__name']
    list_filter = ['supplier', 'date']


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'birth_date', 'age', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'phone']
    list_filter = ['created_at']


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'position', 'birth_date', 'hired_at']
    search_fields = ['user__first_name', 'user__last_name', 'position']
    list_filter = ['position', 'hired_at']


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['pk', 'client', 'employee', 'date', 'total']
    search_fields = ['client__user__last_name', 'employee__user__last_name']
    list_filter = ['date', 'employee']
    inlines = [SaleItemInline]


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ['sale', 'product', 'quantity', 'price', 'total_price']
    search_fields = ['product__name']

# ===== Контрольная работа =====
from .models import Article, FAQ, Contact, Vacancy, Review, PromoCode, Partner


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'published_at']
    search_fields = ['title', 'summary']
    date_hierarchy = 'published_at'


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'added_at']
    search_fields = ['question', 'answer']


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'position', 'phone', 'email', 'order']
    list_editable = ['order']


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ['title', 'salary', 'schedule', 'is_open', 'created_at']
    list_filter = ['is_open']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'rating', 'created_at']
    list_filter = ['rating']


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount', 'valid_from', 'valid_until', 'is_active']


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ['name', 'url']
