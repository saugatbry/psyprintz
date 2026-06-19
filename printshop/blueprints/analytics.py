from datetime import datetime, date, timedelta
from flask import Blueprint, render_template, request
from flask_login import login_required
from sqlalchemy import func, extract
from printshop.models import db, PrintJob, Customer

analytics_bp = Blueprint('analytics', __name__, url_prefix='/analytics')


@analytics_bp.route('/')
@login_required
def index():
    today = date.today()

    daily_rows = db.session.query(
        func.date(PrintJob.created_at).label('day'),
        func.sum(PrintJob.total_amount)
    ).filter(
        PrintJob.payment_status == 'Paid'
    ).group_by(
        func.date(PrintJob.created_at)
    ).order_by(
        func.date(PrintJob.created_at).desc()
    ).limit(30).all()
    daily_revenue = [{'day': str(r.day), 'amount': float(r[1])} for r in reversed(daily_rows)]

    monthly_rows = db.session.query(
        extract('year', PrintJob.created_at).label('year'),
        extract('month', PrintJob.created_at).label('month'),
        func.sum(PrintJob.total_amount)
    ).filter(
        PrintJob.payment_status == 'Paid'
    ).group_by(
        extract('year', PrintJob.created_at),
        extract('month', PrintJob.created_at)
    ).order_by(
        extract('year', PrintJob.created_at).desc(),
        extract('month', PrintJob.created_at).desc()
    ).limit(12).all()
    monthly_revenue = [{'year': int(r.year), 'month': int(r.month), 'amount': float(r[2])} for r in reversed(monthly_rows)]

    service_rows = db.session.query(
        PrintJob.service_type,
        func.sum(PrintJob.total_amount)
    ).filter(
        PrintJob.payment_status == 'Paid'
    ).group_by(PrintJob.service_type).all()
    service_earnings = [{'name': r[0], 'amount': float(r[1])} for r in service_rows]

    total_pages = db.session.query(func.sum(PrintJob.pages * PrintJob.copies)).scalar() or 0
    paid_pages = db.session.query(func.sum(PrintJob.pages * PrintJob.copies)).filter(
        PrintJob.payment_status == 'Paid'
    ).scalar() or 0

    top_rows = db.session.query(
        Customer.name,
        Customer.total_spent,
        Customer.visit_count
    ).order_by(Customer.total_spent.desc()).limit(10).all()
    top_customers = [{'name': r.name, 'total_spent': r.total_spent, 'visit_count': r.visit_count} for r in top_rows]

    return render_template(
        'analytics/index.html',
        daily_revenue=daily_revenue,
        monthly_revenue=monthly_revenue,
        service_earnings=service_earnings,
        total_pages=int(total_pages),
        paid_pages=int(paid_pages),
        top_customers=top_customers
    )
