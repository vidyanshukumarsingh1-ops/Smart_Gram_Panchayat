import os
from datetime import datetime, date
from functools import wraps
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()
app = Flask(__name__)
database_url = os.getenv("DATABASE_URL")

if database_url and database_url.startswith("mysql://"):
    database_url = database_url.replace(
        "mysql://",
        "mysql+pymysql://",
        1
    )

app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret-change-me"),
    SQLALCHEMY_DATABASE_URI=database_url or
    "mysql+pymysql://root:password@localhost/smart_gram_panchayat?charset=utf8mb4",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    MAX_CONTENT_LENGTH=5*1024*1024
)
#app.config.update(SECRET_KEY=os.getenv("SECRET_KEY","dev-secret-change-me"),
# SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL","mysql+pymysql://root:password@localhost/smart_gram_panchayat?charset=utf8mb4"),
# SQLALCHEMY_TRACK_MODIFICATIONS=False, MAX_CONTENT_LENGTH=5*1024*1024)
db=SQLAlchemy(app); lm=LoginManager(app); lm.login_view="login"

class Ward(db.Model):
 id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(80),unique=True,nullable=False); description=db.Column(db.String(255))
class User(UserMixin,db.Model):
 id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(120),nullable=False); email=db.Column(db.String(160),unique=True,nullable=False)
 mobile=db.Column(db.String(20)); password_hash=db.Column(db.String(255),nullable=False); role=db.Column(db.String(20),default="citizen")
 ward_id=db.Column(db.Integer,db.ForeignKey("ward.id")); ward=db.relationship("Ward")
 def set_password(self,p): self.password_hash=generate_password_hash(p)
 def check_password(self,p): return check_password_hash(self.password_hash,p)
class Complaint(db.Model):
 id=db.Column(db.Integer,primary_key=True); title=db.Column(db.String(160),nullable=False); category=db.Column(db.String(60),nullable=False)
 description=db.Column(db.Text,nullable=False); location=db.Column(db.String(255),nullable=False); photo_url=db.Column(db.String(500))
 status=db.Column(db.String(30),default="Submitted"); admin_note=db.Column(db.Text); citizen_id=db.Column(db.Integer,db.ForeignKey("user.id"))
 ward_id=db.Column(db.Integer,db.ForeignKey("ward.id")); citizen=db.relationship("User"); ward=db.relationship("Ward")
 created_at=db.Column(db.DateTime,default=datetime.utcnow)
class Facility(db.Model):
 id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(150),nullable=False); facility_type=db.Column(db.String(60))
 address=db.Column(db.String(255)); contact=db.Column(db.String(30)); condition=db.Column(db.String(40),default="Operational"); details=db.Column(db.Text)
class Project(db.Model):
 id=db.Column(db.Integer,primary_key=True); title=db.Column(db.String(180),nullable=False); description=db.Column(db.Text)
 ward_id=db.Column(db.Integer,db.ForeignKey("ward.id")); ward=db.relationship("Ward"); budget=db.Column(db.Float,default=0); spent=db.Column(db.Float,default=0); status=db.Column(db.String(40),default="Planned")
class Scheme(db.Model):
 id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(180),nullable=False); department=db.Column(db.String(120)); eligibility=db.Column(db.Text); documents=db.Column(db.Text); official_url=db.Column(db.String(500))
class Notice(db.Model):
 id=db.Column(db.Integer,primary_key=True); title=db.Column(db.String(180),nullable=False); body=db.Column(db.Text,nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow)
class Meeting(db.Model):
 id=db.Column(db.Integer,primary_key=True); title=db.Column(db.String(180),nullable=False); meeting_date=db.Column(db.Date,nullable=False); agenda=db.Column(db.Text); minutes=db.Column(db.Text)
class Survey(db.Model):
 id=db.Column(db.Integer,primary_key=True); household_code=db.Column(db.String(80),nullable=False); ward_id=db.Column(db.Integer,db.ForeignKey("ward.id"))
 family_members=db.Column(db.Integer,default=1); water_available=db.Column(db.Boolean,default=False); toilet_available=db.Column(db.Boolean,default=False); electricity_available=db.Column(db.Boolean,default=False); notes=db.Column(db.Text)
class Budget(db.Model):
 id=db.Column(db.Integer,primary_key=True); title=db.Column(db.String(180),nullable=False); amount=db.Column(db.Float,nullable=False); record_type=db.Column(db.String(30)); reference=db.Column(db.String(160)); record_date=db.Column(db.Date,default=date.today)

@lm.user_loader
def load_user(uid): return db.session.get(User,int(uid))
def admin(f):
 @wraps(f)
 @login_required
 def w(*a,**k):
  if current_user.role!="admin": abort(403)
  return f(*a,**k)
 return w

@app.route("/")
def home():
 return render_template("home.html", stats=[Complaint.query.count(),Complaint.query.filter_by(status="Resolved").count(),Project.query.count(),Facility.query.count()],
 notices=Notice.query.order_by(Notice.created_at.desc()).limit(4).all())
@app.route("/register",methods=["GET","POST"])
def register():
 wards=Ward.query.all()
 if request.method=="POST":
  name=request.form["name"].strip(); email=request.form["email"].strip().lower(); pw=request.form["password"]
  if len(pw)<8 or User.query.filter_by(email=email).first(): flash("Password minimum 8 characters ho aur email unique ho.","danger")
  else:
   u=User(name=name,email=email,mobile=request.form.get("mobile"),ward_id=request.form.get("ward_id") or None); u.set_password(pw); db.session.add(u); db.session.commit(); login_user(u); return redirect(url_for("dashboard"))
 return render_template("auth.html",mode="register",wards=wards)
@app.route("/login",methods=["GET","POST"])
def login():
 if request.method=="POST":
  u=User.query.filter_by(email=request.form["email"].lower()).first()
  if u and u.check_password(request.form["password"]): login_user(u); return redirect(url_for("dashboard"))
  flash("Email ya password galat hai.","danger")
 return render_template("auth.html",mode="login",wards=[])
@app.route("/logout")
@login_required
def logout(): logout_user(); return redirect(url_for("home"))
@app.route("/dashboard")
@login_required
def dashboard():
 q=Complaint.query if current_user.role=="admin" else Complaint.query.filter_by(citizen_id=current_user.id)
 return render_template("dashboard.html",rows=q.order_by(Complaint.created_at.desc()).all()[:12])
@app.route("/complaints")
@login_required
def complaints():
 q=Complaint.query if current_user.role=="admin" else Complaint.query.filter_by(citizen_id=current_user.id)
 return render_template("complaints.html",rows=q.order_by(Complaint.created_at.desc()).all())
@app.route("/complaints/new",methods=["GET","POST"])
@login_required
def new_complaint():
 wards=Ward.query.all()
 if request.method=="POST":
  c=Complaint(title=request.form["title"],category=request.form["category"],description=request.form["description"],location=request.form["location"],photo_url=request.form.get("photo_url"),ward_id=request.form.get("ward_id") or None,citizen_id=current_user.id)
  db.session.add(c); db.session.commit(); flash(f"Complaint submitted. Tracking ID SG-{c.id:05d}","success"); return redirect(url_for("complaints"))
 return render_template("complaint_form.html",wards=wards)
@app.route("/complaints/<int:id>/status",methods=["POST"])
@admin
def status(id):
 c=db.get_or_404(Complaint,id); c.status=request.form["status"]; c.admin_note=request.form.get("admin_note"); db.session.commit(); flash("Status updated.","success"); return redirect(url_for("complaints"))
@app.route("/<kind>")
def directory(kind):
 models={"facilities":(Facility,"Facilities"),"projects":(Project,"Development Projects"),"schemes":(Scheme,"Government Schemes"),"notices":(Notice,"Announcements"),"meetings":(Meeting,"Gram Sabha Meetings")}
 if kind not in models: abort(404)
 model,title=models[kind]; return render_template("directory.html",rows=model.query.order_by(model.id.desc()).all(),kind=kind,title=title)
@app.route("/admin")
@admin
def admin_home(): return render_template("admin.html",counts=[User.query.count(),Complaint.query.count(),Project.query.count(),Facility.query.count()])
@app.route("/admin/wards",methods=["GET","POST"])
@admin
def wards():
 if request.method=="POST":
  db.session.add(Ward(name=request.form["name"],description=request.form.get("description"))); db.session.commit(); flash("Ward saved.","success"); return redirect(url_for("wards"))
 return render_template("wards.html",rows=Ward.query.all())
@app.route("/admin/add/<kind>",methods=["GET","POST"])
@admin
def add(kind):
 config={
 "facility":(Facility,"Add Facility",["name","facility_type","address","contact","condition","details"]),
 "project":(Project,"Add Project",["title","description","ward_id","budget","spent","status"]),
 "scheme":(Scheme,"Add Scheme",["name","department","eligibility","documents","official_url"]),
 "notice":(Notice,"Publish Notice",["title","body"]),
 "meeting":(Meeting,"Add Meeting",["title","meeting_date","agenda","minutes"]),
 "survey":(Survey,"Add Survey",["household_code","ward_id","family_members","water_available","toilet_available","electricity_available","notes"]),
 "budget":(Budget,"Add Budget Record",["title","amount","record_type","reference","record_date"])}
 if kind not in config: abort(404)
 model,title,fields=config[kind]
 if request.method=="POST":
  d={}
  for f in fields:
   v=request.form.get(f)
   if f=="ward_id": v=int(v) if v else None
   if f in ("budget","spent","amount"): v=float(v or 0)
   if f=="family_members": v=int(v or 1)
   if f in ("water_available","toilet_available","electricity_available"): v=f in request.form
   if f in ("meeting_date","record_date"): v=datetime.strptime(v,"%Y-%m-%d").date() if v else date.today()
   d[f]=v
  db.session.add(model(**d)); db.session.commit(); flash("Record saved.","success"); return redirect(url_for("admin_home"))
 return render_template("add.html",title=title,fields=fields,wards=Ward.query.all())
@app.route("/admin/users")
@admin
def users(): return render_template("users.html",rows=User.query.all())
@app.route("/admin/users/<int:id>",methods=["POST"])
@admin
def role(id):
 u=db.get_or_404(User,id); r=request.form["role"]
 if r in ("citizen","worker","admin") and u.id!=current_user.id: u.role=r; db.session.commit()
 return redirect(url_for("users"))
@app.route("/admin/budget")
@admin
def budget(): return render_template("budget.html",rows=Budget.query.order_by(Budget.id.desc()).all())
@app.route("/map")
def map_page(): return render_template("map.html")
@app.errorhandler(403)
def forbidden(e): return render_template("error.html",code=403,msg="You do not have permission."),403
@app.errorhandler(404)
def missing(e): return render_template("error.html",code=404,msg="Page not found."),404

def seed():
 if Ward.query.count()==0:
  db.session.add_all([Ward(name=f"Ward {i}") for i in range(1,6)]); db.session.commit()
 if not User.query.filter_by(email="admin@panchayat.local").first():
  u=User(name="Panchayat Admin",email="admin@panchayat.local",role="admin"); u.set_password("Admin@12345"); db.session.add(u)
 if Notice.query.count()==0: db.session.add(Notice(title="Welcome to GramConnect",body="Demo announcement. Replace with verified Panchayat information."))
 if Scheme.query.count()==0: db.session.add(Scheme(name="PM-KISAN information",department="Government of India",eligibility="Check current eligibility on the official portal.",documents="Refer to official portal.",official_url="https://pmkisan.gov.in/"))
 if Facility.query.count()==0: db.session.add(Facility(name="Sample Primary Health Centre",facility_type="Health",address="Replace with verified address",condition="Demo record"))
 db.session.commit()
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed()

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000)),
        debug=False
    )