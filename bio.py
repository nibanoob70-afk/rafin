from flask import Flask, request, jsonify, render_template_string
import requests
import os
import re

app = Flask(__name__)

# ---------------------- HTML TEMPLATE ----------------------
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=yes" />
    <title>RAFIN TxT - Bio Updater Pro</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css" />
    <link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,300;14..32,400;14..32,600;14..32,700;14..32,800;14..32,900&display=swap" rel="stylesheet" />
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { background: #0f0a1a; color: #f0ecff; font-family: 'Inter', system-ui, sans-serif; min-height: 100vh; overflow-x: hidden; }
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: #1a1230; }
        ::-webkit-scrollbar-thumb { background: linear-gradient(180deg, #ff2d9e, #a855f7, #00d4ff); border-radius: 10px; }

        #matrixCanvas { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none; opacity: 0.18; }
        .orb { position: fixed; border-radius: 50%; filter: blur(140px); pointer-events: none; z-index: 0; opacity: 0.30; animation: orbFloat 12s ease-in-out infinite alternate; }
        .orb--1 { width: 700px; height: 700px; top: -300px; right: -200px; background: radial-gradient(circle, #ff2d9e, transparent 70%); animation-delay: 0s; }
        .orb--2 { width: 600px; height: 600px; bottom: -250px; left: -180px; background: radial-gradient(circle, #a855f7, transparent 70%); animation-delay: 3s; }
        .orb--3 { width: 400px; height: 400px; top: 40%; left: 50%; transform: translateX(-50%); background: radial-gradient(circle, #00d4ff, transparent 70%); animation-delay: 6s; }
        @keyframes orbFloat { 0% { transform: translate(0, 0) scale(1); } 100% { transform: translate(40px, -30px) scale(1.1); } }

        .app { position: relative; z-index: 1; max-width: 620px; margin: 0 auto; padding: 18px 16px 40px; }
        .header { text-align: center; padding: 4px 0 2px; }
        .header__badge { display: inline-flex; align-items: center; gap: 8px; background: rgba(255, 45, 158, 0.12); border: 1px solid rgba(255, 45, 158, 0.25); border-radius: 60px; padding: 4px 18px 4px 14px; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.8px; color: #ff2d9e; text-transform: uppercase; backdrop-filter: blur(6px); box-shadow: 0 0 30px rgba(255, 45, 158, 0.08); }
        .header__badge i { font-size: 0.75rem; animation: pulseGlow 2s infinite; }
        @keyframes pulseGlow { 0%,100% { text-shadow: 0 0 4px rgba(255, 45, 158, 0.3); } 50% { text-shadow: 0 0 20px rgba(255, 45, 158, 0.8); } }
        .header__title { font-size: 3rem; font-weight: 900; letter-spacing: -2px; background: linear-gradient(135deg, #ff2d9e 0%, #a855f7 40%, #00d4ff 70%, #ffd700 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; line-height: 1.05; margin-top: 4px; filter: drop-shadow(0 0 40px rgba(255, 45, 158, 0.15)); animation: titleShimmer 6s ease-in-out infinite alternate; }
        @keyframes titleShimmer { 0% { filter: drop-shadow(0 0 30px rgba(255, 45, 158, 0.10)); } 50% { filter: drop-shadow(0 0 60px rgba(168, 85, 247, 0.20)); } 100% { filter: drop-shadow(0 0 30px rgba(0, 212, 255, 0.10)); } }
        .header__title span { font-weight: 300; -webkit-text-fill-color: rgba(255, 255, 255, 0.08); background: none; }
        .header__sub { color: #b8aed4; font-size: 0.9rem; font-weight: 400; letter-spacing: 0.5px; margin-top: 2px; }
        .header__sub i { color: #ffd700; animation: sparkle 1.8s infinite; }
        @keyframes sparkle { 0%,100% { opacity: 0.6; transform: scale(1); } 50% { opacity: 1; transform: scale(1.2); } }
        .header__links { display: flex; justify-content: center; gap: 22px; margin-top: 14px; flex-wrap: wrap; }
        .header__links a { color: #b8aed4; text-decoration: none; font-size: 0.8rem; font-weight: 500; display: inline-flex; align-items: center; gap: 6px; transition: 0.3s; padding-bottom: 3px; border-bottom: 2px solid transparent; }
        .header__links a:hover { color: #ffd700; border-bottom-color: #ffd700; transform: translateY(-2px); text-shadow: 0 0 20px rgba(255, 215, 0, 0.15); }
        .header__links a i { font-size: 0.95rem; }
        .header__links a .fa-telegram { color: #0088cc; }
        .header__links a:hover .fa-telegram { color: #00aaff; }

        .card { background: rgba(22, 14, 44, 0.72); backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px); border-radius: 30px; padding: 22px 24px; margin: 18px 0; border: 1px solid rgba(255, 255, 255, 0.04); box-shadow: 0 20px 60px -16px rgba(0, 0, 0, 0.7), inset 0 1px 0 rgba(255, 255, 255, 0.04); transition: border-color 0.4s, transform 0.25s, box-shadow 0.4s; position: relative; overflow: hidden; }
        .card::before { content: ''; position: absolute; inset: -1px; border-radius: 30px; padding: 1px; background: linear-gradient(135deg, rgba(255, 45, 158, 0.15), rgba(168, 85, 247, 0.10), rgba(0, 212, 255, 0.15)); -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0); -webkit-mask-composite: xor; mask-composite: exclude; pointer-events: none; opacity: 0.5; transition: opacity 0.4s; }
        .card:hover::before { opacity: 1; }
        .card:hover { border-color: rgba(255, 45, 158, 0.15); transform: translateY(-2px); box-shadow: 0 30px 80px -20px rgba(255, 45, 158, 0.08), 0 20px 60px -16px rgba(0, 0, 0, 0.6); }
        .card__label { display: flex; align-items: center; gap: 10px; font-size: 0.75rem; font-weight: 700; color: #c8bee8; letter-spacing: 0.6px; text-transform: uppercase; margin-bottom: 16px; }
        .card__label i { color: #ff2d9e; font-size: 1rem; width: 24px; text-align: center; filter: drop-shadow(0 0 8px rgba(255, 45, 158, 0.2)); }
        .card__label .label-accent { color: #ffd700; font-weight: 600; }

        .bio-area textarea { width: 100%; height: 130px; border-radius: 20px; background: #120b22; border: 1px solid rgba(255, 255, 255, 0.05); color: #f0ecff; padding: 14px 18px; font-size: 0.95rem; font-family: 'Inter', monospace; resize: vertical; transition: border-color 0.4s, box-shadow 0.4s; outline: none; line-height: 1.7; }
        .bio-area textarea:focus { border-color: #ff2d9e; box-shadow: 0 0 0 5px rgba(255, 45, 158, 0.06), 0 0 40px rgba(255, 45, 158, 0.03); }
        .bio-area textarea::placeholder { color: #4d3d70; }
        .bio-area__counter { display: flex; justify-content: space-between; font-size: 0.7rem; color: #5d4d80; margin-top: 6px; padding: 0 4px; font-weight: 500; }
        .bio-area__counter .max { color: #7d6da0; }

        .preview-box { margin-top: 14px; padding: 14px 18px; background: #120b22; border-radius: 18px; border: 1px solid rgba(255, 255, 255, 0.04); min-height: 60px; font-size: 0.95rem; line-height: 1.7; word-wrap: break-word; color: #e4ddfa; transition: border-color 0.3s; }
        .preview-box:empty::before { content: '✨ Live Preview'; color: #4d3d70; font-style: italic; }

        .format-grid { display: flex; flex-wrap: wrap; gap: 8px; }
        .format-btn { background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 40px; padding: 7px 16px; font-weight: 600; font-size: 0.76rem; color: #c8bee8; cursor: pointer; transition: 0.3s; font-family: 'Inter', sans-serif; letter-spacing: 0.2px; display: inline-flex; align-items: center; gap: 6px; }
        .format-btn:hover { background: rgba(255, 45, 158, 0.08); border-color: rgba(255, 45, 158, 0.25); color: #ff2d9e; transform: translateY(-3px); box-shadow: 0 8px 30px rgba(255, 45, 158, 0.08); }
        .format-btn:active { transform: scale(0.94); }
        .format-btn i { font-size: 0.7rem; opacity: 0.7; }
        .format-btn.danger { color: #ff6b8a; border-color: rgba(255, 107, 138, 0.12); }
        .format-btn.danger:hover { background: rgba(255, 107, 138, 0.08); border-color: rgba(255, 107, 138, 0.25); color: #ff6b8a; }
        .format-btn.success { color: #00d4ff; border-color: rgba(0, 212, 255, 0.12); }
        .format-btn.success:hover { background: rgba(0, 212, 255, 0.08); border-color: rgba(0, 212, 255, 0.25); color: #00d4ff; }

        .colors-ribbon { display: grid; grid-template-columns: repeat(auto-fill, minmax(34px, 1fr)); gap: 8px; margin-top: 4px; }
        .c-dot { height: 36px; border-radius: 12px; cursor: pointer; border: 2px solid transparent; transition: 0.25s; position: relative; }
        .c-dot:hover { transform: scale(1.14) translateY(-3px); border-color: rgba(255, 255, 255, 0.5); z-index: 2; box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5); }
        .c-dot:active { transform: scale(0.90); }

        .template-grid { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 4px; }
        .template-btn { background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 30px; padding: 5px 16px; font-size: 0.7rem; color: #c8bee8; cursor: pointer; transition: 0.3s; font-family: 'Inter', sans-serif; }
        .template-btn:hover { background: rgba(255, 215, 0, 0.06); border-color: #ffd700; color: #ffd700; transform: translateY(-2px); box-shadow: 0 4px 20px rgba(255, 215, 0, 0.05); }

        .stats-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }
        .stat-item { background: #120b22; border-radius: 16px; padding: 8px 12px; text-align: center; border: 1px solid rgba(255, 255, 255, 0.03); transition: border-color 0.3s; }
        .stat-item:hover { border-color: rgba(255, 45, 158, 0.10); }
        .stat-item .number { font-size: 1.2rem; font-weight: 800; background: linear-gradient(135deg, #ff2d9e, #a855f7); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
        .stat-item .label { font-size: 0.6rem; text-transform: uppercase; color: #6d5d90; letter-spacing: 0.6px; margin-top: 2px; font-weight: 600; }

        .form-group { margin-top: 14px; }
        .form-group:first-of-type { margin-top: 0; }
        .form-group label { display: block; font-size: 0.7rem; font-weight: 700; color: #8d7db0; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 4px; }
        .form-group select, .form-group input { width: 100%; padding: 12px 18px; border-radius: 18px; background: #120b22; border: 1px solid rgba(255, 255, 255, 0.05); color: #f0ecff; font-size: 0.9rem; font-family: 'Inter', sans-serif; transition: border-color 0.4s, box-shadow 0.4s; outline: none; appearance: none; -webkit-appearance: none; }
        .form-group select { background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' stroke='%237d6da0' stroke-width='1.5' fill='none' stroke-linecap='round'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right 18px center; padding-right: 48px; }
        .form-group select:focus, .form-group input:focus { border-color: #a855f7; box-shadow: 0 0 0 5px rgba(168, 85, 247, 0.05); }
        .form-group select option { background: #1a1230; color: #f0ecff; }
        .form-group input::placeholder { color: #4d3d70; }
        .form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
        @media (max-width: 480px) { .form-row { grid-template-columns: 1fr; } .stats-row { grid-template-columns: 1fr 1fr; } .header__title { font-size: 2.4rem; } }

        .submit-btn { width: 100%; margin-top: 20px; padding: 15px; border: none; border-radius: 60px; font-family: 'Inter', sans-serif; font-weight: 700; font-size: 1rem; letter-spacing: 0.4px; cursor: pointer; transition: 0.4s; background: linear-gradient(135deg, #ff2d9e, #a855f7); color: #0f0a1a; display: flex; align-items: center; justify-content: center; gap: 10px; position: relative; overflow: hidden; box-shadow: 0 4px 30px rgba(255, 45, 158, 0.15); }
        .submit-btn::after { content: ''; position: absolute; inset: 0; background: linear-gradient(135deg, transparent 40%, rgba(255, 255, 255, 0.12) 60%, transparent 80%); transform: translateX(-100%); transition: 0.6s; }
        .submit-btn:hover:not(:disabled)::after { transform: translateX(100%); }
        .submit-btn:hover:not(:disabled) { transform: scale(1.02); box-shadow: 0 8px 50px rgba(255, 45, 158, 0.25); }
        .submit-btn:active:not(:disabled) { transform: scale(0.96); }
        .submit-btn:disabled { opacity: 0.35; cursor: not-allowed; transform: none !important; box-shadow: none !important; }
        .submit-btn i { font-size: 1rem; }

        #resultOverlay { position: fixed; inset: 0; z-index: 3000; display: flex; flex-direction: column; justify-content: center; align-items: center; background: rgba(10, 6, 22, 0.92); backdrop-filter: blur(32px); -webkit-backdrop-filter: blur(32px); opacity: 0; visibility: hidden; transition: 0.4s ease; padding: 24px; }
        #resultOverlay.active { opacity: 1; visibility: visible; }
        .result-card { background: rgba(22, 14, 44, 0.95); border-radius: 44px; padding: 44px 40px 34px; max-width: 460px; width: 100%; border: 1px solid rgba(255, 255, 255, 0.04); text-align: center; transform: scale(0.90) translateY(30px); transition: 0.5s cubic-bezier(0.34, 1.56, 0.64, 1); box-shadow: 0 50px 100px rgba(0, 0, 0, 0.6); position: relative; overflow: hidden; }
        .result-card::before { content: ''; position: absolute; inset: -1px; border-radius: 44px; padding: 1px; background: linear-gradient(135deg, rgba(255, 45, 158, 0.2), rgba(168, 85, 247, 0.15), rgba(0, 212, 255, 0.2)); -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0); -webkit-mask-composite: xor; mask-composite: exclude; pointer-events: none; }
        #resultOverlay.active .result-card { transform: scale(1) translateY(0); }
        .result-card .icon { font-size: 4.2rem; margin-bottom: 4px; display: block; }
        .result-card .icon.success { filter: drop-shadow(0 0 40px rgba(0, 212, 255, 0.2)); }
        .result-card .icon.error { filter: drop-shadow(0 0 40px rgba(255, 45, 158, 0.2)); }
        .result-card .title { font-size: 1.7rem; font-weight: 800; letter-spacing: -0.5px; }
        .result-card .title.success { background: linear-gradient(135deg, #00d4ff, #a855f7); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
        .result-card .title.error { color: #ff6b8a; }
        .result-card .body { color: #c8bee8; font-size: 0.95rem; line-height: 1.7; margin-top: 8px; word-break: break-word; }
        .result-card .body .detail-row { display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.04); font-size: 0.85rem; }
        .result-card .body .detail-row:last-child { border-bottom: none; }
        .result-card .body .detail-row .label { color: #8d7db0; }
        .result-card .body .detail-row .value { color: #f0ecff; font-weight: 500; }
        .result-card .close-btn { margin-top: 22px; background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 40px; padding: 10px 32px; color: #c8bee8; font-family: 'Inter', sans-serif; font-weight: 600; font-size: 0.85rem; cursor: pointer; transition: 0.3s; }
        .result-card .close-btn:hover { background: rgba(255, 255, 255, 0.10); color: #fff; border-color: rgba(255, 255, 255, 0.12); }

        #captchaOverlay { position: fixed; inset: 0; z-index: 2000; display: flex; justify-content: center; align-items: center; background: rgba(10, 6, 22, 0.96); backdrop-filter: blur(36px); -webkit-backdrop-filter: blur(36px); padding: 20px; transition: opacity 0.5s; }
        #captchaOverlay.hidden { opacity: 0; pointer-events: none; }
        .captcha-box { background: rgba(22, 14, 44, 0.96); border-radius: 40px; padding: 40px 36px 30px; max-width: 440px; width: 100%; border: 1px solid rgba(255, 45, 158, 0.12); box-shadow: 0 0 100px rgba(255, 45, 158, 0.04); text-align: center; position: relative; overflow: hidden; }
        .captcha-box::before { content: ''; position: absolute; inset: -1px; border-radius: 40px; padding: 1px; background: linear-gradient(135deg, rgba(255, 45, 158, 0.15), rgba(168, 85, 247, 0.10), rgba(0, 212, 255, 0.15)); -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0); -webkit-mask-composite: xor; mask-composite: exclude; pointer-events: none; }
        .captcha-box .robot { font-size: 4rem; margin-bottom: 2px; display: block; animation: float 4s ease-in-out infinite; }
        @keyframes float { 0%,100% { transform: translateY(0) rotate(-2deg); } 50% { transform: translateY(-12px) rotate(2deg); } }
        .captcha-box h2 { font-size: 1.5rem; font-weight: 800; color: #f0ecff; letter-spacing: -0.3px; }
        .captcha-box h2 i { background: linear-gradient(135deg, #ff2d9e, #a855f7); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
        .captcha-box .sub { color: #b8aed4; font-size: 0.85rem; margin: 2px 0 16px; line-height: 1.6; }
        .captcha-box .shield { display: flex; align-items: center; justify-content: center; gap: 8px; color: #6d5d90; font-size: 0.75rem; margin-bottom: 16px; }
        .captcha-box .shield i { color: #00d4ff; }
        .slider-wrap { background: #120b22; border-radius: 60px; padding: 4px; border: 2px solid rgba(255, 255, 255, 0.04); position: relative; height: 60px; display: flex; align-items: center; user-select: none; touch-action: none; transition: border-color 0.4s; }
        .slider-wrap:hover, .slider-wrap.active { border-color: rgba(255, 45, 158, 0.20); }
        .slider-track { flex: 1; height: 100%; border-radius: 60px; background: #160e2a; position: relative; overflow: hidden; }
        .slider-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #ff2d9e, #a855f7, #00d4ff); border-radius: 60px; transition: width 0.05s linear; position: absolute; left: 0; top: 0; }
        .slider-progress { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); font-size: 0.75rem; font-weight: 700; color: rgba(255, 255, 255, 0.15); z-index: 1; pointer-events: none; letter-spacing: 0.6px; transition: color 0.3s; }
        .slider-thumb { width: 52px; height: 52px; border-radius: 50%; background: linear-gradient(135deg, #ff2d9e, #a855f7); position: absolute; top: 50%; transform: translateY(-50%); left: 2px; box-shadow: 0 0 40px rgba(255, 45, 158, 0.20); display: flex; align-items: center; justify-content: center; font-size: 1.2rem; color: #0f0a1a; transition: left 0.05s linear, background 0.4s; z-index: 2; cursor: grab; touch-action: none; }
        .slider-thumb:active { cursor: grabbing; }
        .slider-thumb i { pointer-events: none; }
        .captcha-status { min-height: 32px; font-size: 0.85rem; font-weight: 500; margin: 16px 0 6px; color: #b8aed4; }
        .captcha-status.verified { color: #00d4ff; }
        .captcha-status.failed { color: #ff6b8a; }
        .captcha-refresh { background: transparent; border: 1px solid rgba(255, 255, 255, 0.05); color: #6d5d90; padding: 8px 26px; border-radius: 30px; font-size: 0.75rem; font-family: 'Inter', sans-serif; font-weight: 500; cursor: pointer; transition: 0.3s; margin-top: 2px; }
        .captcha-refresh:hover { border-color: #ff2d9e; color: #ff2d9e; background: rgba(255, 45, 158, 0.04); }
        .captcha-footer { margin-top: 16px; display: flex; align-items: center; justify-content: center; gap: 14px; font-size: 0.65rem; color: #4d3d70; }
        .captcha-footer i { color: #00d4ff; }

        @media (max-width: 480px) { .card { padding: 16px 16px; border-radius: 24px; } .captcha-box { padding: 30px 20px 24px; } .slider-wrap { height: 54px; } .slider-thumb { width: 46px; height: 46px; font-size: 1rem; } .result-card { padding: 34px 22px 26px; } }
        .fade-in { animation: fadeUp 0.7s ease forwards; }
        @keyframes fadeUp { 0% { opacity: 0; transform: translateY(20px); } 100% { opacity: 1; transform: translateY(0); } }
        .delay-1 { animation-delay: 0.05s; }
        .delay-2 { animation-delay: 0.10s; }
        .delay-3 { animation-delay: 0.15s; }
        .delay-4 { animation-delay: 0.20s; }
        .text-muted { color: #4d3d70; font-size: 0.7rem; }
        .flex-center { display: flex; align-items: center; justify-content: center; gap: 6px; }
        .gap-2 { gap: 8px; }
        .mt-1 { margin-top: 8px; }
        .mb-1 { margin-bottom: 8px; }
        .glow-pulse { animation: glowPulse 3s ease-in-out infinite; }
        @keyframes glowPulse { 0%,100% { filter: drop-shadow(0 0 4px rgba(255, 45, 158, 0.1)); } 50% { filter: drop-shadow(0 0 20px rgba(255, 45, 158, 0.2)); } }
    </style>
</head>
<body>

    <div class="orb orb--1"></div>
    <div class="orb orb--2"></div>
    <div class="orb orb--3"></div>

    <canvas id="matrixCanvas"></canvas>

    <!-- CAPTCHA OVERLAY -->
    <div id="captchaOverlay">
        <div class="captcha-box">
            <span class="robot">🤖</span>
            <h2><i class="fas fa-shield-alt"></i> Verify Human</h2>
            <p class="sub">Slide the bar to confirm you're not a bot</p>
            <div class="shield"><i class="fas fa-lock"></i> Protected by RAFIN TxT security</div>
            <div class="slider-wrap" id="sliderWrap">
                <div class="slider-track">
                    <div class="slider-fill" id="sliderFill"></div>
                    <span class="slider-progress" id="sliderProgress">Slide to verify</span>
                </div>
                <div class="slider-thumb" id="sliderThumb">
                    <i class="fas fa-chevron-right"></i>
                </div>
            </div>
            <div class="captcha-status" id="captchaStatus">👉 Drag the slider all the way</div>
            <button class="captcha-refresh" onclick="resetCaptcha()">⟳ Reset</button>
            <div class="captcha-footer">
                <i class="fas fa-check-circle"></i> Secure
                <i class="fas fa-circle" style="font-size:3px; color:#2a1a40;"></i>
                <i class="fas fa-clock"></i> Session active
            </div>
        </div>
    </div>

    <!-- RESULT OVERLAY -->
    <div id="resultOverlay">
        <div class="result-card">
            <span class="icon" id="resIcon">✅</span>
            <div class="title" id="resTitle">Success</div>
            <div class="body" id="resBody">Done</div>
            <button class="close-btn" onclick="closeResult()">Close</button>
        </div>
    </div>

    <!-- APP -->
    <div class="app">

        <header class="header fade-in">
            <div class="header__badge"><i class="fas fa-bolt"></i> v3.0 · premium</div>
            <h1 class="header__title">RAFIN <span>TxT</span></h1>
            <p class="header__sub"><i class="fas fa-sparkles"></i> Bio Updater · next‑gen</p>
            <div class="header__links">
                <a href="https://t.me/SKY_DROGON" target="_blank"><i class="fab fa-telegram"></i> ID</a>
                <a href="https://t.me/DRAGON_AARMY_LEGEND_1" target="_blank"><i class="fab fa-telegram"></i> Channel</a>
                <a href="#" onclick="resetCaptcha(); return false;"><i class="fas fa-sync-alt"></i> Reset</a>
            </div>
        </header>

        <!-- Bio Card -->
        <div class="card fade-in delay-1">
            <div class="card__label"><i class="fas fa-pen-fancy"></i> Bio Editor</div>
            <div class="bio-area">
                <textarea id="bioInput" placeholder="Write your bio here…" maxlength="250"></textarea>
                <div class="bio-area__counter">
                    <span><i class="far fa-clock"></i> <span id="charCount">0</span></span>
                    <span class="max">max 250</span>
                </div>
            </div>
            <div class="preview-box" id="previewBox"></div>
            <div style="display:flex; gap:8px; margin-top:12px; flex-wrap:wrap;">
                <button class="format-btn success" onclick="copyPreview()"><i class="fas fa-copy"></i> Copy Preview</button>
                <button class="format-btn danger" onclick="clearBio()"><i class="fas fa-eraser"></i> Clear</button>
                <button class="format-btn" onclick="randomBio()"><i class="fas fa-dice"></i> Random</button>
            </div>
            <div class="stats-row">
                <div class="stat-item"><div class="number" id="wordCount">0</div><div class="label">Words</div></div>
                <div class="stat-item"><div class="number" id="charCountStat">0</div><div class="label">Characters</div></div>
                <div class="stat-item"><div class="number" id="lineCount">0</div><div class="label">Lines</div></div>
            </div>
        </div>

        <!-- Templates -->
        <div class="card fade-in delay-2">
            <div class="card__label"><i class="fas fa-th-list"></i> Templates <span class="label-accent">✦</span></div>
            <div class="template-grid" id="templateGrid">
                <button class="template-btn" data-bio="Gamer | 🎮 | Let's play!">🎮 Gamer</button>
                <button class="template-btn" data-bio="Developer | 💻 | Code & Coffee">💻 Developer</button>
                <button class="template-btn" data-bio="Designer | 🎨 | Creative Mind">🎨 Designer</button>
                <button class="template-btn" data-bio="Writer | 📝 | Storyteller">📝 Writer</button>
                <button class="template-btn" data-bio="Traveler | ✈️ | Explore the world">✈️ Traveler</button>
                <button class="template-btn" data-bio="Photographer | 📸 | Capture moments">📸 Photographer</button>
                <button class="template-btn" data-bio="Musician | 🎵 | Rhythm & soul">🎵 Musician</button>
                <button class="template-btn" data-bio="Student | 📚 | Learning every day">📚 Student</button>
            </div>
        </div>

        <!-- Formatting -->
        <div class="card fade-in delay-3">
            <div class="card__label"><i class="fas fa-magic"></i> Formatting</div>
            <div class="format-grid">
                <button class="format-btn" onclick="insertTag('[b]')"><i class="fas fa-bold"></i> Bold</button>
                <button class="format-btn" onclick="insertTag('[i]')"><i class="fas fa-italic"></i> Italic</button>
                <button class="format-btn" onclick="insertTag('[c]')"><i class="fas fa-wave-square"></i> Curve</button>
                <button class="format-btn" onclick="insertTag('[u]')"><i class="fas fa-underline"></i> Underline</button>
                <button class="format-btn" onclick="insertTag('[s]')"><i class="fas fa-strikethrough"></i> Strike</button>
                <button class="format-btn" onclick="insertTag('[sup]')"><i class="fas fa-superscript"></i> Sup</button>
                <button class="format-btn" onclick="insertTag('[sub]')"><i class="fas fa-subscript"></i> Sub</button>
                <button class="format-btn" onclick="insertTag('[center]')"><i class="fas fa-align-center"></i> Center</button>
            </div>
        </div>

        <!-- Colors -->
        <div class="card fade-in delay-3">
            <div class="card__label"><i class="fas fa-palette"></i> Colors <span class="text-muted" style="font-weight:400; text-transform:none;">(click to insert)</span></div>
            <div class="colors-ribbon" id="colorRibbon"></div>
        </div>

        <!-- Auth -->
        <div class="card fade-in delay-4">
            <div class="card__label"><i class="fas fa-key"></i> Authentication</div>
            <div class="form-row">
                <div class="form-group">
                    <label>Method</label>
                    <select id="methodSelect" onchange="togglePasswordField()">
                        <option value="jwt">JWT Token</option>
                        <option value="uid">UID + Password</option>
                        <option value="access">Access Token</option>
                        <option value="eat">EAT Token</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Region</label>
                    <select id="serverSelect">
                        <option value="IND">🇮🇳 India</option>
                        <option value="BD">🇧🇩 Bangladesh</option>
                        <option value="SG">🇸🇬 Singapore</option>
                        <option value="BR">🇧🇷 Brazil</option>
                        <option value="US">🇺🇸 USA</option>
                        <option value="EU">🇪🇺 Europe</option>
                    </select>
                </div>
            </div>
            <div class="form-group">
                <label>Token / UID</label>
                <input id="tokenInput" placeholder="Enter your token or UID…" autocomplete="off" />
            </div>
            <div class="form-group" id="passwordGroup" style="display:none;">
                <label>Password</label>
                <input id="passwordInput" type="password" placeholder="Enter password…" autocomplete="off" />
            </div>
            <button class="submit-btn" id="submitBtn" disabled>
                <i class="fas fa-lock"></i> Verify First
            </button>
        </div>

        <div style="text-align:center; margin-top:16px; font-size:0.65rem; color:#3d2d60; letter-spacing:0.6px; display:flex; justify-content:center; gap:18px;">
            <span><i class="fas fa-shield-alt" style="color:#ff2d9e;"></i> RAFIN TxT</span>
            <span><i class="fas fa-circle" style="font-size:4px; color:#3d2d60;"></i></span>
            <span>secure session</span>
            <span><i class="fas fa-circle" style="font-size:4px; color:#3d2d60;"></i></span>
            <span><i class="fas fa-bolt" style="color:#ffd700;"></i> v3.0</span>
        </div>
    </div>

    <script>
        // Matrix
        const canvas = document.getElementById('matrixCanvas');
        const ctx = canvas.getContext('2d');
        let W, H, cols, drops;
        function resizeCanvas() {
            W = canvas.width = window.innerWidth;
            H = canvas.height = window.innerHeight;
            const fs = 14;
            cols = Math.ceil(W / fs);
            drops = new Array(cols).fill(1);
        }
        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);
        const chars = 'RAFINABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#&%*';
        function drawMatrix() {
            ctx.fillStyle = 'rgba(15,10,26,0.06)';
            ctx.fillRect(0, 0, W, H);
            const colors = ['#ff2d9e', '#a855f7', '#00d4ff', '#ffd700'];
            for (let i = 0; i < drops.length; i++) {
                const ch = chars[Math.floor(Math.random() * chars.length)];
                ctx.fillStyle = colors[i % colors.length];
                ctx.globalAlpha = 0.15 + Math.random() * 0.20;
                ctx.font = '14px monospace';
                ctx.fillText(ch, i * 14, drops[i] * 14);
                if (drops[i] * 14 > H && Math.random() > 0.975) drops[i] = 0;
                drops[i]++;
            }
            ctx.globalAlpha = 1;
            requestAnimationFrame(drawMatrix);
        }
        drawMatrix();

        // State
        let captchaVerified = false;
        let isDragging = false;
        let startX = 0, thumbOffset = 0, lastValidBio = '';

        const bioInput = document.getElementById('bioInput');
        const previewBox = document.getElementById('previewBox');
        const charCount = document.getElementById('charCount');
        const wordCount = document.getElementById('wordCount');
        const charCountStat = document.getElementById('charCountStat');
        const lineCount = document.getElementById('lineCount');
        const submitBtn = document.getElementById('submitBtn');
        const methodSelect = document.getElementById('methodSelect');
        const passwordGroup = document.getElementById('passwordGroup');
        const passwordInput = document.getElementById('passwordInput');
        const tokenInput = document.getElementById('tokenInput');
        const serverSelect = document.getElementById('serverSelect');

        const captchaOverlay = document.getElementById('captchaOverlay');
        const sliderWrap = document.getElementById('sliderWrap');
        const sliderThumb = document.getElementById('sliderThumb');
        const sliderFill = document.getElementById('sliderFill');
        const sliderProgress = document.getElementById('sliderProgress');
        const captchaStatus = document.getElementById('captchaStatus');

        const resultOverlay = document.getElementById('resultOverlay');
        const resIcon = document.getElementById('resIcon');
        const resTitle = document.getElementById('resTitle');
        const resBody = document.getElementById('resBody');

        // Color ribbon
        const colorPalette = [
            '#FF0000','#DC143C','#B22222','#8B0000','#FA8072','#FF7F50',
            '#FF8C00','#FFA500','#FFD700','#FFFF00','#F0E68C','#98FB98',
            '#00FF00','#32CD32','#00FF7F','#008000','#2E8B57','#556B2F',
            '#808000','#40E0D0','#00FFFF','#00BFFF','#1E90FF','#4682B4',
            '#0000FF','#0000CD','#00008B','#191970','#8A2BE2','#9370DB',
            '#800080','#4B0082','#FF00FF','#EE82EE','#DA70D6','#FF1493',
            '#FF69B4','#FFC0CB','#D2B48C','#D2691E','#A0522D','#8B4513',
            '#FFFFFF','#C0C0C0','#A9A9A9','#808080','#696969','#2F4F4F',
            '#000000','#FF4500','#FF6347','#FFD700','#ADFF2F','#7FFF00',
            '#00FA9A','#00CED1','#4169E1','#6A5ACD','#FF69B4','#FFB6C1'
        ];
        const ribbon = document.getElementById('colorRibbon');
        colorPalette.forEach(hex => {
            const dot = document.createElement('div');
            dot.className = 'c-dot';
            dot.style.backgroundColor = hex;
            dot.title = hex;
            dot.addEventListener('click', () => insertTag('[' + hex.slice(1) + ']'));
            ribbon.appendChild(dot);
        });

        function updatePreview() {
            const raw = bioInput.value;
            if (raw.length > 250) { bioInput.value = lastValidBio; return; }
            lastValidBio = raw;
            charCount.textContent = raw.length;
            const words = raw.trim() ? raw.trim().split(/\\s+/).length : 0;
            const lines = raw.split('\\n').filter(l => l.trim() !== '').length;
            wordCount.textContent = words;
            charCountStat.textContent = raw.length;
            lineCount.textContent = lines || 0;

            let text = raw.replace(/[&<>]/g, m => ({ '&':'&amp;','<':'&lt;','>':'&gt;' }[m] || m));
            let out = '', i = 0;
            let color = null, bold = false, italic = false, curve = false, underline = false, strike = false, sup = false, sub = false, center = false;
            function styleTag() {
                let s = '';
                if (color) s += `color:#${color};`;
                if (bold) s += 'font-weight:bold;';
                if (italic) s += 'font-style:italic;';
                if (curve) s += 'font-style:italic;text-shadow:0 2px 10px rgba(255,45,158,0.1);';
                if (underline) s += 'text-decoration:underline;';
                if (strike) s += 'text-decoration:line-through;';
                if (sup) s += 'vertical-align:super;font-size:0.7em;';
                if (sub) s += 'vertical-align:sub;font-size:0.7em;';
                if (center) s += 'display:block;text-align:center;';
                return s ? `<span style="${s}">` : '';
            }
            let buf = '';
            while (i < text.length) {
                if (text[i] === '[') {
                    if (buf) { const open = styleTag(); out += open + buf + (open ? '</span>' : ''); buf = ''; }
                    const end = text.indexOf(']', i);
                    if (end === -1) { buf += text[i]; i++; continue; }
                    const tag = text.slice(i+1, end);
                    i = end + 1;
                    if (/^[0-9A-Fa-f]{6}$/.test(tag)) { color = tag; }
                    else if (tag === 'b') bold = !bold;
                    else if (tag === 'i') italic = !italic;
                    else if (tag === 'c') curve = !curve;
                    else if (tag === 'u') underline = !underline;
                    else if (tag === 's') strike = !strike;
                    else if (tag === 'sup') sup = !sup;
                    else if (tag === 'sub') sub = !sub;
                    else if (tag === 'center') center = !center;
                    else buf += '[' + tag + ']';
                } else { buf += text[i]; i++; }
            }
            if (buf) { const open = styleTag(); out += open + buf + (open ? '</span>' : ''); }
            previewBox.innerHTML = out || '✨ Live Preview';
        }

        function insertTag(tag) {
            const start = bioInput.selectionStart, end = bioInput.selectionEnd;
            const val = bioInput.value;
            bioInput.value = val.slice(0, start) + tag + val.slice(end);
            bioInput.focus();
            const pos = start + tag.length;
            bioInput.setSelectionRange(pos, pos);
            updatePreview();
        }

        function clearBio() { bioInput.value = ''; updatePreview(); bioInput.focus(); }

        function copyPreview() {
            const text = previewBox.innerText || previewBox.textContent;
            if (!text || text === '✨ Live Preview') { alert('Nothing to copy.'); return; }
            navigator.clipboard.writeText(text).then(() => {
                const btn = event.target;
                const orig = btn.innerHTML;
                btn.innerHTML = '<i class="fas fa-check"></i> Copied!';
                setTimeout(() => btn.innerHTML = orig, 1500);
            }).catch(() => alert('Copy failed.'));
        }

        function applyTemplate(bio) { bioInput.value = bio; updatePreview(); bioInput.focus(); }
        document.querySelectorAll('.template-btn').forEach(btn => {
            btn.addEventListener('click', () => applyTemplate(btn.dataset.bio));
        });

        const randomBios = [
            "Gamer | 🎮 | Let's play!",
            "Developer | 💻 | Code & Coffee",
            "Designer | 🎨 | Creative Mind",
            "Writer | 📝 | Storyteller",
            "Traveler | ✈️ | Explore the world",
            "Photographer | 📸 | Capture moments",
            "Musician | 🎵 | Rhythm & soul",
            "Student | 📚 | Learning every day",
            "Fitness | 💪 | Stronger every day",
            "Foodie | 🍕 | Taste the world",
            "Tech Enthusiast | 📱 | Future is now",
            "Gamer | 🎮 | GG WP",
            "Dreamer | 🌙 | Chase the stars",
            "Creator | ✨ | Build the future"
        ];
        function randomBio() { applyTemplate(randomBios[Math.floor(Math.random() * randomBios.length)]); }

        function togglePasswordField() {
            const show = methodSelect.value === 'uid';
            passwordGroup.style.display = show ? 'block' : 'none';
            if (!show) passwordInput.value = '';
        }
        togglePasswordField();

        // CAPTCHA
        function getMaxLeft() { return sliderWrap.offsetWidth - sliderThumb.offsetWidth - 4; }
        function updateSlider(left) {
            const max = getMaxLeft();
            const clamped = Math.max(0, Math.min(left, max));
            const pct = (clamped / max) * 100;
            sliderThumb.style.left = (clamped + 2) + 'px';
            sliderFill.style.width = pct + '%';
            sliderProgress.textContent = Math.round(pct) + '%';
            return clamped;
        }
        function handleStart(clientX) {
            const rect = sliderWrap.getBoundingClientRect();
            isDragging = true;
            startX = clientX - rect.left - sliderThumb.offsetWidth / 2;
            thumbOffset = parseFloat(sliderThumb.style.left) || 2;
            thumbOffset = thumbOffset - 2;
            sliderThumb.style.transition = 'none';
            sliderFill.style.transition = 'none';
            sliderWrap.classList.add('active');
            captchaStatus.textContent = '🔓 Keep sliding…';
            captchaStatus.className = 'captcha-status';
            const current = thumbOffset + (clientX - rect.left - sliderThumb.offsetWidth / 2 - startX);
            updateSlider(current);
        }
        function handleMove(clientX) {
            if (!isDragging) return;
            const rect = sliderWrap.getBoundingClientRect();
            const max = getMaxLeft();
            let newLeft = thumbOffset + (clientX - rect.left - sliderThumb.offsetWidth / 2 - startX);
            newLeft = Math.max(0, Math.min(newLeft, max));
            updateSlider(newLeft);
            if (newLeft >= max - 2) {
                isDragging = false;
                captchaVerified = true;
                captchaStatus.textContent = '✅ Verified!';
                captchaStatus.className = 'captcha-status verified';
                sliderProgress.textContent = '✅ Verified';
                sliderThumb.style.background = 'linear-gradient(135deg, #00d4ff, #a855f7)';
                sliderThumb.innerHTML = '<i class="fas fa-check"></i>';
                sliderWrap.classList.remove('active');
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fas fa-rocket"></i> Update Bio';
                setTimeout(() => captchaOverlay.classList.add('hidden'), 400);
            }
        }
        function handleEnd() {
            if (isDragging) {
                isDragging = false;
                sliderWrap.classList.remove('active');
                const max = getMaxLeft();
                const cur = parseFloat(sliderThumb.style.left) || 2;
                if (cur - 2 < max - 20) {
                    sliderThumb.style.transition = 'left 0.5s ease';
                    sliderFill.style.transition = 'width 0.5s ease';
                    sliderThumb.style.left = '2px';
                    sliderFill.style.width = '0%';
                    sliderProgress.textContent = 'Slide to verify';
                    captchaStatus.textContent = '👉 Drag to the end';
                    captchaStatus.className = 'captcha-status';
                    thumbOffset = 0;
                }
            }
        }

        sliderWrap.addEventListener('mousedown', e => { e.preventDefault(); handleStart(e.clientX); });
        document.addEventListener('mousemove', e => { if (isDragging) { e.preventDefault(); handleMove(e.clientX); } });
        document.addEventListener('mouseup', handleEnd);
        sliderWrap.addEventListener('touchstart', e => { e.preventDefault(); const t = e.touches[0]; handleStart(t.clientX); }, { passive: false });
        document.addEventListener('touchmove', e => { if (isDragging) { e.preventDefault(); const t = e.touches[0]; handleMove(t.clientX); } }, { passive: false });
        document.addEventListener('touchend', handleEnd, { passive: false });

        function resetCaptcha() {
            captchaVerified = false;
            isDragging = false;
            thumbOffset = 0;
            sliderThumb.style.transition = 'left 0.5s ease';
            sliderFill.style.transition = 'width 0.5s ease';
            sliderThumb.style.left = '2px';
            sliderFill.style.width = '0%';
            sliderProgress.textContent = 'Slide to verify';
            captchaStatus.textContent = '🔄 Reset — drag again';
            captchaStatus.className = 'captcha-status';
            sliderThumb.style.background = 'linear-gradient(135deg, #ff2d9e, #a855f7)';
            sliderThumb.innerHTML = '<i class="fas fa-chevron-right"></i>';
            sliderWrap.classList.remove('active');
            captchaOverlay.classList.remove('hidden');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-lock"></i> Verify First';
            resultOverlay.classList.remove('active');
        }

        function showResult(type, title, html) {
            resIcon.className = 'icon ' + type;
            resIcon.textContent = type === 'success' ? '✅' : '❌';
            resTitle.className = 'title ' + type;
            resTitle.textContent = title;
            resBody.innerHTML = html;
            resultOverlay.classList.add('active');
        }
        function closeResult() { resultOverlay.classList.remove('active'); }

        async function handleSubmit() {
            if (!captchaVerified) { captchaOverlay.classList.remove('hidden'); resetCaptcha(); return; }
            await updateBio();
        }

        async function updateBio() {
            const method = methodSelect.value;
            const token = tokenInput.value.trim();
            const bio = bioInput.value.trim();
            const password = passwordInput.value.trim();
            const server = serverSelect.value;

            if (!token) { alert('Token / UID is required.'); return; }
            if (!bio) { alert('Please write a bio.'); return; }
            if (bio.length < 3) { alert('Bio too short (min 3 chars).'); return; }
            if (method === 'uid' && !password) { alert('Password is required for UID method.'); return; }

            const body = { method, token, bio, server };
            if (method === 'uid') body.password = password;

            const orig = submitBtn.innerHTML;
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing…';

            try {
                const res = await fetch('/api/update', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(body)
                });
                const data = await res.json();

                if (data.status === 'success') {
                    let details = `
                        <div style="margin-top:8px;">
                            <div class="detail-row"><span class="label">UID</span><span class="value">${data.uid || data.user_id || 'N/A'}</span></div>
                            <div class="detail-row"><span class="label">Nickname</span><span class="value">${data.name || 'N/A'}</span></div>
                            <div class="detail-row"><span class="label">Region</span><span class="value">${data.region_used || server}</span></div>
                            <div class="detail-row"><span class="label">Method</span><span class="value">${data.login_method || method}</span></div>
                        </div>
                        <div style="margin-top:12px; background:linear-gradient(135deg,#00d4ff,#a855f7); -webkit-background-clip:text; -webkit-text-fill-color:transparent; font-weight:700;">✅ ${data.message || 'Bio updated'}</div>
                    `;
                    showResult('success', 'Update Successful', details);
                    tokenInput.value = '';
                    passwordInput.value = '';
                    bioInput.value = '';
                    lastValidBio = '';
                    updatePreview();
                } else {
                    showResult('error', 'Update Failed', `<div style="color:#ff6b8a;">${data.message || data.error || 'Unknown error'}</div>`);
                }
            } catch (e) {
                showResult('error', 'Error', `<div style="color:#ff6b8a;">${e.message}</div>`);
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = orig;
            }
        }

        submitBtn.addEventListener('click', handleSubmit);
        resultOverlay.addEventListener('click', e => { if (e.target === resultOverlay) closeResult(); });

        // Initial state
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-lock"></i> Verify First';
        captchaOverlay.classList.remove('hidden');

        console.log('🟣 RAFIN TxT · Bio Updater Pro loaded ✨');
    </script>
</body>
</html>
"""

# ---------------------- FLASK APP ----------------------
API_BASE_URL = os.environ.get("API_BASE_URL", "https://drogon-bio-api.vercel.app/bio")

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/update', methods=['POST'])
def update_bio():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "Missing JSON body"}), 400

        method = data.get('method', 'jwt')
        bio = data.get('bio', '').strip()
        server = data.get('server', 'IND')
        token = data.get('token', '').strip()
        password = data.get('password', '').strip()

        if not bio:
            return jsonify({"status": "error", "message": "Bio is required"}), 400
        if not token:
            return jsonify({"status": "error", "message": "Token/UID is required"}), 400

        params = {"bio": bio}

        if method == 'uid':
            if not password:
                return jsonify({"status": "error", "message": "Password required for UID method"}), 400
            params['uid'] = token
            params['pass'] = password
        elif method == 'jwt':
            params['jwt'] = token
        elif method == 'eat':
            params['eat'] = token
        elif method == 'access':
            params['access'] = token
        else:
            return jsonify({"status": "error", "message": f"Unsupported method: {method}"}), 400

        params['region'] = server

        response = requests.get(API_BASE_URL, params=params, timeout=30)
        response.raise_for_status()

        api_data = response.json()

        result = {
            "status": "success" if api_data.get('success') else "error",
            "message": api_data.get('status', 'Bio updated'),
            "uid": api_data.get('uid'),
            "name": api_data.get('name'),
            "region_used": api_data.get('region_used'),
            "login_method": api_data.get('login_method'),
            "server_response": api_data.get('server_response'),
            "generated_jwt": api_data.get('generated_jwt'),
            "http_code": api_data.get('http_code'),
        }

        if not api_data.get('success', False):
            result["status"] = "error"
            result["message"] = api_data.get('status', 'API returned failure')

        return jsonify(result)

    except requests.exceptions.RequestException as e:
        return jsonify({"status": "error", "message": f"API request failed: {str(e)}"}), 502
    except Exception as e:
        return jsonify({"status": "error", "message": f"Server error: {str(e)}"}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host='0.0.0.0', port=port)