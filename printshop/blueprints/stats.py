from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from printshop.models import db, PrintStats
from sqlalchemy import func

stats_bp = Blueprint('stats', __name__, url_prefix='/stats')


@stats_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        stats_date = request.form.get('date', date.today())
        if isinstance(stats_date, str):
            stats_date = datetime.strptime(stats_date, '%Y-%m-%d').date()

        bw = int(request.form.get('bw_pages', 0))
        color = int(request.form.get('color_pages', 0))
        total = bw + color

        existing = PrintStats.query.filter_by(date=stats_date).first()
        if existing:
            existing.bw_pages = bw
            existing.color_pages = color
            existing.total_pages = total
            flash('Print stats updated!', 'success')
        else:
            stats = PrintStats(
                date=stats_date,
                bw_pages=bw,
                color_pages=color,
                total_pages=total
            )
            db.session.add(stats)
            flash('Print stats saved!', 'success')

        db.session.commit()
        return redirect(url_for('stats.index'))

    today = date.today()
    month_start = today.replace(day=1)

    today_stats = PrintStats.query.filter_by(date=today).first()
    month_total = db.session.query(func.sum(PrintStats.total_pages)).filter(
        PrintStats.date >= month_start
    ).scalar() or 0

    all_stats = PrintStats.query.order_by(PrintStats.date.desc()).all()

    return render_template(
        'stats/index.html',
        today_stats=today_stats,
        month_total=int(month_total),
        all_stats=all_stats,
        today=today
    )
