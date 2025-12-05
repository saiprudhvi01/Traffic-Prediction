# 🚨 Troubleshooting Guide

## Common Django Setup Issues and Solutions

### 1. **"App name is not present" Error**

**Problem**: Django can't find your app in the INSTALLED_APPS setting.

**Solution**: 
- ✅ **Fixed**: Updated `project2/settings.py` to include `'new_app'` instead of `'your_app_name'`
- Verify the app name matches exactly: `'new_app'`

### 2. **Import Errors**

**Problem**: Python can't import modules or models.

**Solutions**:
- ✅ **Fixed**: Moved all model imports to the top of `views.py`
- ✅ **Fixed**: Corrected syntax errors in `admin.py`
- Check that all Python files have correct syntax
- Ensure no circular imports exist

### 3. **Database Migration Issues**

**Problem**: Database tables not created or updated.

**Solutions**:
```bash
# Create new migrations
python manage.py makemigrations new_app

# Apply migrations
python manage.py migrate

# If you get errors, try:
python manage.py makemigrations --empty new_app
python manage.py migrate --fake new_app
python manage.py migrate
```

### 4. **Static Files Not Loading**

**Problem**: CSS, JavaScript, or images not displaying.

**Solutions**:
```bash
# Collect static files
python manage.py collectstatic

# Or run with insecure flag for development
python manage.py runserver --insecure
```

### 5. **Package Installation Issues**

**Problem**: Required packages not installed or version conflicts.

**Solutions**:
```bash
# Install requirements
pip install -r requirements.txt

# If you get version conflicts, try:
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall

# For specific packages:
pip install Django>=3.2.0
pip install numpy pandas matplotlib seaborn
pip install scikit-learn joblib requests
pip install plotly geopy
```

### 6. **Python Path Issues**

**Problem**: Python can't find Django modules.

**Solutions**:
- Ensure you're running commands from the project root directory
- Check that `manage.py` is in your current directory
- Verify the project structure matches Django conventions

### 7. **Template Not Found Errors**

**Problem**: Django can't find HTML template files.

**Solutions**:
- Verify templates are in the correct directory: `new_app/templates/`
- Check template names match exactly in views
- Ensure `APP_DIRS: True` in settings.py

### 8. **URL Configuration Issues**

**Problem**: URLs not routing correctly.

**Solutions**:
- Check `project2/urls.py` includes `new_app.urls`
- Verify `new_app/urls.py` has correct path definitions
- Ensure view function names match URL patterns

## 🔧 Quick Fix Commands

### **Step-by-Step Setup**:
```bash
# 1. Navigate to project directory
cd Academic-Traffic-Final_Project-main

# 2. Install requirements
pip install -r requirements.txt

# 3. Create migrations
python manage.py makemigrations new_app

# 4. Apply migrations
python manage.py migrate

# 5. Create superuser (optional)
python manage.py createsuperuser

# 6. Start server
python manage.py runserver
```

### **Alternative Setup Script**:
```bash
# Use the automated setup script
python start_project.py
```

## 🧪 Testing Your Setup

### **Run the Test Script**:
```bash
python test_setup.py
```

This will:
- ✅ Check file structure
- ✅ Test Django imports
- ✅ Verify weather API connectivity
- ✅ Provide detailed error reports

### **Manual Django Check**:
```bash
python manage.py check
```

This will:
- ✅ Validate Django configuration
- ✅ Check for common issues
- ✅ Verify app settings

## 📁 Project Structure Verification

Ensure your project has this structure:
```
Academic-Traffic-Final_Project-main/
├── manage.py
├── project2/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── new_app/
│   ├── __init__.py
│   ├── admin.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── templates/
├── requirements.txt
└── README_ENHANCED.md
```

## 🚀 Getting Started

### **1. First Time Setup**:
```bash
python start_project.py
```

### **2. Manual Setup**:
```bash
pip install -r requirements.txt
python manage.py makemigrations new_app
python manage.py migrate
python manage.py runserver
```

### **3. Access Your Application**:
- **Main Site**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **Login**: http://127.0.0.1:8000/login_view/

## 🆘 Still Having Issues?

### **Check Error Logs**:
- Look for specific error messages in the terminal
- Check Django debug page for detailed error information
- Verify Python version compatibility (3.8+)

### **Common Debugging Steps**:
1. **Restart Python/Django**: Sometimes import issues resolve after restart
2. **Check File Permissions**: Ensure all files are readable
3. **Verify Internet Connection**: Required for weather API calls
4. **Clear Python Cache**: Delete `__pycache__` directories if needed

### **Get Help**:
- Run `python test_setup.py` for detailed diagnostics
- Check the error message carefully for specific details
- Verify all files exist and have correct content

---

**🎯 Goal**: Get your enhanced traffic prediction system running with weather integration and advanced analytics!

**💡 Tip**: Start with the test script to identify specific issues, then use the troubleshooting steps above.
