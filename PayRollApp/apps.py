from django.apps import AppConfig


class PayrollappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'PayRollApp'



# class PayrollappConfig(AppConfig):
#     default_auto_field = 'django.db.models.BigAutoField'
#     name = 'PayRollApp'   # must match your folder name exactly

#     def ready(self):
#         import PayRollApp.signals   # match folder name here too

