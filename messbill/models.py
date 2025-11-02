from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    is_member = models.BooleanField(default=False)


# 🧑‍✈️ Member Info
class Member(models.Model):
    name = models.CharField(max_length=100)
    rank = models.CharField(max_length=50)
    service_number = models.CharField(max_length=20, unique=True)
    unit = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.rank} {self.name} ({self.service_number})"

    class Meta:
        ordering = ['rank', 'name']
        verbose_name = "Member"
        verbose_name_plural = "Members"

# 📆 Leave Records
class LeaveRecord(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='leave_records')
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.member.name} leave: {self.start_date} to {self.end_date}"

    class Meta:
        ordering = ['-start_date']
        verbose_name = "Leave Record"
        verbose_name_plural = "Leave Records"

# 🍽️ Food Items
class FoodItem(models.Model):
    name = models.CharField(max_length=50)  # e.g. Breakfast, Tea Break, Guest Tea, Lunch
    default_rate = models.DecimalField(max_digits=6, decimal_places=2)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = "Food Item"
        verbose_name_plural = "Food Items"

# 💰 Custom Rates
class CustomRate(models.Model):
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE, related_name='custom_rates')
    date = models.DateField()
    rate = models.DecimalField(max_digits=6, decimal_places=2)

    def __str__(self):
        return f"{self.food_item.name} rate on {self.date}: ৳{self.rate}"

    class Meta:
        ordering = ['-date']
        verbose_name = "Custom Rate"
        verbose_name_plural = "Custom Rates"

# 📋 Meal Logs
class MealLog(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='meal_logs')
    date = models.DateField()
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE, related_name='meal_logs')
    quantity = models.DecimalField(max_digits=4, decimal_places=1)  # e.g. 1.0, 0.5

    def __str__(self):
        return f"{self.member.name} - {self.food_item.name} on {self.date} ({self.quantity})"

    class Meta:
        ordering = ['-date']
        verbose_name = "Meal Log"
        verbose_name_plural = "Meal Logs"

# ➕ Extras & Deductions
class ExtraCharge(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='extra_charges')
    month = models.DateField()
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.member.name} - {self.description} ({self.month}): ৳{self.amount}"

    class Meta:
        ordering = ['-month']
        verbose_name = "Extra Charge"
        verbose_name_plural = "Extra Charges"