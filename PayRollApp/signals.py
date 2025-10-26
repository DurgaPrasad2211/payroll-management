
# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from .models import employee, DailyRecord, MonthlyRecord
# from datetime import date

# @receiver(post_save, sender=employee)
# def create_related_records(sender, instance, created, **kwargs):
#     if created:  # Only when a new employee is created
#         # Add default DailyRecord
#         DailyRecord.objects.create(
#             EmpId=instance,
#             Date=date.today(),
#             WorkHours="00:00:00",
#             Overtime="00:00:00"
#         )

#         # Add default MonthlyRecord
#         MonthlyRecord.objects.create(
#             EmpId=instance,
#             FullName=instance.FullName,
#             Shift=instance.Shift,
#             Month=date.today().strftime("%b-%y"),  # e.g. "Sep-25"
#             TotalWorkHours=0,
#             TotalOvertime=0
#         )
