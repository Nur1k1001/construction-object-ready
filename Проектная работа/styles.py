# -*- coding: utf-8 -*-
"""
styles.py — ОФОРМЛЕНИЕ CSS.
"""

CSS = """
*{box-sizing:border-box}
body{margin:0;font-family:Arial,Helvetica,sans-serif;background:#f3f4f6;color:#1f2937;line-height:1.45}
a{color:#b45309}
header{background:#1f2937;color:#fff;padding:10px 20px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px}
.logo{font-weight:bold;color:#fbbf24;font-size:18px}
nav{display:flex;flex-wrap:wrap;gap:4px;flex:1}
nav a{color:#e5e7eb;text-decoration:none;padding:6px 10px;border-radius:6px;font-size:14px}
nav a:hover{background:#374151}
nav a.on{background:#fbbf24;color:#1f2937;font-weight:bold}
.user{display:flex;align-items:center;gap:8px;font-size:13px;color:#d1d5db}
.user form{margin:0}
main{max-width:1200px;margin:20px auto;padding:0 16px 40px}
h1{margin:0 0 4px;font-size:24px}
h2{margin:0 0 12px;font-size:18px}
.muted{color:#6b7280;font-size:14px}
.card{background:#fff;border-radius:10px;padding:18px;margin-bottom:18px;box-shadow:0 1px 3px rgba(0,0,0,.1)}
.page-head{margin-bottom:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;align-items:start}
label{display:flex;flex-direction:column;gap:4px;font-size:14px;font-weight:bold}
input,select,textarea{padding:8px 10px;border:1px solid #d1d5db;border-radius:6px;font-size:14px;font-family:inherit;font-weight:normal;width:100%}
input:focus,select:focus,textarea:focus{outline:2px solid #fbbf24;border-color:#fbbf24}
.actions{display:flex;gap:8px;align-items:center;grid-column:1/-1}
.btn{display:inline-block;background:#f59e0b;color:#1f2937;border:0;border-radius:6px;padding:9px 16px;font-size:14px;font-weight:bold;cursor:pointer;text-decoration:none;font-family:inherit}
.btn:hover{background:#d97706}
.btn.small{padding:5px 10px;font-size:13px}
.btn.light{background:#e5e7eb}
.btn.light:hover{background:#d1d5db}
.btn.danger{background:#dc2626;color:#fff}
.btn.danger:hover{background:#b91c1c}
.alert{padding:10px 14px;border-radius:8px;margin-bottom:14px;font-size:14px}
.alert.error{background:#fee2e2;color:#991b1b}
.alert.ok{background:#dcfce7;color:#166534}
.table-wrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid #e5e7eb;vertical-align:top}
th{background:#f9fafb;white-space:nowrap}
td.row-actions{white-space:nowrap}
td.row-actions form{display:inline;margin:0}
.badge{padding:2px 8px;border-radius:999px;font-size:12px;font-weight:bold;white-space:nowrap}
.badge.ok{background:#dcfce7;color:#166534}
.badge.warn{background:#fef3c7;color:#92400e}
.badge.bad{background:#fee2e2;color:#991b1b}
.badge.done{background:#e0e7ff;color:#3730a3}
.total{text-align:right;font-size:16px;margin:12px 0 0}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:18px}
.stat{background:#fff;border-radius:10px;padding:14px 16px;box-shadow:0 1px 3px rgba(0,0,0,.1);border-left:5px solid #f59e0b}
.stat span{display:block;font-size:13px;color:#6b7280}
.stat b{font-size:22px}
.stat.bad b{color:#dc2626}
.links{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.links a{display:block;background:#fff;border-radius:10px;padding:14px 16px;text-decoration:none;color:inherit;box-shadow:0 1px 3px rgba(0,0,0,.1)}
.links a:hover{box-shadow:0 2px 8px rgba(0,0,0,.25)}
.links b{color:#b45309}
.links span{display:block;font-size:13px;color:#6b7280}
.auth{max-width:400px;margin:40px auto}
.auth form{display:flex;flex-direction:column;gap:12px}
.receipt{max-width:460px;margin:0 auto 16px;background:#fff;padding:24px;border:2px dashed #9ca3af;font-family:'Courier New',monospace}
.receipt h1{text-align:center;font-size:20px}
.receipt .center{text-align:center;margin:0 0 12px}
.receipt td{border-bottom:1px dotted #d1d5db}
.receipt td.r{text-align:right}
.receipt-total{display:flex;justify-content:space-between;font-size:20px;margin-top:14px;padding-top:10px;border-top:2px solid #1f2937}
@media print{.noprint{display:none!important}body{background:#fff}.receipt{border:0}}
"""
