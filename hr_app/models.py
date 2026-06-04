from django.db import models

class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

    @property
    def active_count(self):
        return Employee.objects.filter(department=self, status='Active').count()

    @property
    def attrition_count(self):
        return Employee.objects.filter(department=self, status='Left').count()

    @property
    def attrition_rate(self):
        total = Employee.objects.filter(department=self).count()
        if total == 0:
            return 0
        return round((self.attrition_count / total) * 100, 1)


class Employee(models.Model):
    STATUS_CHOICES = [('Active', 'Active'), ('Left', 'Left')]
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female')]
    TRAVEL_CHOICES = [
        ('Non-Travel', 'Non-Travel'),
        ('Travel_Rarely', 'Travel_Rarely'),
        ('Travel_Frequently', 'Travel_Frequently'),
    ]
    OVERTIME_CHOICES = [('Yes', 'Yes'), ('No', 'No')]

    employee_id          = models.CharField(max_length=20, unique=True)
    name                 = models.CharField(max_length=100)
    age                  = models.IntegerField()
    gender               = models.CharField(max_length=10, choices=GENDER_CHOICES)
    marital_status       = models.CharField(max_length=20)
    department           = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    job_role             = models.CharField(max_length=100)
    job_level            = models.IntegerField(default=1)
    job_satisfaction     = models.IntegerField(default=3)
    job_involvement      = models.IntegerField(default=3)
    environment_satisfaction = models.IntegerField(default=3)
    work_life_balance    = models.IntegerField(default=3)
    monthly_income       = models.IntegerField()
    percent_salary_hike  = models.IntegerField(default=11)
    stock_option_level   = models.IntegerField(default=0)
    overtime             = models.CharField(max_length=5, choices=OVERTIME_CHOICES, default='No')
    business_travel      = models.CharField(max_length=30, choices=TRAVEL_CHOICES, default='Non-Travel')
    distance_from_home   = models.IntegerField(default=5)
    education            = models.IntegerField(default=3)
    num_companies_worked = models.IntegerField(default=1)
    total_working_years  = models.IntegerField(default=5)
    years_at_company     = models.IntegerField(default=1)
    years_in_current_role = models.IntegerField(default=1)
    years_since_last_promotion = models.IntegerField(default=0)
    years_with_curr_manager = models.IntegerField(default=1)
    training_times_last_year = models.IntegerField(default=3)
    performance_rating   = models.IntegerField(default=3)
    relationship_satisfaction = models.IntegerField(default=3)

    # Prediction fields
    attrition_prediction = models.CharField(max_length=5, null=True, blank=True)
    risk_score           = models.FloatField(null=True, blank=True)
    status               = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Active')
    date_joined          = models.DateField(auto_now_add=True)
    date_left            = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.employee_id} - {self.name}"

    @property
    def risk_level(self):
        if self.risk_score is None:
            return 'Unknown'
        if self.risk_score >= 0.7:
            return 'High'
        elif self.risk_score >= 0.4:
            return 'Medium'
        return 'Low'


class AttritionLog(models.Model):
    employee     = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date_left    = models.DateField(auto_now_add=True)
    department   = models.CharField(max_length=100)
    job_role     = models.CharField(max_length=100)
    risk_score   = models.FloatField(null=True, blank=True)
    reason       = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.employee.name} left on {self.date_left}"