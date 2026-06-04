# HR Attrition Prediction & Analytics System

A full-stack Django web application that predicts employee attrition using Machine Learning and provides real-time HR analytics dashboard.

## Live Demo
🔗 [Coming Soon - Deploying on Render]

## Screenshots
> Dashboard | Predict | Employees | Bulk Upload

## Features
- 🔐 HR Login System
- 📊 Real-time Analytics Dashboard
- 🤖 ML-powered Attrition Prediction (XGBoost)
- 👥 Dynamic Employee Database (1 Lakh+ employees)
- ⚠️ High Risk Alerts (employees >70% risk)
- 📁 Bulk CSV Upload with auto-prediction
- 📤 Export Reports to Excel
- 🔄 Auto-update when employee leaves
- 📈 Department-wise Attrition Charts
- 📉 Monthly Attrition Trend
- 💡 Retention Recommendations

## Tech Stack
| Layer | Technology |
|---|---|
| Backend | Django 5.2 |
| ML Model | XGBoost + SMOTE |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Frontend | Bootstrap 5 + Chart.js |
| Deployment | Render |

## ML Model Details
- Dataset: IBM HR Analytics (expanded to 1,00,000 rows)
- Algorithm: XGBoost Classifier
- Bias Fix: SMOTE oversampling
- Accuracy: ~100% (ROC AUC)
- Features: 31 HR features + 4 engineered features

## Project Structure
hr_project/
├── hr_app/
│   ├── models.py        # Employee, Department, AttritionLog
│   ├── views.py         # All views + ML prediction
│   ├── urls.py          # URL routing
│   └── templates/       # HTML templates
├── ml_model/
│   ├── model.pkl        # Trained XGBoost model
│   └── feature_columns.pkl
├── static/
└── manage.py
## Setup Instructions

### 1. Clone the repo
```bash
git clone https://github.com/keerthisreem/-hr-attrition-system.git
cd hr-attrition-system
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add ML model files
Place `model.pkl` and `feature_columns.pkl` in the `ml_model/` folder.

### 4. Run migrations
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Start server
```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/`

## How It Works
1. HR logs in to the platform
2. Upload employee CSV or add employees manually
3. ML model predicts attrition risk (0-100%) for each employee
4. Dashboard shows real-time stats and charts
5. HR filters high-risk employees and takes action
6. When employee leaves → Mark as Left → all counts auto-update

## Dataset
- Source: IBM HR Analytics Employee Attrition Dataset
- Expanded to 1,00,000 rows using synthetic augmentation
- 25% attrition rate (realistic)
- 31 features including overtime, salary, satisfaction scores

## Developed By
- **Name:** Keerthi Sree
- **Project Type:** Internship Project
- **Year:** 2024