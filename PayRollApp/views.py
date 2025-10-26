from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Q, Sum
import os
from django.templatetags.static import static

from PayRollApp.models import (
    employee,
    DailyRecord,
    MonthlyRecord,
    Employeemain,
    registermain,
    paycheck,
    CreateEmployee,
    EmployeeLogin,  
)
from PayRollApp.forms import EmployeeLoginForm,EmployeeForm
import openpyxl
from openpyxl.styles import  Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from datetime import datetime
from io import BytesIO
import io


from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


# 🔹 Helpers
def get_value(obj, field):
    """Safely get field value or return empty string if not found/None."""
    return getattr(obj, field, "") or ""


def time_to_minutes(t):
    """Convert HH:MM string to total minutes."""
    if not t or t in ["---", "0", "00:00"]:
        return 0
    try:
        h, m = map(int, str(t).split(":"))
        return h * 60 + m
    except:
        return 0


def minutes_to_hhmm(total_minutes):
    """Convert minutes to HH:MM string."""
    h, m = divmod(total_minutes, 60)
    return f"{h:02d}:{m:02d}"

def emp_login_view(request):
    error = None
    if request.method == "POST":
        username = request.POST.get("username")   # from form input
        password = request.POST.get("password")   # from form input

        # Try to match either EmpId (as string) or FullName
        emp = employee.objects.filter(
            Q(EmpId__iexact=username) | Q(FullName__iexact=username),
            Password=password
        ).first()

        if emp:
            # store EmpId in session
            request.session["emp_id"] = emp.EmpId  

            # redirect so page refresh doesn’t resubmit form
            return redirect("employee_data")
        else:
            error = "Invalid Username or Password ❌"

    return render(request, "payment/emp_login.html", {"error": error})

# 🔹 Dashboard & Pages
def admin_dashboard(request):
    current_time = timezone.localtime(timezone.now())
    return render(request, "your_template.html", {"current_time": current_time})


def welcome_view(request):
    return render(request, "payment/welcomePage.html")


def admin_view(request):
    return render(request, "payment/admin_login.html")


def emp_view(request):
    return render(request, "payment/emp_login.html")


def create_view(request):
    return render(request, "payment/create_acc.html")


def adminPage_view(request):
    emp_list = employee.objects.all()
    return render(request, "payment/admin_page.html", {"emp_list": emp_list})


def register_view(request):
    return render(request, "payment/registration.html")


# 🔹 Employee Detail
def employee_detail_view(request, emp_id):
    emp = get_object_or_404(employee, EmpId=emp_id)
    return render(request, "payment/employee_detail.html", {"emp": emp})


def add_background(canvas, doc):
    """
    Draw company logo on top-left corner of each page
    """
    # Resolve logo path from Django static
    logo_url = static('images/SSSD_logo.jpg')
    logo_path = os.path.join(os.getcwd(), logo_url.lstrip('/'))

    # Place the logo (x=40, y=770 works well for A4 size)
    canvas.drawImage(
        logo_path,
        x=40, y=770,       # Top-left corner position
        width=80, height=60,   # Small logo size
        mask="auto"
    )
def export_pdf(request, emp_id):
    emp = get_object_or_404(employee, EmpId=emp_id)
    daily_records =DailyRecord.objects.filter(EmpId_id=emp.EmpId).order_by("Date")

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{emp.FullName}_report.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph("<b>SSSD Corp - Employee Daily Report</b>", styles["Title"]))
    elements.append(Spacer(1, 12))

    # Employee details
    details = [
        ["Employee ID:", emp.EmpId],
        ["Full Name:", emp.FullName],
        ["Designation:", emp.Designation],
        ["Contract Type:", emp.Contract],
        ["Shift:", emp.Shift],
    ]
    table = Table(details, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    # Daily records
    data = [["Date", "Work Hours", "Overtime"]]
    total_hours, total_ot = 0, 0
    for record in daily_records:
        data.append([record.Date.strftime("%d-%m-%Y"), record.WorkHours, record.Overtime])
        total_hours += record.WorkHours
        total_ot += record.Overtime

    data.append(["", "", ""])
    data.append(["Total Work Hours", f"{total_hours:.2f}", ""])
    data.append(["Total Overtime", f"{total_ot:.2f}", ""])

    t = Table(data, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]))
    elements.append(t)

    # Footer
    elements.append(Spacer(1, 20))
    elements.append(Paragraph("© SSSD Corp | Confidential Report", styles["Normal"]))

    # Build PDF with background logo on each page
    doc.build(elements, onFirstPage=add_background, onLaterPages=add_background)

    return response


def export_excel(request, emp_id):
    emp = get_object_or_404(employee, EmpId=emp_id)
    daily_records =DailyRecord.objects.filter(EmpId_id=emp.EmpId).order_by("Date")

    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Employee Report"

    # Title
    ws.merge_cells("A1:D1")
    ws["A1"] = "SSSD Corp - Employee Daily Report"
    ws["A1"].font = Font(size=14, bold=True)
    ws["A1"].alignment = Alignment(horizontal="center")

    # Employee details
    details = [
        ("Employee ID", emp.EmpId),
        ("Full Name", emp.FullName),
        ("Designation", emp.Designation),
        ("Contract Type", emp.Contract),
        ("Shift", emp.Shift),
    ]

    row = 3
    for label, value in details:
        ws[f"A{row}"] = label
        ws[f"B{row}"] = value
        ws[f"A{row}"].font = Font(bold=True)
        row += 1

    # Daily records header
    row += 1
    ws[f"A{row}"] = "Date"
    ws[f"B{row}"] = "Work Hours"
    ws[f"C{row}"] = "Overtime"
    for col in ["A", "B", "C"]:
        ws[f"{col}{row}"].font = Font(bold=True)
        ws[f"{col}{row}"].fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
        ws[f"{col}{row}"].alignment = Alignment(horizontal="center")

    # Daily records data
    total_hours, total_ot = 0, 0
    for record in daily_records:
        row += 1
        ws[f"A{row}"] = record.Date.strftime("%d-%m-%Y")
        ws[f"B{row}"] = record.WorkHours
        ws[f"C{row}"] = record.Overtime
        total_hours += record.WorkHours
        total_ot += record.Overtime

    # Totals
    row += 2
    ws[f"A{row}"] = "Total Work Hours"
    ws[f"B{row}"] = total_hours
    ws[f"A{row}"].font = Font(bold=True)

    row += 1
    ws[f"A{row}"] = "Total Overtime"
    ws[f"B{row}"] = total_ot
    ws[f"A{row}"].font = Font(bold=True)

    for i, col in enumerate(ws.columns, 1):
        max_length = 0
        col_letter = get_column_letter(i)
        for cell in col:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        ws.column_dimensions[col_letter].width = max_length + 2

    # Save to BytesIO buffer
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    # Return response
    response = HttpResponse(
        output,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{emp.FullName}_report.xlsx"'
    return response

def export_employee_monthly_pdf(request, emp_id, year, month):
    emp = get_object_or_404(employee, EmpId=emp_id)

    # Filter records for the month
    records = employee.objects.filter(EmpId=emp_id, Date__year=year, Date__month=month).order_by("Date")

    # Create PDF response
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{emp.FullName}_{year}_{month}_report.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    elements.append(Paragraph(f"Monthly Report for {emp.FullName}", styles['Title']))
    elements.append(Paragraph(f"Month: {datetime.date(year, month, 1).strftime('%B %Y')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # Table header
    data = [["Date", "Shift", "AM In", "AM Out", "PM In", "PM Out", "Work Hours", "Overtime", "Status"]]

    # Add rows
    for rec in records:
        data.append([
            rec.Date.strftime("%d-%m-%Y"),
            rec.Shift,
            rec.AmIn,
            rec.AmOut,
            rec.PmIn,
            rec.PmOut,
            rec.WorkHours,
            rec.Overtime,
            rec.Status
        ])

    # Create table
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightblue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.lightgrey]),
    ]))

    elements.append(table)
    doc.build(elements)

    return response

def export_employee_monthly_excel(request, emp_id, year, month):
    emp = get_object_or_404(employee, EmpId=emp_id)
    records = employee.objects.filter(EmpId=emp_id, Date__year=year, Date__month=month).order_by("Date")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Monthly Report"

    # Header
    ws.append(["Date", "Shift", "AM In", "AM Out", "PM In", "PM Out", "Work Hours", "Overtime", "Status"])

    # Data rows
    for rec in records:
        ws.append([
            rec.Date.strftime("%d-%m-%Y"),
            rec.Shift,
            rec.AmIn,
            rec.AmOut,
            rec.PmIn,
            rec.PmOut,
            rec.WorkHours,
            rec.Overtime,
            rec.Status
        ])

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f'attachment; filename="{emp.FullName}_{year}_{month}_report.xlsx"'
    wb.save(response)

    return response


# 🔹 Monthly & Daily Reports
def monthly_report_view(request):
    search_query = request.GET.get("search", "")
    date_filter = request.GET.get("date", "")

    monthly_list = MonthlyRecord.objects.all()

    if search_query:
        monthly_list = monthly_list.filter(
            Q(FullName__icontains=search_query) | Q(EmpId__icontains=search_query)
        )

    if date_filter:
        try:
            date_obj = datetime.strptime(date_filter, "%Y-%m-%d").date()
            month_str = date_obj.strftime("%Y-%m")
            monthly_list = monthly_list.filter(Month=month_str)
        except ValueError:
            pass

    current_time = timezone.localtime(timezone.now())
    return render(
        request,
        "payment/monthly_report.html",
        {"daily_list": monthly_list, "current_time": current_time},
    )


def daily_report_view(request):
    search_query = request.GET.get("search", "")
    date_filter = request.GET.get("date", "")

    daily_list = DailyRecord.objects.all().select_related("EmpId")

    if search_query:
        daily_list = daily_list.filter(
            Q(EmpId__FullName__icontains=search_query)
            | Q(EmpId__EmpId__icontains=search_query)
        )

    if date_filter:
        try:
            date_obj = datetime.strptime(date_filter, "%Y-%m-%d").date()
            daily_list = daily_list.filter(Date=date_obj)
        except ValueError:
            pass

    totals = (
        daily_list.values("EmpId", "EmpId__FullName")
        .annotate(total_hours=Sum("WorkHours"), total_overtime=Sum("Overtime"))
    )

    context = {
        "daily_list": daily_list,
        "totals": totals,
        "current_time": timezone.localtime(timezone.now()),
        "request": request,
    }
    return render(request, "payment/daily_report.html", context)


# 🔹 Employee List & Register
def employee_list(request):
    query = request.GET.get("q", "").strip()
    employees = employee.objects.all()
    if query:
        employees = employees.filter(
            Q(EmpId__icontains=query) | Q(FullName__icontains=query)
        )
    return render(
        request, "payment/empl_mainui.html", {"employees": employees, "query": query}
    )


def register_list(request):
    register = registermain.objects.all()
    return render(request, "payment/register_newemp.html", {"register": register})


# 🔹 Paycheck (UI + PDF)
def paycheck_view(request):
    employees = employee.objects.all()
    paycheck_obj = None
    employee_obj = None

    if request.method == "POST":
        emp_id = request.POST.get("employee")
        month = request.POST.get("month")
        if month:
            month = month.strip()
        if emp_id and month:
            try:
                employee_obj = employee.objects.get(EmpId=emp_id)
                paycheck_obj = paycheck.objects.filter(
                    EmpId=emp_id, Month__iexact=month
                ).first()
            except employee.DoesNotExist:
                employee_obj, paycheck_obj = None, None

    return render(
        request,
        "payment/paycheck.html",
        {"employees": employees, "employee": employee_obj, "paycheck": paycheck_obj},
    )


def paycheck_pdf_view(request, emp_id, month):
    try:
        employee_obj = get_object_or_404(employee, EmpId=emp_id)
        paycheck_obj = paycheck.objects.filter(
            EmpId=emp_id, Month__iexact=month
        ).first()
        if not paycheck_obj:
            return HttpResponse("No paycheck data found.", status=404)

        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30,
        )
        styles = getSampleStyleSheet()
        story = []

        # Header
        header_style = ParagraphStyle(
            "header", fontSize=14, textColor=colors.HexColor("#003366"), spaceAfter=6
        )
        story.append(Paragraph("<b>SSSD | CORP</b>", header_style))
        story.append(
            Paragraph(
                "1234 Corporate Ave, Hyderabad, India<br/>Phone: +91 9999999999 | Email: hr@sssdcorp.com",
                styles["Normal"],
            )
        )
        story.append(Spacer(1, 12))
        story.append(
            Paragraph(
                "<b>PAYSLIP</b>",
                ParagraphStyle("title", fontSize=20, alignment=1, spaceAfter=12),
            )
        )

        # Employee + Pay Info
        emp_info = f"""
        <b>Employee Information</b><br/>
        Full Name: {get_value(employee_obj, 'FullName')}<br/>
        Employee ID: {get_value(employee_obj, 'EmpId')}<br/>
        Designation: {get_value(employee_obj, 'Designation')}<br/>
        Email: {get_value(employee_obj, 'Email')}<br/>
        """
        pay_info = f"""
        <b>Pay Details</b><br/>
        Pay Date: {get_value(paycheck_obj, 'PayDate')}<br/>
        Month: {get_value(paycheck_obj, 'Month')}<br/>
        Payroll #: {get_value(paycheck_obj, 'id')}<br/>
        Tax Code: {get_value(paycheck_obj, 'TaxCode')}<br/>
        Payment Method: {get_value(paycheck_obj, 'PaymentMethod')}<br/>
        """
        emp_table = Table(
            [[Paragraph(emp_info, styles["Normal"]), Paragraph(pay_info, styles["Normal"])]],
            colWidths=[260, 260],
        )
        emp_table.setStyle(
            TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )
        story.append(emp_table)
        story.append(Spacer(1, 12))

        # Earnings
        earnings_data = [
            ["EARNINGS", "CURRENT", "YTD"],
            ["Basic Pay", get_value(paycheck_obj, "Basic"), get_value(paycheck_obj, "Basic")],
            ["HRA", get_value(paycheck_obj, "HRA"), get_value(paycheck_obj, "HRA")],
            ["Allowances", get_value(paycheck_obj, "Allowances"), get_value(paycheck_obj, "Allowances")],
            ["Bonus", get_value(paycheck_obj, "Bonus"), get_value(paycheck_obj, "Bonus")],
            ["GROSS PAY", get_value(paycheck_obj, "TotalEarnings"), get_value(paycheck_obj, "TotalEarnings")],
        ]
        earnings_table = Table(earnings_data, colWidths=[260, 130, 130])
        earnings_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f2f2f2")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                    ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#d9ead3")),
                    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ]
            )
        )
        story.append(earnings_table)
        story.append(Spacer(1, 12))

        # Deductions
        deductions_data = [
            ["DEDUCTIONS", "CURRENT", "YTD"],
            ["Tax", get_value(paycheck_obj, "Tax"), get_value(paycheck_obj, "Tax")],
            ["PF", get_value(paycheck_obj, "PF"), get_value(paycheck_obj, "PF")],
            ["Loan", get_value(paycheck_obj, "Loan"), get_value(paycheck_obj, "Loan")],
            ["Other Deductions", get_value(paycheck_obj, "OtherDeductions"), get_value(paycheck_obj, "OtherDeductions")],
            ["TOTAL DEDUCTIONS", get_value(paycheck_obj, "TotalDeductions"), get_value(paycheck_obj, "TotalDeductions")],
        ]
        deductions_table = Table(deductions_data, colWidths=[260, 130, 130])
        deductions_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f2f2f2")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                    ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#f4cccc")),
                    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ]
            )
        )
        story.append(deductions_table)
        story.append(Spacer(1, 12))

        # Net Pay
        net_table = Table([["NET PAY", f"{get_value(paycheck_obj, 'NetSalary')}"]], colWidths=[320, 180])
        net_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#d9e1f2")),
                    ("BOX", (0, 0), (-1, -1), 1, colors.black),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTSIZE", (0, 0), (-1, -1), 14),
                    ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                ]
            )
        )
        story.append(net_table)

        # Build PDF
        doc.build(story)
        pdf_value = buffer.getvalue()
        buffer.close()

        response = HttpResponse(pdf_value, content_type="application/pdf")
        response[
            "Content-Disposition"
        ] = f'attachment; filename="Paycheck_{get_value(employee_obj, "EmpId")}_{month}.pdf"'
        return response

    except employee.DoesNotExist:
        return HttpResponse("Employee not found.", status=404)


# 🔹 Register Employee + Delete
# def register_employee_view(request):
#     if request.method == "POST":
#         form = RegisterForm(request.POST)
#         if form.is_valid():
#             form.save()
#             return redirect("employee_list")
#     else:
#         form = RegisterForm()
#     return render(request, "payment/employee_register.html", {"form": form})


def register_employee(request):
    if request.method == "POST":
        emp = employee(
            EmpId=request.POST["EmpId"],
            FullName=request.POST["FullName"],
            Designation=request.POST["Designation"],
            Contract=request.POST["Contract"],
            DateOfBirth=request.POST["DateOfBirth"],
            DateOfJoining=request.POST["DateOfJoining"],
            Email=request.POST["Email"],
            UANNumber=request.POST["UANNumber"],
            Password=request.POST["Password"],

            # Default values for skipped fields
            Shift="Morning",
            AmIn="09:00:00",
            AmOut="12:00:00",
            PmIn="13:00:00",
            PmOut="17:00:00",
            WorkHours="08:00:00",
            Overtime="00:00:00",
            Status="Offline",
        )
        emp.save()
        return redirect("employee_list")  # after registration
    return render(request, "payment/register_newemp.html")
from django.views.decorators.http import require_http_methods

@require_http_methods(["GET", "POST"])
def delete_employee(request, emp_id):
    emp = get_object_or_404(employee, EmpId=emp_id)
    if request.method == "POST":
        emp.delete()
        return redirect("employee_list")
    return render(request, "payment/delete.html", {"emp": emp})

def employee_data_view(request):
    emp_id = request.session.get("emp_id")
    if not emp_id:
        return redirect("emp_login")

    emp = employee.objects.get(EmpId=emp_id)
    return render(request, "payment/Employee_data.html", {"employee": emp})


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime


@csrf_exempt
def time_in(request):
    if request.method == "POST":
        data = json.loads(request.body)
        emp_id = data.get("EmpId")
        time_in = datetime.fromisoformat(data.get("time_in").replace("Z",""))

        emp = employee.objects.get(EmpId=emp_id)
        DailyRecord.objects.create(
            EmpId=emp,
            Date=datetime.now().date(),
            WorkHours=0,
            Overtime=0,
            InTime=time_in
        )
        return JsonResponse({"status":"Time In saved"})

@csrf_exempt
def time_out(request):
    if request.method == "POST":
        data = json.loads(request.body)
        emp_id = data.get("EmpId")
        time_out = datetime.fromisoformat(data.get("time_out").replace("Z",""))
        total_hours = float(data.get("total_hours"))
        overtime = float(data.get("overtime"))

        emp = employee.objects.get(EmpId=emp_id)
        record = DailyRecord.objects.filter(EmpId=emp, Date=datetime.now().date()).last()
        if record:
            record.OutTime = time_out
            record.WorkHours = total_hours
            record.Overtime = overtime
            record.save()

        return JsonResponse({"status":"Time Out saved"})
