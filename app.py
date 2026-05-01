from flask import Flask,render_template,url_for,redirect,flash,session
from flask_wtf import FlaskForm
from wtforms import StringField,RadioField,IntegerField,HiddenField,SubmitField
from wtforms.validators import DataRequired,Length,Email,NumberRange
from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from secrets import token_hex
from dotenv import load_dotenv
from datetime import datetime
import os



# creation or loading of the secret key for flask

load_dotenv(".env")

secret_key=os.getenv("SECRET_KEY")
if not secret_key:
    secret_key=token_hex(68)
    with open(".env","a") as f:
        f.write(f"SECRET_KEY={secret_key}\n")

# getting of the database path

basedir=os.path.abspath(os.path.dirname(__file__))

# configuration of the application

app=Flask(__name__)
app.config["SECRET_KEY"]=secret_key
app.config["SQLALCHEMY_DATABASE_URI"]=f"sqlite:///"+os.path.join(basedir,"database.sqlite")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"]=False

# configuration of the database

database=SQLAlchemy(app)

class UserData(database.Model):
    __tablename__="User-Data"
    id=database.Column(database.Integer,primary_key=True)
    name=database.Column(database.String(64),nullable=False,unique=True)
    age=database.Column(database.Integer,nullable=False)
    email=database.Column(database.String(64),nullable=False,unique=True)
    date=database.Column(database.DateTime,default=datetime.now(),nullable=False)
    # I did it because i don't know yet , how to do the serialization in python
    answer1=database.Column(database.String(5),nullable=False)
    answer2=database.Column(database.String(5),nullable=False)
    answer3=database.Column(database.String(5),nullable=False)
    answer4=database.Column(database.String(5),nullable=False)
    answer5=database.Column(database.String(5),nullable=False)

    def __repr__(self):
        return f"<User-Data : {name} >"

# configuration of the formulaire

class User(FlaskForm):
    # this is a trap for a bot
    trap=HiddenField()
    name=StringField(label="Veuillez entrer votre nom : ",validators=[DataRequired(),Length(min=3,max=50)],render_kw={"class":"entry"})
    age=IntegerField(label="veillez entrer votre age : ",validators=[DataRequired(),NumberRange(min=0,max=100)],render_kw={"class":"entry"})
    email=StringField(label="Veuillez entrer votre adresse email : ",validators=[DataRequired(),Email()],render_kw={"class":"entry"})
    submit=SubmitField(label="Soumettre",render_kw={"class":"button"})
    question1=RadioField(label="Faites vous un metier dans lequel l'utilisation de l'electricite est indispensable ?",choices=['yes',"no"],validators=[DataRequired()],render_kw={"class":"radio"})
    question2=RadioField(label="Pensez-vous que ce soit possible pour l'etat camerounais de satisfaire la demande electrique des camerounais ? ",choices=['yes',"no"],validators=[DataRequired()],render_kw={"class":"radio"})
    question3=RadioField(label="Pensez-vous que l'energie solaire soit une altenative satisfaisante ?'",choices=['yes',"no"],validators=[DataRequired()],render_kw={"class":"radio"})
    question4=RadioField(label="Pensez-vous qu'une aide exterieure soit necessaire ?'",choices=['yes',"no"],validators=[DataRequired()],render_kw={"class":"radio"})
    question5=RadioField(label="Pensez-vous que meme apres la nationalisation de la societe ENEO , l'etat camerounais dois encore injecter des liquidites dans un projet de reamenagement des infrastructures ?",choices=['yes',"no"],validators=[DataRequired()],render_kw={"class":"radio"})

# configuration of the limiter

# limiter=Limiter(key_func=get_remote_address,app=app,default_limits=["25 per day","3 per hour"],storage_uri="redis://localhost:6379")

@app.route("/",methods=["POST","GET"])
def home():
    form=User()
    if form.validate_on_submit():
        if form.age.data <18 or form.age.data >80 or form.trap.data:
            flash("Le formulaire n'est pas correct !!'")
            return redirect(url_for("home"))
        else:
            name=UserData.query.filter_by(name=form.name.data).first()
            if name:
                flash("The name entered already exist !!")
                return redirect(url_for("home"))
            database.session.add(UserData(name=form.name.data,age=form.age.data,email=form.email.data,answer1=form.question1.data,answer2=form.question2.data,answer3=form.question3.data,answer4=form.question4.data,answer5=form.question5.data))
            database.session.commit()
            session['NAME']=form.name.data
            return redirect(url_for("home"))
    return render_template("home.html",form=form,name=session.get("NAME"))

if __name__=="__main__":
    with app.app_context():
        database.create_all()
    app.run(debug=True,port=int(os.environ.get("PORT",5000)))
