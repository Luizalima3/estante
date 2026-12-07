from django.urls import path

from loans.views import reader

from .views.staff import (
    StaffLoanCreateView,
    StaffLoanListView,
    StaffLoanReturnView,
    StaffOverdueLoanListView,
)

app_name = "loans"

urlpatterns = [
    path("meus/", reader.my_loans, name="my_loans"),
    path("<int:pk>/renovar/", reader.renew, name="renew"),
    path("", StaffLoanListView.as_view(), name="staff_list"),
    path("novo/", StaffLoanCreateView.as_view(), name="staff_create"),
    path("<int:pk>/devolver/", StaffLoanReturnView.as_view(), name="staff_return"),
    path("atrasados/", StaffOverdueLoanListView.as_view(), name="staff_overdue"),
]
