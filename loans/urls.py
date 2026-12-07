from django.urls import path

from .views.staff import (
    StaffLoanCreateView,
    StaffLoanListView,
    StaffLoanReturnView,
    StaffOverdueLoanListView,
)

app_name = "loans"

urlpatterns = [
    path("", StaffLoanListView.as_view(), name="staff_list"),
    path("novo/", StaffLoanCreateView.as_view(), name="staff_create"),
    path("<int:pk>/devolver/", StaffLoanReturnView.as_view(), name="staff_return"),
    path("atrasados/", StaffOverdueLoanListView.as_view(), name="staff_overdue"),
]
