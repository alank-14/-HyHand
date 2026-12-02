from django.urls import path

from medical import views




urlpatterns = [
    path('home/',views.home,name="home"),
    path('about/', views.about, name="about"),
    path('depart/', views.depart, name="depart"),
    path('contact/', views.contact, name="contact"),
    path('location/', views.location, name="location"),
]