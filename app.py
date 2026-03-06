from flask import Flask, render_template, redirect, url_for, request, session, flash
from models import db, Complaint, Petition
from sqlalchemy import func
import math

app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///civic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.secret_key = 'super_secret_passion_it_key_2026'
db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login")
def login():
    return render_template("login.html")

from sqlalchemy import func

@app.route("/dashboard")
def dashboard():
    complaints = Complaint.query.all()

    total = Complaint.query.count()
    pending = Complaint.query.filter_by(status="Pending").count()
    resolved = Complaint.query.filter_by(status="Resolved").count()
    neutral = Complaint.query.filter_by(status="Neutral").count()

    trending = db.session.query(
        Complaint.category,
        func.count(Complaint.category)
    ).group_by(Complaint.category).order_by(
        func.count(Complaint.category).desc()
    ).first()

    trending_issue = trending[0] if trending else "No Data"

    return render_template(
        "dashboard.html",
        complaints=complaints,
        total=total,
        pending=pending,
        resolved=resolved,
        neutral=neutral,   # optional if used in page
        trending_issue=trending_issue,
        chart_pending=pending,
        chart_resolved=resolved,
        chart_neutral=neutral   # 🔥 ADD THIS
    )

@app.route("/add_sample")
def add_sample():
    sample1 = Complaint(
        name="Rahul Sharma",
        email="rahul@gmail.com",
        category="Garbage Issue",
        description="Garbage not collected from street 12"
    )

    sample2 = Complaint(
        name="Sneha Patil",
        email="sneha@gmail.com",
        category="Water Leakage",
        description="Water pipe leakage near bus stop"
    )

    db.session.add(sample1)
    db.session.add(sample2)
    db.session.commit()

    return "Sample data added!"

@app.route("/submit", methods=["GET", "POST"])
def submit():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        category = request.form["category"]
        description = request.form["description"]

        new_complaint = Complaint(
            name=name,
            email=email,
            category=category,
            description=description
        )

        db.session.add(new_complaint)
        db.session.commit()

        return redirect(url_for("dashboard"))

    return render_template("submit.html")

@app.route("/admin", methods=["GET", "POST"])
def admin():
    # 1. Handle Login Attempt (POST)
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Check credentials
        if email == "admin123@gmail.com" and password == "passionIT123":
            session["is_admin"] = True
            flash("Login Successful!", "success")
            # Redirect to GET version of this same route to see the dashboard
            return redirect(url_for('admin'))
        else:
            flash("Invalid credentials. Access Denied.", "danger")
            return redirect(url_for('login'))

    # 2. Handle Page Access (GET)
    # Security check: If they aren't logged in, send them back to login
    if not session.get("is_admin"):
        return redirect(url_for('login'))

    # If authorized, show the admin panel with data from civic.db
    complaints = Complaint.query.all()
    return render_template("admin.html", complaints=complaints)

# Add a logout route to clear the session later
@app.route("/logout")
def logout():
    session.pop("is_admin", None)
    flash("Logged out successfully.", "info")
    return redirect(url_for('login'))
    
@app.route("/update_status/<int:id>/<string:new_status>")
def update_status(id, new_status):
    complaint = Complaint.query.get_or_404(id)
    complaint.status = new_status
    db.session.commit()
    return redirect(url_for("admin"))

@app.route("/delete/<int:id>")
def delete_complaint(id):
    complaint = Complaint.query.get_or_404(id)
    db.session.delete(complaint)
    db.session.commit()
    return redirect(url_for("admin"))

@app.route("/petitions")
def petitions():
    petitions = Petition.query.all()

    # Calculate percentage for each petition
    for p in petitions:
        if p.goal > 0:
            p.percent = round((p.supporters / p.goal) * 100, 0)
        else:
            p.percent = 0

    return render_template("petitions.html", petitions=petitions)

@app.route("/create_petition", methods=["POST"])
def create_petition():
    title = request.form.get("title")
    category = request.form.get("category")
    location = request.form.get("location")
    target_authority = request.form.get("target_authority")
    description = request.form.get("description")
    goal = request.form.get("goal")

    # Convert goal to integer
    try:
        goal = int(goal)
    except:
        goal = 0

    new_petition = Petition(
        title=title,
        category=category,
        location=location,
        target_authority=target_authority,
        description=description,
        goal=goal,
        supporters=0
    )

    db.session.add(new_petition)
    db.session.commit()

    return redirect(url_for("petitions"))

@app.route("/support/<int:petition_id>")
def support_petition(petition_id):
    petition = Petition.query.get_or_404(petition_id)

    petition.supporters += 1
    db.session.commit()

    return redirect(url_for("petitions"))

from sqlalchemy import func

@app.route("/insights")
def insights():
    # 1. Basic Stats
    total = Complaint.query.count()
    pending = Complaint.query.filter_by(status="Pending").count()
    resolved = Complaint.query.filter_by(status="Resolved").count()
    
    # 2. Dynamic Executive Summary
    frustration_rate = round((pending / total * 100)) if total > 0 else 0

    # 3. Dynamic Issue Clustering (Category Distribution)
    cluster_query = db.session.query(
        Complaint.category, 
        func.count(Complaint.category)
    ).group_by(Complaint.category).all()
    
    clusters = [{'name': cat, 'perc': round((count / total * 100))} for cat, count in cluster_query]

    # 4. Dynamic Sentiment Gap
    # Logic: If pending > resolved, public tone is 'Critical'. 
    # Media tone is simulated as 'Positive' unless frustration is > 80%
    public_tone = "Critical" if pending > resolved else "Neutral"
    media_tone = "Positive" if frustration_rate < 80 else "Concerned"
    mismatch = (public_tone == "Critical" and media_tone == "Positive")

    # 5. Predictive Trend Detection (Simulated Growth)
    # Forecast growth based on the ratio of pending issues to total data points
    growth_factor = round((pending / (total if total > 0 else 1)) * 30) 
    
    return render_template("insights.html", 
                           total=total, 
                           frustration_rate=frustration_rate,
                           clusters=clusters,
                           public_tone=public_tone,
                           media_tone=media_tone,
                           mismatch=mismatch,
                           growth=growth_factor)


# added logic for the backend for login 

if __name__ == "__main__":
    app.run(debug=True)