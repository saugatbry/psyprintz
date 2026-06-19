import csv
import io
from datetime import datetime
from flask import Blueprint, Response
from flask_login import login_required
from printshop.models import db, PrintJob
from sqlalchemy import func

exports_bp = Blueprint('exports', __name__, url_prefix='/export')


def make_csv_response(filename, header, rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(header)
    writer.writerows(rows)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )


@exports_bp.route('/jobs')
@login_required
def export_jobs():
    jobs = PrintJob.query.order_by(PrintJob.created_at.desc()).all()
    header = ['ID', 'Customer Name', 'Phone', 'Service Type', 'Pages', 'Copies',
              'Price Per Page', 'Total Amount', 'Payment Status', 'Notes', 'Date']
    rows = [[
        j.id, j.customer_name, j.phone, j.service_type, j.pages, j.copies,
        j.price_per_page, j.total_amount, j.payment_status, j.notes,
        j.created_at.strftime('%Y-%m-%d') if j.created_at else ''
    ] for j in jobs]
    return make_csv_response('print_jobs.csv', header, rows)


@exports_bp.route('/payments')
@login_required
def export_payments():
    jobs = PrintJob.query.filter_by(payment_status='Pending').order_by(
        PrintJob.created_at.desc()
    ).all()
    header = ['ID', 'Customer Name', 'Amount Due', 'Date', 'Notes']
    rows = [[
        j.id, j.customer_name, j.total_amount,
        j.created_at.strftime('%Y-%m-%d') if j.created_at else '',
        j.notes or ''
    ] for j in jobs]
    return make_csv_response('pending_payments.csv', header, rows)


@exports_bp.route('/revenue')
@login_required
def export_revenue():
    from sqlalchemy import func, extract
    revenues = db.session.query(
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
    ).all()

    header = ['Year', 'Month', 'Revenue']
    rows = [[r[0], r[1], round(r[2], 2)] for r in revenues]
    return make_csv_response('revenue_report.csv', header, rows)
