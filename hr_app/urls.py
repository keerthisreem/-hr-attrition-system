from django.urls import path
from . import views

urlpatterns = [
    path('',          views.login_view,    name='login'),
    path('login/',    views.login_view,    name='login'),
    path('logout/',   views.logout_view,   name='logout'),
    path('dashboard/', views.dashboard,   name='dashboard'),
    path('predict/',  views.predict,       name='predict'),
    path('employees/', views.employees,   name='employees'),
    path('add-employee/', views.add_employee, name='add_employee'),
    path('mark-left/<int:emp_id>/', views.mark_left, name='mark_left'),
    path('bulk-upload/', views.bulk_upload, name='bulk_upload'),
    path('export-excel/', views.export_excel, name='export_excel'),
]