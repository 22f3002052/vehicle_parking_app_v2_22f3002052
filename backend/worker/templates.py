from jinja2 import Template

def create_html_report(user, reservations, total_spent, most_used_lot):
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
            <h2>Vehicle Parking App Monthly Activity Report</h2>
        </div>
        <div class="content">
            <p>Dear {{ user.name }},</p>
            <p>Here is your activity report for the last month.</p>
            
            <p><strong>Total Spent:</strong> ₹{{ total_spent }}</p>
            <p><strong>Most Used Lot:</strong> {{ most_used_lot }}</p>
    
            <h3>Booking Summary</h3>
            <table>
                <tr>
                    <th>ID</th>
                    <th>Date</th>
                    <th>Lot</th>
                    <th>Cost</th>
                </tr>
                {% for res in reservations %}
                <tr>
                    <td>{{ res.id }}</td>
                    <td>{{ res.parking_start.strftime('%Y-%m-%d') }}</td>
                    <td>{{ res.parking_spot.parking_lot.name if res.parking_spot and res.parking_spot.parking_lot else 'N/A' }}</td>
                    <td>₹{{ res.total_cost }}</td>
                </tr>
                {% endfor %}
            </table>
        </div>
        <div class="footer">
            <p>Thank you for using Vehicle Parking App.</p>
        </div>
    </div>
</body>
</html>
"""
    return Template(template).render(user=user, reservations=reservations, total_spent=total_spent, most_used_lot=most_used_lot)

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
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>Vehicle Parking App Reminder</h2>
        </div>
        <div class="content">
            <p>Dear {{ user.name }},</p>
            <p>You have not visited our Parking today. Please visit us soon if you need a spot!</p>
        </div>
        <div class="footer">
            <p>Thank you for using Vehicle Parking App.</p>
        </div>
    </div>
</body>
</html>
"""
    return Template(template).render(user=user)
