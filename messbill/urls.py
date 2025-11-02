from django.urls import path
from .views import (
    admin_index,
    bill_summary,
    bill_print,
    login_view,
    register_view,
)

urlpatterns = [
    path('', login_view, name='login'),                     # 🔐 Login page
    path('register/', register_view, name='register'),      # 📝 Member registration
    path('bill/', bill_summary, name='bill-summary'),       # 📄 Bill generation form
    path('bill/print/', bill_print, name='bill-print'),     # 🖨️ Printable bill
    path('admin-index/', admin_index, name='admin-index'),  # 🏠 Main Dashboard (Admin)
]
