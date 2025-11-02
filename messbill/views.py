from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils.dateformat import DateFormat
from django.utils.formats import get_format
from datetime import datetime
from calendar import monthrange
from .models import Member, MealLog, ExtraCharge, FoodItem, CustomRate, CustomUser


# 🏠 Admin Dashboard (previously admin_index)
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from datetime import date

from .models import Member, MealLog, FoodItem, ExtraCharge, LeaveRecord, CustomRate

@login_required
def admin_index(request):
    """Professional dashboard overview for admin users."""
    total_members = Member.objects.count()
    active_members = Member.objects.filter(is_active=True).count()
    on_leave = LeaveRecord.objects.filter(
        start_date__lte=date.today(),
        end_date__gte=date.today()
    ).count()

    total_meals = MealLog.objects.count()
    total_food_items = FoodItem.objects.count()
    total_custom_rates = CustomRate.objects.count()

    total_extras = ExtraCharge.objects.aggregate(total=Sum('amount'))['total'] or 0

    context = {
        'total_members': total_members,
        'active_members': active_members,
        'on_leave': on_leave,
        'total_meals': total_meals,
        'total_food_items': total_food_items,
        'total_custom_rates': total_custom_rates,
        'total_extras': total_extras,
    }

    return render(request, 'admin_index.html', context)



# 🔢 Rate resolver
def get_rate(food_item, date):
    custom = CustomRate.objects.filter(food_item=food_item, date=date).first()
    return custom.rate if custom else food_item.default_rate


# 📦 Previous month due calculator
def get_previous_due(member, current_month):
    if current_month.month == 1:
        prev_month = current_month.replace(year=current_month.year - 1, month=12)
    else:
        prev_month = current_month.replace(month=current_month.month - 1)

    logs = MealLog.objects.filter(member=member, date__month=prev_month.month, date__year=prev_month.year)
    extras = ExtraCharge.objects.filter(member=member, month=prev_month)

    total = 0
    for log in logs:
        rate = get_rate(log.food_item, log.date)
        total += rate * log.quantity
    for extra in extras:
        total += extra.amount

    return round(total, 2)


# 📅 Monthly bill summary
@login_required
def bill_summary(request):
    members = Member.objects.filter(is_active=True)
    context = {'members': members}

    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        month = request.POST.get('month')
        member = get_object_or_404(Member, id=member_id)
        year, month_num = map(int, month.split('-'))
        start_date = datetime(year, month_num, 1).date()
        end_date = datetime(year, month_num, monthrange(year, month_num)[1]).date()

        logs = MealLog.objects.filter(member=member, date__range=(start_date, end_date))
        extras = ExtraCharge.objects.filter(member=member, month=start_date)

        total = 0
        breakdown = []

        for log in logs:
            rate = get_rate(log.food_item, log.date)
            cost = rate * log.quantity
            total += cost
            breakdown.append({
                'date': log.date,
                'item': log.food_item.name,
                'qty': log.quantity,
                'rate': rate,
                'cost': cost
            })

        for extra in extras:
            total += extra.amount
            breakdown.append({
                'date': start_date,
                'item': extra.description,
                'qty': '',
                'rate': '',
                'cost': extra.amount
            })

        previous_due = get_previous_due(member, start_date)
        grand_total = round(total + previous_due, 2)

        context.update({
            'selected_member': member,
            'month': month,
            'total': round(total, 2),
            'breakdown': breakdown,
            'previous_due': previous_due,
            'grand_total': grand_total
        })

    return render(request, 'bill_summary.html', context)


# 🖨️ Printable bill view
@login_required
def bill_print(request):
    members = Member.objects.filter(is_active=True)
    context = {'members': members}

    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        month = request.POST.get('month')
        member = get_object_or_404(Member, id=member_id)
        year, month_num = map(int, month.split('-'))
        start_date = datetime(year, month_num, 1).date()
        end_date = datetime(year, month_num, monthrange(year, month_num)[1]).date()

        logs = MealLog.objects.filter(member=member, date__range=(start_date, end_date))
        extras = ExtraCharge.objects.filter(member=member, month=start_date)

        total = 0
        breakdown = []

        for log in logs:
            rate = get_rate(log.food_item, log.date)
            cost = rate * log.quantity
            total += cost
            breakdown.append({
                'date': log.date,
                'item': log.food_item.name,
                'qty': log.quantity,
                'rate': rate,
                'cost': cost
            })

        for extra in extras:
            total += extra.amount
            breakdown.append({
                'date': start_date,
                'item': extra.description,
                'qty': '',
                'rate': '',
                'cost': extra.amount
            })

        previous_due = get_previous_due(member, start_date)
        grand_total = round(total + previous_due, 2)

        context.update({
            'selected_member': member,
            'month': month,
            'total': round(total, 2),
            'breakdown': breakdown,
            'previous_due': previous_due,
            'grand_total': grand_total,
            'now': datetime.now()
        })

    return render(request, 'bill_print.html', context)


# 🔐 Login view
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_staff:
                return redirect('admin-index')
            else:
                return redirect('bill-summary')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


# 📝 Member registration view
def register_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        rank = request.POST.get('rank')
        username = request.POST.get('username')
        password = request.POST.get('password')

        if Member.objects.filter(name=name, rank=rank).exists():
            user = CustomUser.objects.create_user(
                username=username,
                password=password,
                is_member=True
            )
            login(request, user)
            return redirect('bill-summary')
        else:
            messages.error(request, "Member not found in database.")
    return render(request, 'register.html')
