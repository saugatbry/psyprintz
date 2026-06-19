from datetime import datetime, date, timedelta
from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func
from printshop.models import db, PrintJob, Customer, PrintStats

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def index():
    today = date.today()
    month_start = today.replace(day=1)

    today_revenue = db.session.query(func.sum(PrintJob.total_amount)).filter(
        func.date(PrintJob.created_at) == today,
        PrintJob.payment_status == 'Paid'
    ).scalar() or 0

    total_revenue = db.session.query(func.sum(PrintJob.total_amount)).filter(
        PrintJob.payment_status == 'Paid'
    ).scalar() or 0

    pending_amount = db.session.query(func.sum(PrintJob.total_amount)).filter(
        PrintJob.payment_status == 'Pending'
    ).scalar() or 0

    pending_customers = Customer.query.filter(
        Customer.pending_amount > 0
    ).count()

    total_jobs = PrintJob.query.count()
    total_pages = db.session.query(func.sum(PrintJob.pages * PrintJob.copies)).scalar() or 0

    recent_jobs = PrintJob.query.order_by(PrintJob.created_at.desc()).limit(5).all()

    pending_jobs = PrintJob.query.filter(
        PrintJob.payment_status == 'Pending'
    ).order_by(PrintJob.created_at.desc()).limit(5).all()

    last_30_days = [(today - timedelta(days=i)) for i in range(29, -1, -1)]
    revenue_data = []
    for d in last_30_days:
        rev = db.session.query(func.sum(PrintJob.total_amount)).filter(
            func.date(PrintJob.created_at) == d,
            PrintJob.payment_status == 'Paid'
        ).scalar() or 0
        revenue_data.append(float(rev))

    labels_30 = [d.strftime('%b %d') for d in last_30_days]

    stats_today = PrintStats.query.filter_by(date=today).first()

    month_pages = db.session.query(func.sum(PrintStats.total_pages)).filter(
        PrintStats.date >= month_start
    ).scalar() or 0

    stats_records = PrintStats.query.order_by(PrintStats.date.asc()).all()
    pages_chart_labels = [s.date.strftime('%b %d') for s in stats_records]
    pages_chart_data = [s.total_pages for s in stats_records]

    return render_template(
        'dashboard.html',
        today_revenue=round(today_revenue, 2),
        total_revenue=round(total_revenue, 2),
        pending_amount=round(pending_amount, 2),
        pending_customers=pending_customers,
        total_jobs=total_jobs,
        total_pages=int(total_pages),
        recent_jobs=recent_jobs,
        pending_jobs=pending_jobs,
        labels_30=labels_30,
        revenue_data=revenue_data,
        stats_today=stats_today,
        month_pages=int(month_pages),
        pages_chart_labels=pages_chart_labels,
        pages_chart_data=pages_chart_data
    )
