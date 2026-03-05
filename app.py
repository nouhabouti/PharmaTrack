from flask import Flask, render_template_string, request, redirect, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "secret123-dev")

import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///pharma.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ================= MODEL =================
class Medicine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dci = db.Column(db.String(100), nullable=False)
    commercial = db.Column(db.String(100), nullable=False)
    lot = db.Column(db.String(50), nullable=False)
    service = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, default=0)
    date_production = db.Column(db.Date, nullable=True)
    date_expiration = db.Column(db.Date, nullable=True)

with app.app_context():
    db.create_all()

# ================= HTML =================
HTML = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PharmaTrack</title>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;600;700&display=swap" rel="stylesheet">
<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --g900: #064e3b; --g800: #065f46; --g700: #047857;
  --g600: #059669; --g500: #10b981; --g400: #34d399;
  --g300: #6ee7b7; --g100: #d1fae5; --g50:  #ecfdf5;
  --white: #ffffff;
  --gray50: #f9fafb; --gray100: #f3f4f6; --gray200: #e5e7eb;
  --gray300: #d1d5db; --gray400: #9ca3af; --gray500: #6b7280;
  --gray600: #4b5563; --gray700: #374151; --gray800: #1f2937; --gray900: #111827;
  --red400: #f87171; --red100: rgba(239,68,68,0.1); --red300: rgba(239,68,68,0.3);
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.04);
  --shadow-md: 0 4px 16px rgba(0,0,0,0.08), 0 2px 6px rgba(0,0,0,0.04);
  --shadow-lg: 0 12px 40px rgba(0,0,0,0.1), 0 4px 12px rgba(0,0,0,0.06);
  --radius: 12px; --radius-lg: 18px;
}

body { font-family: 'DM Sans', sans-serif; margin: 0; background: var(--gray50); color: var(--gray800); overflow-x: hidden; }

/* ===================== LOGIN ===================== */
.login-body {
  background: var(--g50); min-height: 100vh;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 36px; overflow: hidden; position: relative;
}
.login-body::before {
  content: ''; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background:
    radial-gradient(ellipse 60% 50% at 15% 20%, rgba(16,185,129,0.12) 0%, transparent 70%),
    radial-gradient(ellipse 50% 60% at 85% 75%, rgba(4,120,87,0.08) 0%, transparent 70%),
    radial-gradient(ellipse 80% 80% at 50% 50%, #f0fdf4 0%, #ecfdf5 100%);
}
.top-logo { z-index:1; display:flex; align-items:center; gap:12px; animation:fadeDown 0.7s ease both; }
.logo-icon { width:52px; height:52px; background:linear-gradient(135deg,var(--g600),var(--g400)); border-radius:14px; display:flex; align-items:center; justify-content:center; font-size:26px; box-shadow:0 4px 24px rgba(16,185,129,0.35); }
.logo-text { font-family:'Space Grotesk',sans-serif; font-size:28px; font-weight:700; color:var(--g900); letter-spacing:-0.5px; }
.login-card { z-index:1; display:flex; width:min(960px,94vw); border-radius:20px; overflow:hidden; border:1px solid var(--g100); box-shadow:0 24px 80px rgba(0,0,0,0.1),0 0 0 1px rgba(16,185,129,0.15); animation:fadeUp 0.7s 0.15s ease both; }
.card-left { flex:1; position:relative; min-height:480px; background:linear-gradient(160deg,var(--g900) 0%,#081510 100%); overflow:hidden; display:flex; flex-direction:column; justify-content:flex-end; padding:36px; }
.card-left-bg { position:absolute; inset:0; background:url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%2310b981' fill-opacity='0.04'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E"); opacity:0.6; }
.alert-badge { display:inline-flex; align-items:center; gap:6px; background:rgba(16,185,129,0.15); border:1px solid rgba(16,185,129,0.3); color:var(--g400); font-size:11px; font-weight:600; letter-spacing:1.2px; text-transform:uppercase; padding:5px 12px; border-radius:20px; margin-bottom:18px; width:fit-content; }
.alert-dot { width:6px; height:6px; background:var(--g400); border-radius:50%; animation:pulse 2s infinite; display:inline-block; }
.card-left h2 { font-family:'Space Grotesk',sans-serif; font-size:32px; font-weight:700; color:#fff; line-height:1.2; margin-bottom:14px; }
.card-left p { font-size:15px; color:#a7c4b5; line-height:1.6; margin-bottom:10px; max-width:320px; }
.pill { position:absolute; border-radius:50%; opacity:0.12; background:var(--g500); }
.pill-1 { width:180px; height:180px; top:-40px; right:-40px; }
.pill-2 { width:100px; height:100px; top:120px; right:80px; opacity:0.07; }
.pill-3 { width:60px; height:60px; bottom:120px; right:30px; opacity:0.09; }
.card-right { flex:1; background:#fff; padding:48px 44px; display:flex; flex-direction:column; justify-content:center; }
.card-right h3 { font-family:'Space Grotesk',sans-serif; font-size:26px; font-weight:700; color:var(--g900); margin-bottom:8px; }
.card-right .subtitle { font-size:14px; color:#4a7a64; margin-bottom:32px; line-height:1.5; }
.field { margin-bottom:20px; }
.field label { display:flex; align-items:center; gap:7px; font-size:13px; font-weight:600; color:#4a7a64; margin-bottom:8px; }
.field input { width:100%; background:var(--g50); border:1px solid var(--g100); border-radius:10px; padding:13px 16px; font-size:15px; color:var(--g900); font-family:'DM Sans',sans-serif; outline:none; transition:border 0.2s,box-shadow 0.2s; }
.field input::placeholder { color:#86bfa3; }
.field input:focus { border-color:var(--g600); box-shadow:0 0 0 3px rgba(16,185,129,0.12); }
.password-wrap { position:relative; }
.password-wrap input { padding-right:46px; }
.toggle-pw { position:absolute; right:14px; top:50%; transform:translateY(-50%); background:none; border:none; cursor:pointer; color:#4a7a64; padding:0; display:flex; align-items:center; }
.btn-login { width:100%; padding:14px; background:linear-gradient(90deg,var(--g700),var(--g500)); border:none; border-radius:11px; color:#fff; font-size:16px; font-weight:600; font-family:'DM Sans',sans-serif; cursor:pointer; display:flex; align-items:center; justify-content:center; gap:10px; transition:opacity 0.2s,transform 0.15s,box-shadow 0.2s; box-shadow:0 4px 24px rgba(16,185,129,0.25); margin-top:8px; }
.btn-login:hover { opacity:0.92; transform:translateY(-1px); box-shadow:0 8px 32px rgba(16,185,129,0.35); }
.error-msg { background:var(--red100); border:1px solid var(--red300); color:var(--red400); border-radius:8px; padding:10px 14px; font-size:13px; margin-bottom:18px; }

/* ===================== HOME ===================== */
.home-body { min-height:100vh; background:var(--gray50); display:flex; flex-direction:column; }
.home-navbar { background:#fff; border-bottom:1px solid var(--gray200); padding:0 40px; height:68px; display:flex; align-items:center; justify-content:space-between; box-shadow:var(--shadow-sm); position:sticky; top:0; z-index:100; }
.nav-logo { display:flex; align-items:center; gap:10px; }
.nav-logo-icon { width:38px; height:38px; background:linear-gradient(135deg,var(--g600),var(--g400)); border-radius:10px; display:flex; align-items:center; justify-content:center; font-size:18px; }
.nav-logo-text { font-family:'Space Grotesk',sans-serif; font-size:20px; font-weight:700; color:var(--g900); }
.nav-btn-logout { display:flex; align-items:center; gap:8px; background:none; border:1px solid var(--gray200); border-radius:8px; padding:8px 16px; font-size:14px; font-weight:500; color:var(--gray600); cursor:pointer; font-family:'DM Sans',sans-serif; transition:all 0.2s; }
.nav-btn-logout:hover { background:var(--gray100); }
.home-hero { background:linear-gradient(135deg,var(--g900) 0%,var(--g700) 100%); padding:64px 40px; text-align:center; position:relative; overflow:hidden; }
.home-hero::before { content:''; position:absolute; inset:0; background:url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%2310b981' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E"); }
.home-hero h1 { font-family:'Space Grotesk',sans-serif; font-size:44px; font-weight:700; color:#fff; margin-bottom:14px; position:relative; letter-spacing:-0.5px; }
.home-hero p { font-size:17px; color:var(--g300); position:relative; max-width:500px; margin:0 auto 36px; line-height:1.6; }
.hero-btn { display:inline-flex; align-items:center; gap:10px; background:#fff; color:var(--g800); border:none; padding:15px 34px; border-radius:12px; font-size:16px; font-weight:600; cursor:pointer; font-family:'DM Sans',sans-serif; transition:all 0.2s; box-shadow:0 4px 20px rgba(0,0,0,0.18); position:relative; }
.hero-btn:hover { transform:translateY(-2px); box-shadow:0 8px 30px rgba(0,0,0,0.22); }
.home-stats { display:grid; grid-template-columns:repeat(3,1fr); gap:20px; padding:36px 40px 0; max-width:1100px; margin:0 auto; width:100%; }
.stat-card { background:#fff; border-radius:var(--radius-lg); padding:28px; border:1px solid var(--gray200); box-shadow:var(--shadow-sm); display:flex; align-items:center; gap:18px; animation:fadeUp 0.5s ease both; transition:box-shadow 0.2s,transform 0.2s; }
.stat-card:hover { box-shadow:var(--shadow-md); transform:translateY(-2px); }
.stat-card:nth-child(2){animation-delay:0.1s;} .stat-card:nth-child(3){animation-delay:0.2s;}
.stat-icon { width:52px; height:52px; border-radius:14px; display:flex; align-items:center; justify-content:center; font-size:24px; flex-shrink:0; }
.stat-icon.green { background:linear-gradient(135deg,var(--g100),var(--g50)); }
.stat-icon.orange { background:linear-gradient(135deg,rgba(251,146,60,0.15),rgba(251,146,60,0.05)); }
.stat-icon.red { background:linear-gradient(135deg,rgba(239,68,68,0.12),rgba(239,68,68,0.04)); }
.stat-info h3 { font-size:30px; font-weight:700; color:var(--gray900); font-family:'Space Grotesk',sans-serif; line-height:1; margin-bottom:5px; }
.stat-info p { font-size:13px; color:var(--gray400); font-weight:500; }
.home-cards-section { padding:24px 40px 40px; max-width:1100px; margin:0 auto; width:100%; }
.section-title { font-family:'Space Grotesk',sans-serif; font-size:17px; font-weight:700; color:var(--gray800); margin-bottom:14px; }
.action-cards { display:grid; grid-template-columns:repeat(2,1fr); gap:16px; }
.action-card { background:#fff; border:1px solid var(--gray200); border-radius:var(--radius-lg); padding:24px; cursor:pointer; transition:all 0.2s; display:flex; align-items:center; gap:16px; text-decoration:none; }
.action-card:hover { border-color:var(--g400); box-shadow:var(--shadow-md); transform:translateY(-2px); }
.action-card-icon { width:48px; height:48px; border-radius:12px; background:linear-gradient(135deg,var(--g100),var(--g50)); display:flex; align-items:center; justify-content:center; font-size:22px; flex-shrink:0; }
.action-card-text h4 { font-size:15px; font-weight:600; color:var(--gray800); margin-bottom:3px; }
.action-card-text p { font-size:13px; color:var(--gray400); }

/* ===================== STOCK ===================== */
.stock-body { min-height:100vh; background:var(--gray50); display:flex; flex-direction:column; }
.stock-navbar { background:#fff; border-bottom:1px solid var(--gray200); padding:0 32px; height:64px; display:flex; align-items:center; justify-content:space-between; box-shadow:var(--shadow-sm); position:sticky; top:0; z-index:100; }
.stock-navbar .nav-left { display:flex; align-items:center; gap:10px; }
.stock-navbar .snav-icon { width:36px; height:36px; background:linear-gradient(135deg,var(--g600),var(--g400)); border-radius:9px; display:flex; align-items:center; justify-content:center; font-size:16px; }
.stock-navbar .nav-title { font-family:'Space Grotesk',sans-serif; font-size:18px; font-weight:700; color:var(--g900); }
.stock-navbar .nav-right { display:flex; align-items:center; gap:12px; }
.search-box { display:flex; align-items:center; gap:8px; background:var(--gray100); border:1px solid var(--gray200); border-radius:10px; padding:8px 14px; min-width:240px; }
.search-box input { background:none; border:none; outline:none; font-size:14px; color:var(--gray800); font-family:'DM Sans',sans-serif; width:100%; }
.search-box input::placeholder { color:var(--gray400); }
.notif-btn { position:relative; background:var(--gray100); border:1px solid var(--gray200); border-radius:10px; width:40px; height:40px; display:flex; align-items:center; justify-content:center; cursor:pointer; font-size:18px; transition:all 0.2s; }
.notif-btn:hover { background:var(--gray200); }
.notif-badge { position:absolute; top:-4px; right:-4px; background:#ef4444; color:#fff; border-radius:50%; width:18px; height:18px; font-size:11px; font-weight:700; display:flex; align-items:center; justify-content:center; border:2px solid #fff; }
.notif-panel { display:none; position:absolute; right:0; top:48px; width:320px; background:#fff; border:1px solid var(--gray200); border-radius:var(--radius-lg); box-shadow:var(--shadow-lg); padding:16px; max-height:320px; overflow:auto; z-index:200; }
.notif-panel h4 { font-size:14px; font-weight:600; color:var(--gray800); margin-bottom:12px; }
.notif-panel ul { list-style:none; display:flex; flex-direction:column; gap:8px; }
.notif-panel li { font-size:13px; color:var(--gray600); background:var(--gray50); padding:8px 12px; border-radius:8px; }
.btn-back { display:flex; align-items:center; gap:6px; background:var(--g50); border:1px solid var(--g100); color:var(--g700); border-radius:9px; padding:8px 14px; font-size:14px; font-weight:600; cursor:pointer; font-family:'DM Sans',sans-serif; transition:all 0.2s; }
.btn-back:hover { background:var(--g100); }
.stock-content { padding:28px 32px; max-width:1400px; margin:0 auto; width:100%; }
.forms-grid { display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:24px; }
.form-card { background:#fff; border:1px solid var(--gray200); border-radius:var(--radius-lg); padding:20px 24px; box-shadow:var(--shadow-sm); }
.form-card h4 { font-family:'Space Grotesk',sans-serif; font-size:14px; font-weight:700; color:var(--gray700); margin-bottom:14px; display:flex; align-items:center; gap:8px; }
.form-card-full { grid-column:1/-1; }
.form-inline { display:flex; flex-wrap:wrap; gap:10px; align-items:flex-end; }
.form-inline input { flex:1; min-width:130px; background:var(--gray50); border:1px solid var(--gray200); border-radius:9px; padding:10px 14px; font-size:14px; color:var(--gray800); font-family:'DM Sans',sans-serif; outline:none; transition:border 0.2s,box-shadow 0.2s; height:42px; }
.form-inline input:focus { border-color:var(--g500); box-shadow:0 0 0 3px rgba(16,185,129,0.1); }
.form-inline input::placeholder { color:var(--gray400); }
.btn-action { display:flex; align-items:center; gap:6px; color:#fff; border:none; border-radius:9px; padding:0 20px; height:42px; font-size:14px; font-weight:600; cursor:pointer; font-family:'DM Sans',sans-serif; white-space:nowrap; transition:all 0.2s; }
.btn-action:hover { opacity:0.9; transform:translateY(-1px); }
.btn-green { background:linear-gradient(90deg,var(--g700),var(--g500)); box-shadow:0 2px 10px rgba(16,185,129,0.3); }
.btn-amber { background:linear-gradient(90deg,#b45309,#f59e0b); box-shadow:0 2px 10px rgba(245,158,11,0.25); }
.table-section { background:#fff; border:1px solid var(--gray200); border-radius:var(--radius-lg); box-shadow:var(--shadow-sm); overflow:hidden; }
.table-header { padding:18px 24px; border-bottom:1px solid var(--gray100); display:flex; align-items:center; justify-content:space-between; }
.table-header h3 { font-family:'Space Grotesk',sans-serif; font-size:16px; font-weight:700; color:var(--gray800); }
.table-count { font-size:13px; color:var(--gray400); background:var(--gray100); padding:3px 10px; border-radius:20px; }
.table-wrap { overflow-x:auto; }
table { border-collapse:collapse; width:100%; }
thead tr { background:var(--gray50); border-bottom:2px solid var(--gray200); }
th { padding:12px 14px; text-align:left; font-size:12px; font-weight:700; color:var(--gray500); letter-spacing:0.6px; text-transform:uppercase; white-space:nowrap; }
td { padding:12px 14px; font-size:14px; color:var(--gray700); border-bottom:1px solid var(--gray100); vertical-align:middle; }
tbody tr { transition:background 0.15s; }
tbody tr:hover { background:var(--gray50); }
tbody tr:last-child td { border-bottom:none; }
.row-low { background:rgba(239,68,68,0.03) !important; }
.qty-badge { display:inline-flex; align-items:center; justify-content:center; padding:3px 10px; border-radius:20px; font-size:13px; font-weight:600; min-width:36px; }
.qty-ok { background:var(--g50); color:var(--g700); }
.qty-low { background:rgba(239,68,68,0.1); color:#dc2626; }
.btn-edit { background:rgba(59,130,246,0.1); color:#2563eb; border:none; padding:5px 10px; border-radius:7px; cursor:pointer; font-size:12px; font-weight:600; transition:all 0.15s; }
.btn-edit:hover { background:rgba(59,130,246,0.18); }
.btn-save { background:rgba(16,185,129,0.12); color:var(--g700); border:none; padding:5px 10px; border-radius:7px; cursor:pointer; font-size:12px; font-weight:600; transition:all 0.15s; }
.btn-save:hover { background:rgba(16,185,129,0.2); }
.btn-del { background:rgba(239,68,68,0.1); color:#dc2626; border:none; padding:5px 10px; border-radius:7px; cursor:pointer; font-size:12px; font-weight:600; transition:all 0.15s; }
.btn-del:hover { background:rgba(239,68,68,0.18); }
.action-group { display:flex; gap:5px; }

/* ===================== ANIMATIONS ===================== */
@keyframes fadeDown { from{opacity:0;transform:translateY(-18px);}to{opacity:1;transform:translateY(0);} }
@keyframes fadeUp   { from{opacity:0;transform:translateY(18px);}to{opacity:1;transform:translateY(0);} }
@keyframes pulse    { 0%,100%{opacity:1;}50%{opacity:0.4;} }

@media(max-width:768px){
  .login-card{flex-direction:column;} .card-left{min-height:200px;}
  .home-stats{grid-template-columns:1fr;padding:20px;}
  .action-cards{grid-template-columns:1fr;}
  .forms-grid{grid-template-columns:1fr;}
  .stock-content{padding:16px;}
  .stock-navbar{padding:0 16px;} .home-hero h1{font-size:28px;}
}
</style>
</head>
<body>

{% if page == "login" %}
<div class="login-body">
  <div class="top-logo">
    <div class="logo-icon">💊</div>
    <span class="logo-text">PharmaTrack</span>
  </div>
  <div class="login-card">
    <div class="card-left">
      <div class="card-left-bg"></div>
      <div class="pill pill-1"></div><div class="pill pill-2"></div><div class="pill pill-3"></div>
      <div class="alert-badge"><span class="alert-dot"></span>Alerte Système</div>
      <h2>Gestion Précise<br>des Stocks</h2>
      <p>Assurez la sécurité hospitalière grâce au suivi automatisé, aux alertes d'expiration et à la visibilité de la chaîne d'approvisionnement.</p>
    </div>
    <div class="card-right">
      <h3>Bon Retour</h3>
      <p class="subtitle">Veuillez entrer vos identifiants pour accéder au tableau de bord.</p>
      {% if error %}<div class="error-msg">{{ error }}</div>{% endif %}
      <form method="post" action="/login">
        <div class="field">
          <label>
            <svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            Nom d'utilisateur ou Email
          </label>
          <input name="username" type="text" placeholder="ex. pharmacien@hopital.com" autocomplete="username" required>
        </div>
        <div class="field">
          <label>
            <svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>
            Mot de passe
          </label>
          <div class="password-wrap">
            <input id="pwInput" name="password" type="password" placeholder="••••••••" autocomplete="current-password" required>
            <button type="button" class="toggle-pw" onclick="togglePw()">
              <svg id="eyeIcon" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
            </button>
          </div>
        </div>
        <button type="submit" class="btn-login">
          Se connecter au Tableau de Bord
          <svg width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path d="M15 3h4a2 2 0 012 2v14a2 2 0 01-2 2h-4M10 17l5-5-5-5M15 12H3"/></svg>
        </button>
      </form>
    </div>
  </div>
</div>
<script>
function togglePw(){
  const inp=document.getElementById('pwInput'),icon=document.getElementById('eyeIcon');
  if(inp.type==='password'){inp.type='text';icon.innerHTML='<path d="M17.94 17.94A10.07 10.07 0 0112 20c-7 0-11-8-11-8a18.45 18.45 0 015.06-5.94M9.9 4.24A9.12 9.12 0 0112 4c7 0 11 8 11 8a18.5 18.5 0 01-2.16 3.19m-6.72-1.07a3 3 0 11-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/>';}
  else{inp.type='password';icon.innerHTML='<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>';}
}
</script>

{% elif page == "home" %}
<div class="home-body">
  <nav class="home-navbar">
    <div class="nav-logo">
      <div class="nav-logo-icon">💊</div>
      <span class="nav-logo-text">PharmaTrack</span>
    </div>
    <button class="nav-btn-logout" onclick="location.href='/logout'">
      <svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4M16 17l5-5-5-5M21 12H9"/></svg>
      Déconnexion
    </button>
  </nav>

  <div class="home-hero">
    <h1>Bienvenue sur PharmaTrack 💊</h1>
    <p>Votre plateforme de gestion intelligente des stocks pharmaceutiques hospitaliers.</p>
    <button class="hero-btn" onclick="location.href='/stock'">
      <svg width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24"><path d="M20 7H4a2 2 0 00-2 2v6a2 2 0 002 2h16a2 2 0 002-2V9a2 2 0 00-2-2z"/><path d="M16 21V5a2 2 0 00-2-2h-4a2 2 0 00-2 2v16"/></svg>
      Accéder au Stock
    </button>
  </div>

  <div class="home-stats">
    <div class="stat-card">
      <div class="stat-icon green">📦</div>
      <div class="stat-info"><h3>{{ total }}</h3><p>Médicaments en stock</p></div>
    </div>
    <div class="stat-card">
      <div class="stat-icon orange">⚠️</div>
      <div class="stat-info"><h3>{{ low_stock }}</h3><p>Stock faible (quantité &lt; 5)</p></div>
    </div>
    <div class="stat-card">
      <div class="stat-icon red">🕐</div>
      <div class="stat-info"><h3>{{ expiring }}</h3><p>Expirent dans 30 jours</p></div>
    </div>
  </div>

  <div class="home-cards-section">
    <div class="section-title">Actions rapides</div>
    <div class="action-cards">
      <a class="action-card" href="/stock">
        <div class="action-card-icon">📋</div>
        <div class="action-card-text">
          <h4>Gestion du Stock</h4>
          <p>Ajouter, modifier, consommer des médicaments</p>
        </div>
      </a>
      <a class="action-card" href="/alerts">
        <div class="action-card-icon">🔔</div>
        <div class="action-card-text">
          <h4>Alertes & Notifications</h4>
          <p>Voir les stocks faibles et expirations proches</p>
        </div>
      </a>
    </div>
  </div>
</div>

  </div>
</div>

<!-- ALERTS MODAL -->
<div id="alertsModal" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,0.4);z-index:999;align-items:center;justify-content:center;">
  <div style="background:#fff;border-radius:20px;width:min(520px,92vw);max-height:80vh;overflow:hidden;box-shadow:0 24px 80px rgba(0,0,0,0.2);animation:fadeUp 0.3s ease both;">
    <div style="padding:22px 24px;border-bottom:1px solid #e5e7eb;display:flex;align-items:center;justify-content:space-between;">
      <div style="font-family:'Space Grotesk',sans-serif;font-size:17px;font-weight:700;color:#111827;">⚠️ Alertes & Notifications</div>
      <button onclick="closeAlerts()" style="background:#f3f4f6;border:none;border-radius:8px;width:32px;height:32px;cursor:pointer;font-size:18px;display:flex;align-items:center;justify-content:center;color:#6b7280;">✕</button>
    </div>
    <div style="padding:20px 24px;overflow-y:auto;max-height:calc(80vh - 70px);">
      <div id="alertsList"></div>
    </div>
  </div>
</div>

<script>
const alertsData = {{ alerts_json }};
function openAlerts(){
  const modal=document.getElementById('alertsModal');
  const list=document.getElementById('alertsList');
  modal.style.display='flex';
  if(alertsData.length===0){
    list.innerHTML='<div style="text-align:center;padding:30px;color:#9ca3af;font-size:15px;">✅ Aucune alerte pour le moment</div>';
    return;
  }
  list.innerHTML=alertsData.map(a=>`
    <div style="display:flex;align-items:flex-start;gap:12px;padding:12px 14px;border-radius:10px;margin-bottom:10px;background:${a.type==='low'?'rgba(239,68,68,0.05)':'rgba(251,146,60,0.06)'};border:1px solid ${a.type==='low'?'rgba(239,68,68,0.15)':'rgba(251,146,60,0.18)'};">
      <span style="font-size:20px;flex-shrink:0;">${a.type==='low'?'🔴':'🟠'}</span>
      <div>
        <div style="font-size:14px;font-weight:600;color:#1f2937;">${a.name}</div>
        <div style="font-size:13px;color:#6b7280;margin-top:2px;">${a.msg}</div>
      </div>
    </div>
  `).join('');
}
function closeAlerts(){
  document.getElementById('alertsModal').style.display='none';
}
document.getElementById('alertsModal').addEventListener('click',function(e){
  if(e.target===this)closeAlerts();
});
</script>

{% elif page == "alerts" %}
<div class="home-body">
  <nav class="home-navbar">
    <div class="nav-logo">
      <div class="nav-logo-icon">💊</div>
      <span class="nav-logo-text">PharmaTrack</span>
    </div>
    <button class="btn-back" onclick="location.href='/home'" style="display:flex;align-items:center;gap:6px;background:#f0fdf4;border:1px solid #d1fae5;color:#047857;border-radius:9px;padding:8px 16px;font-size:14px;font-weight:600;cursor:pointer;font-family:'DM Sans',sans-serif;">
      <svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
      Retour
    </button>
  </nav>

  <div style="max-width:680px;margin:0 auto;width:100%;padding:36px 24px;">
    <div style="margin-bottom:28px;">
      <h2 style="font-family:'Space Grotesk',sans-serif;font-size:26px;font-weight:700;color:#111827;margin-bottom:6px;">⚠️ Alertes & Notifications</h2>
      <p style="font-size:14px;color:#9ca3af;">Médicaments nécessitant une attention immédiate</p>
    </div>

    {% if low_alerts %}
    <div style="margin-bottom:28px;">
      <div style="font-family:'Space Grotesk',sans-serif;font-size:13px;font-weight:700;color:#dc2626;letter-spacing:0.8px;text-transform:uppercase;margin-bottom:12px;display:flex;align-items:center;gap:8px;">
        🔴 Stock faible
        <span style="background:rgba(239,68,68,0.1);color:#dc2626;border-radius:20px;padding:2px 10px;font-size:12px;">{{ low_alerts|length }}</span>
      </div>
      {% for a in low_alerts %}
      <div style="display:flex;align-items:center;gap:14px;padding:16px 18px;border-radius:12px;margin-bottom:10px;background:#fff;border:1px solid rgba(239,68,68,0.2);box-shadow:0 1px 4px rgba(0,0,0,0.05);">
        <div style="width:44px;height:44px;border-radius:11px;background:rgba(239,68,68,0.08);display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0;">💊</div>
        <div style="flex:1;">
          <div style="font-size:15px;font-weight:600;color:#1f2937;">{{ a.commercial }}</div>
          <div style="font-size:13px;color:#9ca3af;margin-top:2px;">DCI : {{ a.dci }} — Lot : {{ a.lot }}</div>
        </div>
        <span style="background:rgba(239,68,68,0.1);color:#dc2626;border-radius:20px;padding:4px 12px;font-size:13px;font-weight:700;flex-shrink:0;">{{ a.quantity }} unité(s)</span>
      </div>
      {% endfor %}
    </div>
    {% endif %}

    {% if exp_alerts %}
    <div style="margin-bottom:28px;">
      <div style="font-family:'Space Grotesk',sans-serif;font-size:13px;font-weight:700;color:#d97706;letter-spacing:0.8px;text-transform:uppercase;margin-bottom:12px;display:flex;align-items:center;gap:8px;">
        🟠 Expiration proche
        <span style="background:rgba(251,146,60,0.12);color:#d97706;border-radius:20px;padding:2px 10px;font-size:12px;">{{ exp_alerts|length }}</span>
      </div>
      {% for a in exp_alerts %}
      <div style="display:flex;align-items:center;gap:14px;padding:16px 18px;border-radius:12px;margin-bottom:10px;background:#fff;border:1px solid rgba(251,146,60,0.2);box-shadow:0 1px 4px rgba(0,0,0,0.05);">
        <div style="width:44px;height:44px;border-radius:11px;background:rgba(251,146,60,0.08);display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0;">🕐</div>
        <div style="flex:1;">
          <div style="font-size:15px;font-weight:600;color:#1f2937;">{{ a.commercial }}</div>
          <div style="font-size:13px;color:#9ca3af;margin-top:2px;">DCI : {{ a.dci }} — Lot : {{ a.lot }}</div>
        </div>
        <span style="background:rgba(251,146,60,0.1);color:#d97706;border-radius:20px;padding:4px 12px;font-size:13px;font-weight:700;flex-shrink:0;">{{ a.days_left }}j restants</span>
      </div>
      {% endfor %}
    </div>
    {% endif %}

    {% if not low_alerts and not exp_alerts %}
    <div style="text-align:center;padding:60px 20px;background:#fff;border-radius:16px;border:1px solid #e5e7eb;">
      <div style="font-size:48px;margin-bottom:16px;">✅</div>
      <div style="font-family:'Space Grotesk',sans-serif;font-size:18px;font-weight:700;color:#111827;margin-bottom:8px;">Tout est en ordre !</div>
      <div style="font-size:14px;color:#9ca3af;">Aucune alerte pour le moment.</div>
    </div>
    {% endif %}
  </div>
</div>

{% elif page == "stock" %}
<div class="stock-body">
  <nav class="stock-navbar">
    <div class="nav-left">
      <div class="snav-icon">💊</div>
      <span class="nav-title">PharmaTrack — Stock</span>
    </div>
    <div class="nav-right">
      <form method="get" action="/stock" style="display:flex;align-items:center;gap:0;">
        <div class="search-box">
          <svg width="15" height="15" fill="none" stroke="#9ca3af" stroke-width="2" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
          <input id="searchInput" name="q" placeholder="Rechercher un médicament..." value="{{ search }}">
        </div>
      </form>
      <div style="position:relative;">
        <div class="notif-btn" onclick="toggleNotif()">
          🔔
          <span class="notif-badge" id="notifCount">0</span>
        </div>
        <div class="notif-panel" id="notifBox">
          <h4>⚠️ Notifications</h4>
          <ul id="notifList"></ul>
        </div>
      </div>
      <button class="btn-back" onclick="location.href='/home'">
        <svg width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
        Accueil
      </button>
    </div>
  </nav>

  <div class="stock-content">
    <div class="forms-grid">
      <div class="form-card form-card-full">
        <h4>➕ Ajouter / Mettre à jour un médicament</h4>
        <form action="/add" method="post">
          <div class="form-inline">
            <input name="dci" placeholder="DCI" required>
            <input name="commercial" placeholder="Nom commercial" required>
            <input name="lot" placeholder="Numéro de lot" required>
            <input name="service" placeholder="Service médical" required>
            <input name="quantity" type="number" placeholder="Quantité" required>
            <input name="date_production" type="date" required>
            <input name="date_expiration" type="date" required>
            <button type="submit" class="btn-action btn-green">
              <svg width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
              Ajouter
            </button>
          </div>
        </form>
      </div>

      <div class="form-card">
        <h4>🔻 Consommer un médicament</h4>
        <form action="/consume" method="post">
          <div class="form-inline">
            <input name="med_id" placeholder="DCI, Nom ou Lot" required>
            <input name="quantity" type="number" placeholder="Quantité" required>
            <button type="submit" class="btn-action btn-amber">Consommer</button>
          </div>
        </form>
      </div>

      <div class="form-card">
        <h4>➕ Ajouter une quantité</h4>
        <form action="/add_quantity" method="post">
          <div class="form-inline">
            <input name="med_id" placeholder="DCI, Nom ou Lot" required>
            <input name="quantity" type="number" placeholder="Quantité" required>
            <button type="submit" class="btn-action btn-green">Ajouter</button>
          </div>
        </form>
      </div>
    </div>

    <div class="table-section">
      <div class="table-header">
        <h3>📦 Stock actuel</h3>
        <span class="table-count" id="tableCount">chargement...</span>
      </div>
      <div class="table-wrap">
        <table id="stockTable">
          <thead>
            <tr>
              <th>DCI</th><th>Nom Commercial</th><th>Lot</th><th>Service</th>
              <th>Quantité</th><th>Date Production</th><th>Date Expiration</th><th>Actions</th>
            </tr>
          </thead>
          <tbody>
          {% for med in data %}
          <tr class="{{ 'row-low' if med.quantity < 5 else '' }}">
            <td contenteditable="false">{{med.dci}}</td>
            <td contenteditable="false">{{med.commercial}}</td>
            <td contenteditable="false">{{med.lot}}</td>
            <td contenteditable="false">{{med.service}}</td>
            <td contenteditable="false"><span class="qty-badge {{ 'qty-low' if med.quantity < 5 else 'qty-ok' }}">{{med.quantity}}</span></td>
            <td contenteditable="false">{{med.date_production}}</td>
            <td contenteditable="false">{{med.date_expiration}}</td>
            <td>
              <div class="action-group">
                <button class="btn-edit" onclick="enableEdit(this)">✏️ Éditer</button>
                <button class="btn-save" onclick="saveEdit(this,'{{med.id}}')">💾 Sauv.</button>
                <button class="btn-del" onclick="deleteMed('{{med.id}}')">🗑 Suppr.</button>
              </div>
            </td>
          </tr>
          {% endfor %}
          </tbody>
        </table>
      </div>
    </div>
  </div>
</div>

<script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
<script>
function deleteMed(id){
  if(!confirm("Confirmer la suppression ?")) return;
  $.post("/delete",{id:id},()=>location.reload());
}
function enableEdit(btn){
  let row=btn.closest('tr');
  row.querySelectorAll("td").forEach((c,i)=>{
    if(i<4||i===5||i===6){c.contentEditable=true;c.style.background='#f0fdf4';c.style.borderRadius='6px';}
    if(i===4){
      let badge=c.querySelector('.qty-badge');
      if(badge){badge.contentEditable=true;badge.style.outline='2px solid #10b981';}
    }
  });
}
function saveEdit(btn,id){
  let row=btn.closest('tr');
  let c=row.querySelectorAll("td");
  let qty=c[4].querySelector('.qty-badge')?c[4].querySelector('.qty-badge').innerText.trim():c[4].innerText.trim();
  fetch("/update",{method:"POST",headers:{"Content-Type":"application/json"},
  body:JSON.stringify({id:id,dci:c[0].innerText.trim(),commercial:c[1].innerText.trim(),
    lot:c[2].innerText.trim(),service:c[3].innerText.trim(),quantity:parseInt(qty),
    date_production:c[5].innerText.trim(),date_expiration:c[6].innerText.trim()})
  }).then(()=>location.reload());
}
$("#searchInput").on("keyup",function(){
  clearTimeout(window._st);
  window._st=setTimeout(()=>{
    window.location='/stock?q='+encodeURIComponent($(this).val());
  },400);
});
function toggleNotif(){
  let b=document.getElementById("notifBox");
  b.style.display=b.style.display==="block"?"none":"block";
}
function checkNotifications(){
  let list=document.getElementById("notifList"),count=document.getElementById("notifCount");
  list.innerHTML=""; let total=0,now=new Date();
  let rows=document.querySelectorAll("#stockTable tbody tr");
  document.getElementById("tableCount").textContent=rows.length+" entrée"+(rows.length>1?"s":"");
  rows.forEach(row=>{
    let name=row.cells[1].innerText;
    let qty=parseInt(row.cells[4].innerText);
    let exp=row.cells[6].innerText;
    if(qty<5){let li=document.createElement("li");li.textContent="🔴 Stock faible : "+name;list.appendChild(li);total++;}
    if(exp){let diff=Math.ceil((new Date(exp)-now)/86400000);if(diff<=30&&diff>=0){let li=document.createElement("li");li.textContent="🟠 Expire dans "+diff+"j : "+name;list.appendChild(li);total++;}}
  });
  count.innerText=total;
}
window.onload=checkNotifications;
document.addEventListener('click',function(e){
  let panel=document.getElementById('notifBox');
  if(panel&&!panel.contains(e.target)&&!e.target.closest('.notif-btn'))panel.style.display='none';
});
</script>
{% endif %}

</body>
</html>
"""

# ================= ROUTES =================
@app.route("/")
def login_page():
    return render_template_string(HTML, page="login", error=None)

@app.route("/login", methods=["POST"])
def login():
    if request.form["username"] == "admin" and request.form["password"] == "1234":
        session["logged_in"] = True
        return redirect("/home")
    return render_template_string(HTML, page="login", error="Identifiants incorrects. Veuillez réessayer.")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/home")
def home():
    if not session.get("logged_in"): return redirect("/")
    import json
    meds = Medicine.query.all()
    total = len(meds)
    low_stock = sum(1 for m in meds if m.quantity < 5)
    today = date.today()
    expiring = sum(1 for m in meds if m.date_expiration and 0 <= (m.date_expiration - today).days <= 30)
    alerts = []
    for m in meds:
        if m.quantity < 5:
            alerts.append({"type": "low", "name": m.commercial or m.dci, "msg": f"Quantité faible : {m.quantity} unité(s) restante(s)"})
        if m.date_expiration:
            diff = (m.date_expiration - today).days
            if 0 <= diff <= 30:
                alerts.append({"type": "exp", "name": m.commercial or m.dci, "msg": f"Expire dans {diff} jour(s) — lot {m.lot}"})
    return render_template_string(HTML, page="home", total=total, low_stock=low_stock, expiring=expiring, alerts_json=json.dumps(alerts))

@app.route("/alerts")
def alerts():
    if not session.get("logged_in"): return redirect("/")
    meds = Medicine.query.all()
    today = date.today()
    low_alerts = [m for m in meds if m.quantity < 5]
    exp_alerts = []
    for m in meds:
        if m.date_expiration:
            diff = (m.date_expiration - today).days
            if 0 <= diff <= 30:
                m.days_left = diff
                exp_alerts.append(m)
    exp_alerts.sort(key=lambda m: m.days_left)
    return render_template_string(HTML, page="alerts", low_alerts=low_alerts, exp_alerts=exp_alerts)

@app.route("/stock")
def stock():
    if not session.get("logged_in"): return redirect("/")
    search = request.args.get("q", "").strip()
    if search:
        meds = Medicine.query.filter(
            (Medicine.dci.ilike(f"%{search}%")) |
            (Medicine.commercial.ilike(f"%{search}%")) |
            (Medicine.lot.ilike(f"%{search}%")) |
            (Medicine.service.ilike(f"%{search}%"))
        ).order_by(Medicine.id.desc()).all()
    else:
        meds = Medicine.query.order_by(Medicine.id.desc()).limit(100).all()
    return render_template_string(HTML, page="stock", data=meds, search=search)

@app.route("/add", methods=["POST"])
def add():
    dci = request.form["dci"]
    commercial = request.form["commercial"]
    lot = request.form["lot"]
    service = request.form["service"]
    qty = int(request.form["quantity"])
    prod = datetime.strptime(request.form["date_production"], "%Y-%m-%d").date()
    exp = datetime.strptime(request.form["date_expiration"], "%Y-%m-%d").date()
    med = Medicine.query.filter_by(dci=dci, commercial=commercial, lot=lot).first()
    if med:
        med.quantity += qty
        med.date_production = prod
        med.date_expiration = exp
    else:
        med = Medicine(dci=dci, commercial=commercial, lot=lot, service=service,
                       quantity=qty, date_production=prod, date_expiration=exp)
        db.session.add(med)
    db.session.commit()
    return redirect("/stock")

@app.route("/consume", methods=["POST"])
def consume():
    query = request.form["med_id"]
    qty = int(request.form["quantity"])
    med = Medicine.query.filter(
        (Medicine.dci == query) | (Medicine.commercial == query) | (Medicine.lot == query)
    ).first()
    if med:
        med.quantity = max(0, med.quantity - qty)
        db.session.commit()
    return redirect("/stock")

@app.route("/add_quantity", methods=["POST"])
def add_quantity():
    query = request.form["med_id"]
    qty = int(request.form["quantity"])
    med = Medicine.query.filter(
        (Medicine.dci == query) | (Medicine.commercial == query) | (Medicine.lot == query)
    ).first()
    if med:
        med.quantity += qty
        db.session.commit()
    return redirect("/stock")

@app.route("/update", methods=["POST"])
def update():
    data = request.json
    med = Medicine.query.get(data["id"])
    if med:
        med.dci = data["dci"]
        med.commercial = data["commercial"]
        med.lot = data["lot"]
        med.service = data["service"]
        med.quantity = int(data["quantity"])
        med.date_production = datetime.strptime(data["date_production"], "%Y-%m-%d").date()
        med.date_expiration = datetime.strptime(data["date_expiration"], "%Y-%m-%d").date()
        db.session.commit()
    return jsonify(success=True)

@app.route("/delete", methods=["POST"])
def delete():
    med = Medicine.query.get(request.form["id"])
    if med:
        db.session.delete(med)
        db.session.commit()
    return jsonify(success=True)

if __name__ == "__main__":
    app.run(debug=True)
