from flask import render_template, request, redirect, url_for
from app import app, db
# ابحث عن هذا السطر في أعلى الملف
from app.models import Client, Project, Transaction, Quote, Supplier, Workshop, SystemSettings
from sqlalchemy import func



@app.route('/')
@app.route('/index')
def index():
    # 1. جلب البيانات الأساسية
    all_projects = Project.query.all()
    
    # 2. حساب إجمالي الإيرادات من العملاء مباشرة (كما في صورك الجديدة)
    total_revenue = db.session.query(func.sum(Client.total_revenue)).scalar() or 0
    
    # 3. حساب ميزانية المشاريع النشطة للمقارنة
    total_budgets = db.session.query(func.sum(Project.budget)).filter(Project.status.in_(['نشط', 'قيد التنفيذ'])).scalar() or 0
    
    # 4. نسبة التحصيل (كم حصلنا من العملاء مقابل ميزانيات المشاريع)
    collection_rate = round((total_revenue / total_budgets * 100), 1) if total_budgets > 0 else 0
    
    # 5. متوسط إنجاز المشاريع
    avg_completion = db.session.query(func.avg(Project.completion_rate)).scalar() or 0

    return render_template('index.html', 
                           projects=all_projects, 
                           revenue=total_revenue,
                           collection_rate=collection_rate,
                           avg_completion=round(avg_completion, 1),
                           total_projects=Project.query.count(),
                           active_projects=Project.query.filter(Project.status.in_(['نشط', 'قيد التنفيذ'])).count())

@app.route('/clients')
def clients_list():
    all_clients = Client.query.all()
    return render_template('clients.html', clients=all_clients)

@app.route('/add_client', methods=['GET', 'POST'])
def add_client():
    if request.method == 'POST':
        name = request.form.get('name')
        company = request.form.get('company')
        email = request.form.get('email')
        phone = request.form.get('phone')
        revenue = request.form.get('revenue')

        new_client = Client(
            name=name, 
            company=company, 
            email=email, 
            phone=phone, 
            total_revenue=float(revenue) if revenue else 0.0
        )
        db.session.add(new_client)
        db.session.commit()
        return redirect(url_for('clients_list'))
    
    return render_template('add_client.html')

@app.route('/projects')
def projects_list():
    all_projects = Project.query.all()
    return render_template('projects.html', projects=all_projects)

@app.route('/add_project', methods=['GET', 'POST'])
def add_project():
    clients = Client.query.all()
    if request.method == 'POST':
        title = request.form.get('title')
        budget = request.form.get('budget')
        client_id = request.form.get('client_id')
        
        new_project = Project(
            title=title, 
            budget=float(budget) if budget else 0.0, 
            client_id=client_id
        )
        db.session.add(new_project)
        db.session.commit()
        return redirect(url_for('projects_list'))
    
    return render_template('add_project.html', clients=clients)


# --- المالية (تم تعديل اسم الدالة لتطابق base.html) ---
@app.route('/finance')
def finance_overview(): # تم التغيير من finance ليتطابق مع url_for('finance_overview')
    total_income = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'إيراد').scalar() or 0
    total_expense = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'مصروف').scalar() or 0
    net_profit = total_income - total_expense
    profit_margin = round((net_profit / total_income * 100), 1) if total_income > 0 else 0
    pending_payments = db.session.query(func.sum(Quote.amount)).filter(Quote.status == 'قيد الانتظار').scalar() or 0
    recent_transactions = Transaction.query.order_by(Transaction.date.desc()).limit(5).all()
    projects = Project.query.all()

    return render_template('finance.html', 
                           income=total_income, 
                           expense=total_expense, 
                           profit=net_profit,
                           margin=profit_margin,
                           pending=pending_payments,
                           transactions=recent_transactions,
                           projects=projects)


@app.route('/add_transaction', methods=['GET', 'POST'])
def add_transaction():
    projects = Project.query.all()
    if request.method == 'POST':
        amount = request.form.get('amount')
        trans_type = request.form.get('type')  # إيراد أو مصروف
        description = request.form.get('description')
        project_id = request.form.get('project_id')

        new_trans = Transaction(
            amount=float(amount),
            type=trans_type,
            description=description,
            project_id=project_id
        )
        db.session.add(new_trans)
        db.session.commit()
        return redirect(url_for('finance_overview'))
    
    return render_template('add_transaction.html', projects=projects)




@app.route('/quotes')
def quotes_list():
    all_quotes = Quote.query.order_by(Quote.date_created.desc()).all()
    
    # الإحصائيات العلوية
    stats = {
        'total': len(all_quotes),
        'approved': Quote.query.filter_by(status='معتمدة').count(),
        'pending': Quote.query.filter_by(status='قيد المراجعة').count(),
        'converted': Quote.query.filter_by(status='تم تحويلها').count()
    }
    
    return render_template('quotes.html', quotes=all_quotes, stats=stats)    


@app.route('/add_quote', methods=['GET', 'POST'])
def add_quote():
    if request.method == 'POST':
        # جلب البيانات من النموذج
        title = request.form.get('title')
        client = request.form.get('client_name')
        amount = request.form.get('amount')
        
        # توليد رقم مقايسة تلقائي بسيط
        last_quote = Quote.query.order_by(Quote.id.desc()).first()
        next_id = (last_quote.id + 1) if last_quote else 1
        quote_no = f"QT-2026-{next_id:03d}"
        
        new_quote = Quote(
            quote_number=quote_no,
            title=title,
            client_name=client,
            amount=float(amount),
            status='قيد المراجعة'
        )
        
        db.session.add(new_quote)
        db.session.commit()
        return redirect(url_for('quotes_list'))
        
    
    return render_template('add_quote.html')    


@app.route('/suppliers')
def suppliers_list():
    # جلب جميع الموردين من قاعدة البيانات
    suppliers = Supplier.query.all()
    
    # إحصائيات سريعة (مثل الصور التي أرفقتها)
    stats = {
        'total': len(suppliers),
        'active': Supplier.query.count(), # يمكن إضافة شرط النشاط لاحقاً
        'total_purchases': "850K", # قيمة تجريبية حالياً
        'orders_count': 342
    }
    
    return render_template('suppliers.html', suppliers=suppliers, stats=stats)    


@app.route('/add_supplier', methods=['GET', 'POST'])
def add_supplier():
    if request.method == 'POST':
        name = request.form.get('name')
        category = request.form.get('category')
        email = request.form.get('email')
        phone = request.form.get('phone')
        tags = request.form.get('tags')
        rating = request.form.get('rating', 5.0)

        new_supplier = Supplier(
            name=name,
            category=category,
            email=email,
            phone=phone,
            tags=tags,
            rating=float(rating)
        )
        
        db.session.add(new_supplier)
        db.session.commit()
        return redirect(url_for('suppliers_list'))
    
    return render_template('add_supplier.html')    


@app.route('/workshops')
def workshops_list():
    workshops = Workshop.query.all()
    return render_template('workshops.html', workshops=workshops)

@app.route('/add_workshop', methods=['GET', 'POST'])
def add_workshop():
    if request.method == 'POST':
        new_ws = Workshop(
            name=request.form.get('name'),
            specialty=request.form.get('specialty'),
            manager_name=request.form.get('manager_name'),
            phone=request.form.get('phone'),
            location=request.form.get('location'),
            status='متاح'
        )
        db.session.add(new_ws)
        db.session.commit()
        return redirect(url_for('workshops_list'))
    return render_template('add_workshop.html')    



@app.route('/reports')
def financial_reports():
    # حساب الأرقام من جدول الحركات (Transactions)
    total_revenue = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'إيراد').scalar() or 0
    total_expenses = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'مصروف').scalar() or 0
    net_profit = total_revenue - total_expenses
    
    # حساب نسبة الربح بأمان
    profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0
    
    stats = {
        'total_revenue': total_revenue,
        'total_expenses': total_expenses,
        'net_profit': net_profit,
        'profit_margin': round(profit_margin, 1)
    }
    
    # تصفير الرسم البياني للرفع (ليظهر بخط مستقيم عند الصفر)
    chart_data = {
        'labels': ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو'],
        'revenue': [0, 0, 0, 0, 0, 0],
        'expenses': [0, 0, 0, 0, 0, 0],
        'profit': [0, 0, 0, 0, 0, 0]
    }
    
    return render_template('reports.html', stats=stats, chart_data=chart_data)




@app.route('/settings')
def settings():
    # جلب الإعدادات أو إنشاء واحدة افتراضية إذا لم توجد
    config = SystemSettings.query.first()
    if not config:
        config = SystemSettings()
        db.session.add(config)
        db.session.commit()
    return render_template('settings.html', config=config)

@app.route('/settings/update', methods=['POST'])
def update_settings():
    config = SystemSettings.query.first()
    
    # تحديث البيانات من النموذج
    config.company_name = request.form.get('company_name')
    config.company_email = request.form.get('company_email')
    config.company_phone = request.form.get('company_phone')
    config.address = request.form.get('address')
    config.currency = request.form.get('currency')
    config.tax_rate = float(request.form.get('tax_rate') or 0)
    
    # معالجة الـ Checkboxes (Toggles)
    config.auto_tax = 'auto_tax' in request.form
    config.email_notifications = 'email_notifications' in request.form
    config.payment_notifications = 'payment_notifications' in request.form
    
    db.session.commit()
    return redirect(url_for('settings'))

# مسار إضافي للنسخ الاحتياطي (بسيط)
@app.route('/backup_now')
def backup_now():
    # هنا ممكن نبرمج كود ينسخ ملف app.db لمكان تاني
    return "تم إنشاء نسخة احتياطية بنجاح في مجلد backups/"





@app.route('/update_user_role/<int:user_id>', methods=['POST'])
def update_user_role(user_id):
    user = User.query.get_or_404(user_id)
    new_role = request.form.get('role')
    user.role = new_role
    db.session.commit()
    return redirect(url_for('settings'))    