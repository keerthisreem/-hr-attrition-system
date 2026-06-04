import joblib
import numpy as np
import pandas as pd
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
import openpyxl
from .models import Employee, Department, AttritionLog

# Load ML model once
try:
    model = joblib.load(settings.ML_MODEL_PATH)
    feature_columns = joblib.load(settings.FEATURE_COLUMNS_PATH)
    print("Model loaded successfully!")
except Exception as e:
    print(f"Model load failed: {e}")
    model = None
    feature_columns = []


def predict_attrition(employee):
    if model is None:
        return 'No', 0.0
    try:
        from sklearn.preprocessing import LabelEncoder
        data = {
            'Age':                      employee.age,
            'BusinessTravel':           employee.business_travel,
            'DailyRate':                300,
            'Department':               employee.department.name if employee.department else 'Sales',
            'DistanceFromHome':         employee.distance_from_home,
            'Education':                employee.education,
            'EducationField':           'Life Sciences',
            'EnvironmentSatisfaction':  employee.environment_satisfaction,
            'Gender':                   employee.gender,
            'HourlyRate':               50,
            'JobInvolvement':           employee.job_involvement,
            'JobLevel':                 employee.job_level,
            'JobRole':                  employee.job_role,
            'JobSatisfaction':          employee.job_satisfaction,
            'MaritalStatus':            employee.marital_status,
            'MonthlyIncome':            employee.monthly_income,
            'MonthlyRate':              10000,
            'NumCompaniesWorked':       employee.num_companies_worked,
            'OverTime':                 employee.overtime,
            'PercentSalaryHike':        employee.percent_salary_hike,
            'PerformanceRating':        employee.performance_rating,
            'RelationshipSatisfaction': employee.relationship_satisfaction,
            'StockOptionLevel':         employee.stock_option_level,
            'TotalWorkingYears':        employee.total_working_years,
            'TrainingTimesLastYear':    employee.training_times_last_year,
            'WorkLifeBalance':          employee.work_life_balance,
            'YearsAtCompany':           employee.years_at_company,
            'YearsInCurrentRole':       employee.years_in_current_role,
            'YearsSinceLastPromotion':  employee.years_since_last_promotion,
            'YearsWithCurrManager':     employee.years_with_curr_manager,
        }
        df = pd.DataFrame([data])
        cat_cols = df.select_dtypes(include='object').columns
        le = LabelEncoder()
        for col in cat_cols:
            df[col] = le.fit_transform(df[col].astype(str))
        df['IncomePerYear']      = df['MonthlyIncome'] * 12
        df['TenureRatio']        = df['YearsAtCompany'] / (df['TotalWorkingYears'] + 1)
        df['PromotionWaitScore'] = df['YearsSinceLastPromotion'] / (df['YearsAtCompany'] + 1)
        df['SatisfactionIndex']  = (df['JobSatisfaction'] + df['EnvironmentSatisfaction'] + df['RelationshipSatisfaction']) / 3
        for col in feature_columns:
            if col not in df.columns:
                df[col] = 0
        df = df[feature_columns]
        prob = model.predict_proba(df)[0][1]
        pred = 'Yes' if prob >= 0.5 else 'No'
        return pred, round(float(prob), 4)
    except Exception as e:
        print("Prediction error:", e)
        return 'No', 0.0


# ── AUTH ──────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'hr_app/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# ── DASHBOARD ─────────────────────────────────────────────

@login_required
def dashboard(request):
    total          = Employee.objects.count()
    active         = Employee.objects.filter(status='Active').count()
    left           = Employee.objects.filter(status='Left').count()
    high_risk      = Employee.objects.filter(status='Active', risk_score__gte=0.7).count()
    attrition_rate = round((left / total * 100), 1) if total > 0 else 0

    departments  = Department.objects.all()
    dept_labels  = [d.name for d in departments]
    dept_active  = [d.active_count for d in departments]
    dept_left    = [d.attrition_count for d in departments]

    from django.db.models import Count
    from django.db.models.functions import TruncMonth
    monthly = (AttritionLog.objects
               .annotate(month=TruncMonth('date_left'))
               .values('month')
               .annotate(count=Count('id'))
               .order_by('month')[:12])
    trend_labels = [m['month'].strftime('%b %Y') if m['month'] else '' for m in monthly]
    trend_data   = [m['count'] for m in monthly]

    high_risk_emps = Employee.objects.filter(
        status='Active', risk_score__gte=0.7).order_by('-risk_score')[:10]

    context = {
        'total': total, 'active': active, 'left': left,
        'high_risk': high_risk, 'attrition_rate': attrition_rate,
        'dept_labels': dept_labels,
        'dept_active': dept_active,
        'dept_left': dept_left,
        'trend_labels': trend_labels,
        'trend_data': trend_data,
        'high_risk_emps': high_risk_emps,
    }
    return render(request, 'hr_app/dashboard.html', context)


# ── PREDICT ───────────────────────────────────────────────

@login_required
def predict(request):
    departments = Department.objects.all()
    result = None
    if request.method == 'POST':
        try:
            emp = Employee()
            emp.age                        = int(request.POST.get('age'))
            emp.gender                     = request.POST.get('gender')
            emp.marital_status             = request.POST.get('marital_status')
            emp.department                 = Department.objects.get(id=request.POST.get('department'))
            emp.job_role                   = request.POST.get('job_role')
            emp.job_level                  = int(request.POST.get('job_level'))
            emp.job_satisfaction           = int(request.POST.get('job_satisfaction'))
            emp.job_involvement            = int(request.POST.get('job_involvement'))
            emp.environment_satisfaction   = int(request.POST.get('environment_satisfaction'))
            emp.work_life_balance          = int(request.POST.get('work_life_balance'))
            emp.monthly_income             = int(request.POST.get('monthly_income'))
            emp.overtime                   = request.POST.get('overtime')
            emp.business_travel            = request.POST.get('business_travel')
            emp.distance_from_home         = int(request.POST.get('distance_from_home'))
            emp.total_working_years        = int(request.POST.get('total_working_years'))
            emp.years_at_company           = int(request.POST.get('years_at_company'))
            emp.years_since_last_promotion = int(request.POST.get('years_since_last_promotion'))
            emp.num_companies_worked       = int(request.POST.get('num_companies_worked'))
            emp.performance_rating         = int(request.POST.get('performance_rating', 3))
            emp.relationship_satisfaction  = int(request.POST.get('relationship_satisfaction', 3))
            emp.years_in_current_role      = int(request.POST.get('years_in_current_role', 1))
            emp.years_with_curr_manager    = int(request.POST.get('years_with_curr_manager', 1))
            emp.training_times_last_year   = int(request.POST.get('training_times_last_year', 3))
            emp.percent_salary_hike        = int(request.POST.get('percent_salary_hike', 11))
            emp.stock_option_level         = int(request.POST.get('stock_option_level', 0))
            emp.education                  = int(request.POST.get('education', 3))

            pred, prob = predict_attrition(emp)
            result = {
                'prediction': pred,
                'probability': round(prob * 100, 1),
                'risk_level': 'High' if prob >= 0.7 else 'Medium' if prob >= 0.4 else 'Low'
            }
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return render(request, 'hr_app/predict.html', {'departments': departments, 'result': result})


# ── EMPLOYEES ─────────────────────────────────────────────

@login_required
def employees(request):
    status = request.GET.get('status', 'Active')
    dept   = request.GET.get('dept', '')
    risk   = request.GET.get('risk', '')

    emps = Employee.objects.filter(status=status).select_related('department')
    if dept:
        emps = emps.filter(department__name=dept)
    if risk == 'High':
        emps = emps.filter(risk_score__gte=0.7)
    elif risk == 'Medium':
        emps = emps.filter(risk_score__gte=0.4, risk_score__lt=0.7)
    elif risk == 'Low':
        emps = emps.filter(risk_score__lt=0.4)

    departments = Department.objects.all()
    return render(request, 'hr_app/employees.html', {
        'employees': emps,
        'departments': departments,
        'status': status,
        'selected_dept': dept,
        'selected_risk': risk,
    })


@login_required
def add_employee(request):
    departments = Department.objects.all()
    if request.method == 'POST':
        try:
            emp = Employee()
            emp.employee_id                = request.POST.get('employee_id')
            emp.name                       = request.POST.get('name')
            emp.age                        = int(request.POST.get('age'))
            emp.gender                     = request.POST.get('gender')
            emp.marital_status             = request.POST.get('marital_status')
            emp.department                 = Department.objects.get(id=request.POST.get('department'))
            emp.job_role                   = request.POST.get('job_role')
            emp.job_level                  = int(request.POST.get('job_level'))
            emp.job_satisfaction           = int(request.POST.get('job_satisfaction'))
            emp.job_involvement            = int(request.POST.get('job_involvement'))
            emp.environment_satisfaction   = int(request.POST.get('environment_satisfaction'))
            emp.work_life_balance          = int(request.POST.get('work_life_balance'))
            emp.monthly_income             = int(request.POST.get('monthly_income'))
            emp.overtime                   = request.POST.get('overtime')
            emp.business_travel            = request.POST.get('business_travel')
            emp.distance_from_home         = int(request.POST.get('distance_from_home'))
            emp.total_working_years        = int(request.POST.get('total_working_years'))
            emp.years_at_company           = int(request.POST.get('years_at_company'))
            emp.years_since_last_promotion = int(request.POST.get('years_since_last_promotion'))
            emp.num_companies_worked       = int(request.POST.get('num_companies_worked'))
            emp.performance_rating         = int(request.POST.get('performance_rating', 3))
            emp.relationship_satisfaction  = int(request.POST.get('relationship_satisfaction', 3))
            emp.years_in_current_role      = int(request.POST.get('years_in_current_role', 1))
            emp.years_with_curr_manager    = int(request.POST.get('years_with_curr_manager', 1))
            emp.training_times_last_year   = int(request.POST.get('training_times_last_year', 3))
            emp.percent_salary_hike        = int(request.POST.get('percent_salary_hike', 11))
            emp.stock_option_level         = int(request.POST.get('stock_option_level', 0))
            emp.education                  = int(request.POST.get('education', 3))

            pred, prob = predict_attrition(emp)
            emp.attrition_prediction = pred
            emp.risk_score = prob
            emp.save()
            messages.success(request, f'Employee {emp.name} added successfully!')
            return redirect('employees')
        except Exception as e:
            messages.error(request, f'Error adding employee: {e}')
    return render(request, 'hr_app/add_employee.html', {'departments': departments})


@login_required
def mark_left(request, emp_id):
    emp = get_object_or_404(Employee, id=emp_id)
    if emp.status == 'Active':
        emp.status    = 'Left'
        emp.date_left = timezone.now().date()
        emp.save()
        AttritionLog.objects.create(
            employee   = emp,
            department = emp.department.name if emp.department else '',
            job_role   = emp.job_role,
            risk_score = emp.risk_score,
        )
        messages.success(request, f'{emp.name} marked as left. Dashboard updated!')
    return redirect('employees')


# ── BULK UPLOAD ───────────────────────────────────────────

@login_required
def bulk_upload(request):
    if request.method == 'POST' and request.FILES.get('csv_file'):
        try:
            csv_file = request.FILES['csv_file']
            df = pd.read_csv(csv_file)
            count = 0
            for _, row in df.iterrows():
                dept, _ = Department.objects.get_or_create(
                    name=row.get('Department', 'General'))
                emp = Employee(
                    employee_id              = row.get('EmployeeID', f'EMP{count}'),
                    name                     = row.get('Name', f'Employee {count}'),
                    age                      = int(row.get('Age', 30)),
                    gender                   = row.get('Gender', 'Male'),
                    marital_status           = row.get('MaritalStatus', 'Single'),
                    department               = dept,
                    job_role                 = row.get('JobRole', 'Analyst'),
                    job_level                = int(row.get('JobLevel', 1)),
                    job_satisfaction         = int(row.get('JobSatisfaction', 3)),
                    job_involvement          = int(row.get('JobInvolvement', 3)),
                    environment_satisfaction = int(row.get('EnvironmentSatisfaction', 3)),
                    work_life_balance        = int(row.get('WorkLifeBalance', 3)),
                    monthly_income           = int(row.get('MonthlyIncome', 5000)),
                    overtime                 = row.get('OverTime', 'No'),
                    business_travel          = row.get('BusinessTravel', 'Non-Travel'),
                    distance_from_home       = int(row.get('DistanceFromHome', 5)),
                    total_working_years      = int(row.get('TotalWorkingYears', 5)),
                    years_at_company         = int(row.get('YearsAtCompany', 1)),
                    years_since_last_promotion = int(row.get('YearsSinceLastPromotion', 0)),
                    num_companies_worked     = int(row.get('NumCompaniesWorked', 1)),
                    performance_rating       = int(row.get('PerformanceRating', 3)),
                    relationship_satisfaction = int(row.get('RelationshipSatisfaction', 3)),
                    years_in_current_role    = int(row.get('YearsInCurrentRole', 1)),
                    years_with_curr_manager  = int(row.get('YearsWithCurrManager', 1)),
                    training_times_last_year = int(row.get('TrainingTimesLastYear', 3)),
                    percent_salary_hike      = int(row.get('PercentSalaryHike', 11)),
                    stock_option_level       = int(row.get('StockOptionLevel', 0)),
                    education                = int(row.get('Education', 3)),
                )
                pred, prob = predict_attrition(emp)
                emp.attrition_prediction = pred
                emp.risk_score = prob
                emp.save()
                count += 1
            messages.success(request, f'{count} employees uploaded successfully!')
            return redirect('employees')
        except Exception as e:
            messages.error(request, f'Upload error: {e}')
    return render(request, 'hr_app/bulk_upload.html')


# ── EXPORT ────────────────────────────────────────────────

@login_required
def export_excel(request):
    emps = Employee.objects.all().select_related('department')
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'HR Attrition Report'
    headers = ['ID', 'Name', 'Age', 'Department', 'Job Role',
               'Status', 'Risk Score', 'Risk Level', 'Prediction', 'Date Joined']
    ws.append(headers)
    for emp in emps:
        ws.append([
            emp.employee_id, emp.name, emp.age,
            emp.department.name if emp.department else '',
            emp.job_role, emp.status,
            emp.risk_score, emp.risk_level,
            emp.attrition_prediction,
            str(emp.date_joined)
        ])
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=hr_attrition_report.xlsx'
    wb.save(response)
    return response