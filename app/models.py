from app import db
from datetime import datetime

class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True)
    phone = db.Column(db.String(20))
    total_revenue = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='نشط')
    projects = db.relationship('Project', backref='owner', lazy=True)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    budget = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='قيد التنفيذ')
    completion_rate = db.Column(db.Integer, default=0) 
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    # السطر ده هو اللي كان ناقص ومسبب مشكلة الـ NoForeignKeysError
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=True)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(20), nullable=False)
    description = db.Column(db.String(200))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    project = db.relationship('Project', backref=db.backref('transactions', lazy=True))   

class Quote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quote_number = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(100), nullable=False)
    client_name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='قيد المراجعة')
    date_created = db.Column(db.DateTime, default=datetime.utcnow)    

class Supplier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    rating = db.Column(db.Float, default=5.0)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    tags = db.Column(db.String(200))

class Workshop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialty = db.Column(db.String(50))
    manager_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    location = db.Column(db.String(200))
    status = db.Column(db.String(20), default='متاح')
    rating = db.Column(db.Float, default=5.0)

class SystemSettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100), default="بناء بلس")
    company_email = db.Column(db.String(100), default="info@bena-plus.sa")
    company_phone = db.Column(db.String(20), default="+966 11 234 5678")
    address = db.Column(db.String(200), default="الرياض، المملكة العربية السعودية")
    currency = db.Column(db.String(10), default="USD")
    tax_rate = db.Column(db.Float, default=15.0)
    auto_tax = db.Column(db.Boolean, default=True)
    email_notifications = db.Column(db.Boolean, default=True)
    payment_notifications = db.Column(db.Boolean, default=True)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200)) # للتطوير المستقبلي (Login)
    role = db.Column(db.String(20), default='مشاهد') # مسؤول، مدير مشاريع، محاسب، مشاهد
    active = db.Column(db.Boolean, default=True)

    def get_badge_color(self):
        colors = {
            'مسؤول': 'yellow',
            'مدير مشاريع': 'blue',
            'محاسب': 'green',
            'مشاهد': 'zinc'
        }
        return colors.get(self.role, 'zinc')

    # أضف هذا التعديل البسيط لضمان دقة البيانات
def update_client_revenue(client_id):
    client = Client.query.get(client_id)
    # نجمع كل الإيرادات المرتبطة بمشاريع هذا العميل
    total = 0
    for project in client.projects:
        total += sum(t.amount for t in project.transactions if t.type == 'إيراد')
    client.total_revenue = total
    db.session.commit()