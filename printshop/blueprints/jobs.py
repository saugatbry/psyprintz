from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import func
from printshop.models import db, PrintJob, Customer

jobs_bp = Blueprint('jobs', __name__, url_prefix='/jobs')


@jobs_bp.route('/')
@login_required
def list_jobs():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    search = request.args.get('search', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    payment_status = request.args.get('payment_status', '')

    query = PrintJob.query

    if search:
        query = query.filter(PrintJob.customer_name.ilike(f'%{search}%'))
    if payment_status:
        query = query.filter(PrintJob.payment_status == payment_status)
    if date_from:
        query = query.filter(func.date(PrintJob.created_at) >= datetime.strptime(date_from, '%Y-%m-%d').date())
    if date_to:
        query = query.filter(func.date(PrintJob.created_at) <= datetime.strptime(date_to, '%Y-%m-%d').date())

    query = query.order_by(PrintJob.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    jobs = pagination.items

    return render_template(
        'jobs/list.html',
        jobs=jobs,
        pagination=pagination,
        search=search,
        date_from=date_from,
        date_to=date_to,
        payment_status=payment_status
    )


@jobs_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_job():
    if request.method == 'POST':
        customer_name = request.form['customer_name']
        phone = request.form.get('phone', '')
        service_type = request.form['service_type']
        pages = int(request.form['pages'])
        copies = int(request.form.get('copies', 1))
        price_per_page = float(request.form['price_per_page'])
        payment_status = request.form['payment_status']
        notes = request.form.get('notes', '')

        total_amount = pages * copies * price_per_page

        job = PrintJob(
            customer_name=customer_name,
            phone=phone,
            service_type=service_type,
            pages=pages,
            copies=copies,
            price_per_page=price_per_page,
            total_amount=total_amount,
            payment_status=payment_status,
            notes=notes
        )
        db.session.add(job)

        customer = Customer.query.filter_by(name=customer_name).first()
        if not customer:
            customer = Customer(name=customer_name, phone=phone)
            db.session.add(customer)

        customer.visit_count = (customer.visit_count or 0) + 1
        if payment_status == 'Paid':
            customer.total_spent = (customer.total_spent or 0) + total_amount
        else:
            customer.pending_amount = (customer.pending_amount or 0) + total_amount

        if phone and not customer.phone:
            customer.phone = phone

        db.session.commit()
        flash('Print job added successfully!', 'success')
        return redirect(url_for('jobs.list_jobs'))

    return render_template('jobs/add.html', today=date.today())


@jobs_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_job(id):
    job = PrintJob.query.get_or_404(id)
    if request.method == 'POST':
        old_amount = job.total_amount
        old_status = job.payment_status

        job.customer_name = request.form['customer_name']
        job.phone = request.form.get('phone', '')
        job.service_type = request.form['service_type']
        job.pages = int(request.form['pages'])
        job.copies = int(request.form.get('copies', 1))
        job.price_per_page = float(request.form['price_per_page'])
        job.total_amount = job.pages * job.copies * job.price_per_page
        job.payment_status = request.form['payment_status']
        job.notes = request.form.get('notes', '')

        customer = Customer.query.filter_by(name=job.customer_name).first()
        if customer:
            if old_status == 'Paid':
                customer.total_spent = (customer.total_spent or 0) - old_amount
            else:
                customer.pending_amount = (customer.pending_amount or 0) - old_amount

            if job.payment_status == 'Paid':
                customer.total_spent = (customer.total_spent or 0) + job.total_amount
            else:
                customer.pending_amount = (customer.pending_amount or 0) + job.total_amount

        db.session.commit()
        flash('Print job updated successfully!', 'success')
        return redirect(url_for('jobs.list_jobs'))

    return render_template('jobs/edit.html', job=job)


@jobs_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_job(id):
    job = PrintJob.query.get_or_404(id)

    customer = Customer.query.filter_by(name=job.customer_name).first()
    if customer:
        if job.payment_status == 'Paid':
            customer.total_spent = (customer.total_spent or 0) - job.total_amount
        else:
            customer.pending_amount = (customer.pending_amount or 0) - job.total_amount

    db.session.delete(job)
    db.session.commit()
    flash('Print job deleted!', 'success')
    return redirect(url_for('jobs.list_jobs'))


@jobs_bp.route('/<int:id>')
@login_required
def view_job(id):
    job = PrintJob.query.get_or_404(id)
    return render_template('jobs/detail.html', job=job)
