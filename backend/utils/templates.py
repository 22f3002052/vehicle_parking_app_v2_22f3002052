import os
from jinja2 import Template
from datetime import datetime


def create_html_report(user, orders, total_expenditure, most_used_lot):
    template = """

<!DOCTYPE html>
<html>
<head>
    <title>Monthly Activity Report</title>
    <style type="text/css">
        body { font-family: Arial, sans-serif; }
        .container { width: 100%; max-width: 600px; margin: auto; }
        .header { background-color: #af9d4c; padding: 10px; text-align: center; color: white; }
        .content { background-color: #ffffff; padding: 20px; }
        .footer { background-color: #535353; padding: 10px; text-align: center; color: white; }
        table { width: 100%; border-collapse: collapse; }
        th, td { border: 1px solid #dddddd; text-align: left; padding: 8px; }
        th { background-color: #af9d4c; color: white; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">


            <img src="https://raw.githubusercontent.com/shivam91264/mpg/refs/heads/main/logo.png" alt="vParking Logo" style="max-width: 100px;"/>
            <h2>Vehicle Parking App Monthly Activity Report</h2>
        </div>
        <div class="content">
            <p>Dear {{ user.name | upper  }},</p>
            <p>Here is your activity report for the month.</p>
            
            <p><strong>Most Used Lot:</strong> {{ most_used_lot }}</p>
    
            <h3>Order Summary</h3>
            <table>
                <tr>
                    <th>Order ID</th>
                    <th>Date</th>
                    <th>Lot</th>
                    <th>Total</th>
                </tr>
                {% for order in orders %}
                <tr>
                    <td>{{ order.id }}</td>
                    <td>{{ order.parking_start.strftime('%Y-%m-%d') }}</td>
                    <td>{{ order.parking_spot.parking_lot.name if order.parking_spot and order.parking_spot.parking_lot else 'N/A' }}</td>
                    <td>₹{{ order.total_cost }}</td>
                </tr>
                {% endfor %}
            </table>
    
            <p><strong>Total:</strong> ₹{{ total_expenditure }}</p>
        </div>
        <div class="footer">
            <p>Thank you for vist at Vehicle Parking App.</p>
        </div>
    </div>

</body>
</html>
"""


    html_report = Template(template).render(user=user, orders=orders, total_expenditure=total_expenditure, most_used_lot=most_used_lot)
    
    return html_report

def create_html_reminder(user):
    template = """

<!DOCTYPE html>
<html>
<head>
    <title>Reminder</title>
    <style type="text/css">
        body { font-family: Arial, sans-serif; }
        .container { width: 100%; max-width: 600px; margin: auto; }
        .header { background-color: #0A2D4D; padding: 10px; text-align: center; color: white; }
        .content { background-color: #f2f2f2; padding: 20px; }
        .footer { background-color: #333333; padding: 10px; text-align: center; color: white; }
        table { width: 100%; border-collapse: collapse; }
        th, td { border: 1px solid #dddddd; text-align: left; padding: 8px; }
        th { background-color: #0A2D4D; color: white; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="https://raw.githubusercontent.com/shivam91264/mpg/refs/heads/main/logo.png" alt="vParking Logo" style="max-width: 100px;"/>
            <h2>Vehicle Parking App Reminder</h2>
        </div>
        <div class="content">
            <p>Dear {{ user.full_name | upper  }},</p>
            <p>You have not visited our Parking today. Please visit us soon.</p>
        </div>
        <div class="footer">
            <p>Thank you for vist at our Vehicle Parking App.</p>
        </div>
    </div>
</body>
</html>
"""

    html_reminder = Template(template).render(user=user)
    
    return html_reminder
