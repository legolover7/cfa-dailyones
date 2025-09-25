from dotenv import find_dotenv, load_dotenv
ENV_FILE = find_dotenv()
if ENV_FILE:
    load_dotenv(ENV_FILE)

from urllib.parse import quote_plus, urlencode
from os import environ as env
import requests
import json
import time

from authlib.integrations.flask_client import OAuth
from flask import Flask, redirect, render_template, session, url_for, request

from backend.sql import SQLManager, SQLHelper

sql_manager = SQLManager()
sql_helper = SQLHelper()

app = Flask(__name__)
app.secret_key = env.get("APP_SECRET_KEY")
URL = env.get("URL")

oauth = OAuth(app)
oauth.register(
    "auth0",
    client_id=env.get("AUTH0_CLIENT_ID"),
    client_secret=env.get("AUTH0_CLIENT_SECRET"),
    client_kwargs={
        "scope": "openid profile email",
    },
    server_metadata_url=f'https://{env.get("AUTH0_DOMAIN")}/.well-known/openid-configuration'
)

def get_token():
    payload = "{\"client_id\":\"" + env.get("AUTH0_CLIENT_ID") + "\",\"client_secret\":\"" + env.get("AUTH0_CLIENT_SECRET") + "\",\"audience\":\"https://" + env.get("AUTH0_DOMAIN") + "/api/v2/\",\"grant_type\":\"client_credentials\"}" #type: ignore

    headers = { 'content-type': "application/json" }
    response = requests.request("POST", "https://" + env.get("AUTH0_DOMAIN") + "/oauth/token", data=payload, headers=headers) #type: ignore

    return response.json()

def get_current_user_roles():
    user_id = session["user"]["userinfo"]["sub"]
    url = "https://" + env.get("AUTH0_DOMAIN") + "/api/v2/users/" + user_id + "/roles" #type: ignore
    headers = {"Authorization": "Bearer " + get_token()["access_token"]}
    response = requests.get(url, headers=headers) #type: ignore
    return response.json()

@app.route("/")
def login():
    return oauth.auth0.authorize_redirect( # type: ignore
        redirect_uri=url_for("callback", _external=True)
    )

@app.route('/home')
def home():
    return render_template('home.html')

@app.route("/callback", methods=["GET", "POST"])
def callback():
    token = oauth.auth0.authorize_access_token() # type: ignore
    session["user"] = token
    return redirect("/home")

@app.route("/get_user_roles")
def js_get_user_roles():
    return {"roles": get_current_user_roles()}

@app.route("/logout")
def logout():
    session.clear()
    return redirect(
        "https://" + env.get("AUTH0_DOMAIN") #type: ignore
        + "/v2/logout?"
        + urlencode(
            {
                "returnTo": url_for("login", _external=True),
                "client_id": env.get("AUTH0_CLIENT_ID"),
            },
            quote_via=quote_plus,
        )
    )

@app.route("/save_data", methods=["POST"])
def save_data():
    request_data = json.loads(request.get_data().decode())
    success = sql_helper.save_daypart_data(sql_manager, "04071", request_data["date"], request_data["daypart"], request_data["position_data"], request_data["people_data"],
                                           request_data["leader_data"], request_data["director_data"], request_data["safe_data"], request_data["erqa_leader"])
    
    return {"success": success}

@app.route("/get_day_data", methods=["POST"])
def get_day_data():
    request_data = json.loads(request.get_data().decode())
    return sql_helper.get_daypart_data(sql_manager, "04071", request_data["date"])
