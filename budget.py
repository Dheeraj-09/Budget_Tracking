from flask import Flask, render_template, request, jsonify
import plotly.express as px
import plotly.graph_objects as go
import plotly.utils
import json
from datetime import datetime, timedelta
import calendar

app = Flask(__name__)

# Store data in memory (for demonstration)
expenses = []
goals = []
savings = []

@app.route('/')
def index():
    if expenses:
        # Create expense pie chart with custom colors
        fig_pie = px.pie(
            values=[exp['amount'] for exp in expenses],
            names=[exp['category'] for exp in expenses],
            title='Expenses by Category',
            color_discrete_sequence=px.colors.qualitative.Set3,
            hole=0.4  # Makes it a donut chart
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        fig_pie.update_layout(
            title_font_size=24,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        pie_chart = json.dumps(fig_pie, cls=plotly.utils.PlotlyJSONEncoder)
        
        # Create expense line graph with enhanced styling
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=[exp['date'] for exp in expenses],
            y=[exp['amount'] for exp in expenses],
            mode='lines+markers',
            name='Daily Expenses',
            line=dict(color='#FF9999', width=3),
            marker=dict(size=8, symbol='circle')
        ))
        
        # Add monthly trend line
        monthly_expenses = {}
        for exp in expenses:
            month = exp['date'][:7]  # Get YYYY-MM
            monthly_expenses[month] = monthly_expenses.get(month, 0) + exp['amount']
        
        fig_line.add_trace(go.Scatter(
            x=list(monthly_expenses.keys()),
            y=list(monthly_expenses.values()),
            mode='lines',
            name='Monthly Trend',
            line=dict(color='#99FF99', width=2, dash='dash')
        ))
        
        fig_line.update_layout(
            title='Expense Trends Over Time',
            title_font_size=24,
            xaxis_title='Date',
            yaxis_title='Amount ($)',
            template='plotly_white',
            hovermode='x unified'
        )
        line_chart = json.dumps(fig_line, cls=plotly.utils.PlotlyJSONEncoder)
        
        # Calculate statistics
        total_spent = sum(exp['amount'] for exp in expenses)
        category_totals = {}
        for exp in expenses:
            category_totals[exp['category']] = category_totals.get(exp['category'], 0) + exp['amount']
        highest_category = max(category_totals.items(), key=lambda x: x[1])
        
        # Monthly comparison
        current_month = datetime.now().strftime('%Y-%m')
        last_month = (datetime.now() - timedelta(days=30)).strftime('%Y-%m')
        current_month_total = sum(exp['amount'] for exp in expenses if exp['date'].startswith(current_month))
        last_month_total = sum(exp['amount'] for exp in expenses if exp['date'].startswith(last_month))
        
        stats = {
            'total_spent': total_spent,
            'highest_category': highest_category,
            'current_month': current_month_total,
            'last_month': last_month_total,
            'month_change': ((current_month_total - last_month_total) / last_month_total * 100) if last_month_total else 0
        }
    else:
        pie_chart = None
        line_chart = None
        stats = None
    
    return render_template('index.html', 
                         expenses=expenses, 
                         goals=goals,
                         savings=savings,
                         pie_chart=pie_chart,
                         line_chart=line_chart,
                         stats=stats)

@app.route('/add_expense', methods=['POST'])
def add_expense():
    amount = float(request.form['amount'])
    category = request.form['category']
    date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))
    note = request.form.get('note', '')
    
    expenses.append({
        'amount': amount,
        'category': category,
        'date': date,
        'note': note
    })
    
    # Check goals and trigger notifications
    notifications = []
    for goal in goals:
        if goal['category'] == category:
            category_sum = sum(exp['amount'] for exp in expenses 
                             if exp['category'] == category)
            if category_sum >= goal['amount']:
                notifications.append(
                    f'Warning: You have exceeded your {category} budget of ${goal["amount"]}!'
                )
            elif category_sum >= goal['amount'] * 0.8:
                notifications.append(
                    f'Alert: You have used 80% of your {category} budget!'
                )
    
    return jsonify({
        'success': True,
        'notifications': notifications
    })

@app.route('/add_goal', methods=['POST'])
def add_goal():
    amount = float(request.form['amount'])
    category = request.form['category']
    period = request.form.get('period', 'monthly')
    
    goals.append({
        'amount': amount,
        'category': category,
        'period': period
    })
    
    return jsonify({'success': True})

@app.route('/add_saving', methods=['POST'])
def add_saving():
    amount = float(request.form['amount'])
    target = float(request.form['target'])
    description = request.form['description']
    
    savings.append({
        'amount': amount,
        'target': target,
        'description': description,
        'date': datetime.now().strftime('%Y-%m-%d')
    })
    
    return jsonify({'success': True})

@app.route('/get_report')
def get_report():
    if not expenses:
        return jsonify({'error': 'No expenses found'})
        
    # Generate comprehensive report
    total_expenses = sum(exp['amount'] for exp in expenses)
    category_breakdown = {}
    for exp in expenses:
        category_breakdown[exp['category']] = category_breakdown.get(exp['category'], 0) + exp['amount']
    
    # Monthly trends
    monthly_trends = {}
    for exp in expenses:
        month = exp['date'][:7]
        monthly_trends[month] = monthly_trends.get(month, 0) + exp['amount']
    
    return jsonify({
        'total_expenses': total_expenses,
        'category_breakdown': category_breakdown,
        'monthly_trends': monthly_trends,
        'goals_status': [
            {
                'category': goal['category'],
                'target': goal['amount'],
                'current': sum(exp['amount'] for exp in expenses if exp['category'] == goal['category']),
                'remaining': goal['amount'] - sum(exp['amount'] for exp in expenses if exp['category'] == goal['category'])
            }
            for goal in goals
        ],
        'savings_progress': [
            {
                'description': saving['description'],
                'progress': (saving['amount'] / saving['target']) * 100
            }
            for saving in savings
        ]
    })

if __name__ == '__main__':
    app.run(debug=True) 