from django.urls import path

from loans.views import reader

app_name = "loans"

urlpatterns = [
    path("", reader.my_loans, name="my_loans"),
    path("<int:pk>/renovar/", reader.renew, name="renew"),
]
