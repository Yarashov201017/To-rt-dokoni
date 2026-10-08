from django.urls import path
from . import views

urlpatterns = [
    path("", views.pie, name="pie"),
    path("contact/", views.contact, name="contact"),
    path("bosh_sahifa/<int:id>/", views.bosh_sahifa, name="bosh_sahifa_url_nomi"),
    path("buyurtma/<int:id>/", views.buyurtma, name="buyurtma"),
    path("payment/<int:id>/", views.payment, name="payment"),
    path("cart/<int:id>/", views.cart, name="cart"),
    path("tasdiq/<int:id>/", views.tasdiq, name="tasdiq"),
]