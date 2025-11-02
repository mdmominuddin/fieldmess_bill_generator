from django.contrib import admin
from .models import Member, LeaveRecord, FoodItem, CustomRate, MealLog, ExtraCharge
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

admin.site.register(CustomUser, UserAdmin)

# 🧑‍✈️ Member Admin
@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('rank', 'name', 'service_number', 'unit', 'is_active')
    list_filter = ('unit', 'is_active')
    search_fields = ('name', 'rank', 'service_number')
    ordering = ('rank', 'name')

# 📆 Leave Records
@admin.register(LeaveRecord)
class LeaveRecordAdmin(admin.ModelAdmin):
    list_display = ('member', 'start_date', 'end_date')
    list_filter = ('start_date', 'end_date')
    search_fields = ('member__name', 'member__service_number')

# 🍽️ Food Items
@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'default_rate')
    search_fields = ('name',)

# 💰 Custom Rates
@admin.register(CustomRate)
class CustomRateAdmin(admin.ModelAdmin):
    list_display = ('food_item', 'date', 'rate')
    list_filter = ('food_item', 'date')
    date_hierarchy = 'date'

# 📋 Meal Logs
@admin.register(MealLog)
class MealLogAdmin(admin.ModelAdmin):
    list_display = ('member', 'date', 'food_item', 'quantity')
    list_filter = ('date', 'food_item')
    search_fields = ('member__name', 'food_item__name')
    date_hierarchy = 'date'

# ➕ Extras & Deductions
@admin.register(ExtraCharge)
class ExtraChargeAdmin(admin.ModelAdmin):
    list_display = ('member', 'month', 'description', 'amount')
    list_filter = ('month',)
    search_fields = ('member__name', 'description')
    date_hierarchy = 'month'
