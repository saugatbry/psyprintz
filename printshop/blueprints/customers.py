from flask import Blueprint, render_template, request
from flask_login import login_required
from printshop.models import db, Customer, PrintJob
from sqlalchemy import func

customers_bp = Blueprint('customers', __name__, url_prefix='/customers')


@customers_bp.route('/')
@login_required
def list_customers():
    search = request.args.get('search', '')
    query = Customer.query

    if search:
        query = query.filter(Customer.name.ilike(f'%{search}%'))

    customers = query.order_by(Customer.total_spent.desc()).all()
    return render_template('customers/list.html', customers=customers, search=search)


@customers_bp.route('/<int:id>')
@login_required
def view_customer(id):
    customer = Customer.query.get_or_404(id)
    jobs = PrintJob.query.filter_by(customer_name=customer.name).order_by(
        PrintJob.created_at.desc()
    ).all()
    return render_template('customers/detail.html', customer=customer, jobs=jobs)
