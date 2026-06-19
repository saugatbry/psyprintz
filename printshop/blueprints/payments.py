from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from printshop.models import db, PrintJob, Customer

payments_bp = Blueprint('payments', __name__, url_prefix='/payments')


@payments_bp.route('/')
@login_required
def list_payments():
    search = request.args.get('search', '')
    query = PrintJob.query.filter(PrintJob.payment_status == 'Pending')

    if search:
        query = query.filter(PrintJob.customer_name.ilike(f'%{search}%'))

    payments = query.order_by(PrintJob.created_at.desc()).all()
    return render_template('payments/list.html', payments=payments, search=search)


@payments_bp.route('/mark-paid/<int:id>', methods=['POST'])
@login_required
def mark_paid(id):
    job = PrintJob.query.get_or_404(id)
    job.payment_status = 'Paid'

    customer = Customer.query.filter_by(name=job.customer_name).first()
    if customer:
        customer.pending_amount = (customer.pending_amount or 0) - job.total_amount
        customer.total_spent = (customer.total_spent or 0) + job.total_amount

    db.session.commit()
    flash(f'Payment of ${job.total_amount:.2f} from {job.customer_name} marked as paid!', 'success')
    return redirect(url_for('payments.list_payments'))


@payments_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_payment(id):
    job = PrintJob.query.get_or_404(id)
    if request.method == 'POST':
        old_amount = job.total_amount

        customer = Customer.query.filter_by(name=job.customer_name).first()
        if customer:
            customer.pending_amount = (customer.pending_amount or 0) - old_amount

        job.total_amount = float(request.form['total_amount'])
        job.notes = request.form.get('notes', '')

        if customer:
            customer.pending_amount = (customer.pending_amount or 0) + job.total_amount

        db.session.commit()
        flash('Payment updated!', 'success')
        return redirect(url_for('payments.list_payments'))

    return render_template('payments/edit.html', payment=job)


@payments_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_payment(id):
    job = PrintJob.query.get_or_404(id)

    customer = Customer.query.filter_by(name=job.customer_name).first()
    if customer:
        customer.pending_amount = (customer.pending_amount or 0) - job.total_amount

    db.session.delete(job)
    db.session.commit()
    flash('Pending payment record deleted!', 'success')
    return redirect(url_for('payments.list_payments'))
