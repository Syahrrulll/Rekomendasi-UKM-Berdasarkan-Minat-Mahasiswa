from flask import Blueprint, render_template, request, jsonify
from .models import UkmProfile, RecommendationLog, User
from . import db
from .nlp_engine import get_recommendations
from .data_seeder import seed_data

bp = Blueprint('main', __name__)

has_seeded = False

@bp.before_app_request
def before_first_request_func():
    global has_seeded
    if not has_seeded:
        seed_data()
        has_seeded = True

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/ukm')
def ukm_list():
    ukms = UkmProfile.query.all()
    return render_template('ukm_list.html', ukms=ukms)

@bp.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@bp.route('/recommend', methods=['POST'])
def recommend():
    interest_text = request.form.get('interest_text', '')
    if not interest_text:
        return render_template('index.html', error="Silakan masukkan minat Anda.")
    
    recommendations = get_recommendations(interest_text, top_k=3)
    
    # Catat log ke database secara anonim (tanpa user_id untuk demo)
    if recommendations:
        top_ukm_id = recommendations[0]['id']
        sim_score = recommendations[0]['similarity_score']
    else:
        top_ukm_id = None
        sim_score = 0.0

    log = RecommendationLog(
        input_interest=interest_text,
        top_recommended_ukm_id=top_ukm_id,
        similarity_score=sim_score
    )
    db.session.add(log)
    db.session.commit()
    
    return render_template('result.html', recommendations=recommendations, interest=interest_text)

# --- API Endpoints ---
@bp.route('/api/ukm', methods=['GET'])
def api_ukm():
    ukms = UkmProfile.query.all()
    return jsonify([
        {
            'id': u.id,
            'ukm_name': u.ukm_name,
            'category': u.category,
            'description': u.description
        } for u in ukms
    ])

@bp.route('/api/recommend', methods=['POST'])
def api_recommend():
    data = request.json
    if not data or 'interest_text' not in data:
        return jsonify({'status': 'error', 'message': 'interest_text is required'}), 400
        
    interest_text = data['interest_text']
    recommendations = get_recommendations(interest_text, top_k=3)
    
    return jsonify({
        'status': 'success',
        'data': recommendations
    })
