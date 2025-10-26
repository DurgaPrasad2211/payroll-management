from django.db import models


class employee(models.Model):
    EmpId = models.IntegerField(primary_key=True)
    FullName = models.CharField(max_length=30)
    Designation=models.CharField(max_length=100 ,default="staff")
    Contract = models.CharField(max_length=20)
    WorkHours = models.TimeField(db_column='WorkHours')
    Overtime = models.TimeField()
    Status = models.CharField(max_length=10)
    DateOfBirth=models.DateField()
    DateOfJoining=models.DateField()
    Email=models.EmailField()
    UANNumber=models.IntegerField()
    Password = models.CharField(max_length=128)

    def __str__(self):
        return self.FullName


class DailyRecord(models.Model):
    EmpId = models.ForeignKey(employee, on_delete=models.CASCADE)
    Date = models.DateField()
    WorkHours = models.FloatField()
    Overtime = models.FloatField()

class MonthlyRecord(models.Model):
    EmpId = models.IntegerField()
    FullName = models.CharField(max_length=100)
    Shift = models.CharField(max_length=50)
    Month = models.CharField(max_length=7)  # 'YYYY-MM'
    TotalWorkHours = models.IntegerField()
    TotalOvertime = models.IntegerField()
    
    class Meta:
        db_table = "payrollapp_monthlyrecord"

class registermain(models.Model):
    EmpID = models.AutoField(primary_key=True)
    FullName = models.CharField(max_length=100)
    ContactNumber = models.CharField(max_length=20, blank=True, null=True)
    Email = models.EmailField(blank=True, null=True)
    Address = models.TextField(blank=True, null=True)
    ZipCode = models.CharField(max_length=10, blank=True, null=True)
    Contract = models.CharField(max_length=50, blank=True, null=True)
    Shift = models.CharField(max_length=50, blank=True, null=True)  

class Employeemain(models.Model):
    EmpID = models.AutoField(primary_key=True)
    FullName = models.CharField(max_length=100)
    ContactNumber = models.CharField(max_length=20, blank=True, null=True)
    Email = models.EmailField(blank=True, null=True)
    Address = models.TextField(blank=True, null=True)
    ZipCode = models.CharField(max_length=10, blank=True, null=True)
    Contract = models.CharField(max_length=50, blank=True, null=True)
    Shift = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.FullName

class paycheck(models.Model):
    id = models.AutoField(primary_key=True)
    Month = models.CharField(max_length=20)
    Basic = models.DecimalField(max_digits=10, decimal_places=2)
    HRA = models.DecimalField(max_digits=10, decimal_places=2)
    Allowances = models.DecimalField(max_digits=10, decimal_places=2)
    Bonus = models.DecimalField(max_digits=10, decimal_places=2)
    Tax = models.DecimalField(max_digits=10, decimal_places=2)
    PF = models.DecimalField(max_digits=10, decimal_places=2)
    Loan = models.DecimalField(max_digits=10, decimal_places=2)
    OtherDeductions = models.DecimalField(max_digits=10, decimal_places=2)
    TotalEarnings = models.DecimalField(max_digits=10, decimal_places=2)
    TotalDeductions = models.DecimalField(max_digits=10, decimal_places=2)
    NetSalary = models.DecimalField(max_digits=10, decimal_places=2)

    # 👇 Force Django to use EmpId instead of EmpId_id
    EmpId = models.ForeignKey(
        Employeemain,
        on_delete=models.CASCADE,
        db_column='EmpId'
    )

    def __str__(self):
        return f"{self.EmpId.FullName} - {self.Month}"

class EmployeeLogin(models.Model):
    EmpId = models.AutoField(primary_key=True)
    Password = models.CharField(max_length=100)
    FullName = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = 'payrollapp_employee'

    def __str__(self):
        return self.FullName 

        
class CreateEmployee(models.Model):
    emp_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    address = models.TextField()
    zip_code = models.CharField(max_length=10)
    contact_number = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    contract = models.CharField(max_length=50, choices=[
        ('Full Time', 'Full Time'),
        ('Part Time', 'Part Time'),
        ('Contractual', 'Contractual'),
    ])
    shift = models.CharField(max_length=50, choices=[
        ('Morning Shift', 'Morning Shift'),
        ('Afternoon Shift', 'Afternoon Shift'),
        ('Night Shift', 'Night Shift'),
    ])
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    dob = models.DateField()
    joining_date = models.DateField()
    password = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.emp_id} - {self.first_name} {self.last_name}"
    

class Register(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
    ]
    EMPLOYMENT_CHOICES = [
        ('Full-time', 'Full-time'),
        ('Part-time', 'Part-time'),
    ]
    SHIFT_CHOICES = [
        ('Day', 'Day'),
        ('Night', 'Night'),
    ]

    emp_id = models.CharField(max_length=20, unique=True)
    fullname = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=15)
    dob = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    address = models.TextField()
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_CHOICES)
    doj = models.DateField()
    shift = models.CharField(max_length=20, choices=SHIFT_CHOICES)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    bank_account = models.CharField(max_length=50)
    UAN = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.fullname} ({self.emp_id})"

