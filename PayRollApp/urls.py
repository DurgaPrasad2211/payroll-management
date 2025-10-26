from django.urls import path
from PayRollApp import views

urlpatterns = [
    path('', views.welcome_view, name='welcome'),

    path('admin_login/', views.admin_view, name='admin_login'),

    path('emp_login/', views.emp_login_view, name='emp_login'),

    #path('login/', views.empl_login, name='employee_login'),

    path('create_acc/', views.create_view, name='create_acc'),

    path('admin_page/', views.adminPage_view, name='admin_page'),

    path('registration/', views.register_view, name='registration'),

    path('daily_report/', views.daily_report_view, name='daily_report'),

   path("export-pdf/<int:emp_id>/", views.export_pdf, name="export_pdf"),
     
    path("export-excel/<int:emp_id>/", views.export_excel, name="export_excel"),

    path("employee/<int:emp_id>/", views.employee_detail_view, name="employee_detail"),



    path('monthly_report/', views.monthly_report_view, name='monthly_report'),
    
    path("employees/", views.employee_list, name="employee_list"),

    path("register/", views.register_employee, name="register_employee"),

    # path('newemp/',views.register_list,name='register_list'),

    path('paycheck/',views.paycheck_view,name='paycheck'),
    
    path('paycheck/pdf/<int:emp_id>/<str:month>/', views.paycheck_pdf_view, name='paycheck_pdf'),

    # path("update-employee/", views.update_employee, name="update_employee"),

    path("delete-employee/<int:emp_id>/", views.delete_employee, name="delete_employee"),

    path("employee_data/", views.employee_data_view, name="employee_data"),

    path("export-pdf/<int:emp_id>/<int:year>/<int:month>/", views.export_employee_monthly_pdf, name="export_employee_monthly_pdf"),

    path("export-excel/<int:emp_id>/<int:year>/<int:month>/", views.export_employee_monthly_excel, name="export_employee_monthly_excel"),

    path("time_in/", views.time_in, name="time_in"),
    path("time_out/", views.time_out, name="time_out"),


  

]
