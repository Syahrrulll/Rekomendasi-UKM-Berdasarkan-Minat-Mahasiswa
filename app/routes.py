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
    from sqlalchemy import func
    
    # Menghitung total akses secara real-time dari database log
    total_akses = RecommendationLog.query.count()
    
    # Mengambil UKM paling sering direkomendasikan
    popular = db.session.query(
        RecommendationLog.top_recommended_ukm_id, 
        func.count(RecommendationLog.id).label('count')
    ).group_by(RecommendationLog.top_recommended_ukm_id).order_by(db.text('count DESC')).first()
    
    popular_ukm_name = "Belum Ada Data"
    if popular and popular.top_recommended_ukm_id:
        ukm = UkmProfile.query.get(popular.top_recommended_ukm_id)
        if ukm:
            popular_ukm_name = ukm.ukm_name

    return render_template('dashboard.html', total_akses=total_akses, popular_ukm_name=popular_ukm_name)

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
    
    # Catat log ke database secara anonim (sama seperti rute lama)
    if recommendations:
        top_ukm_id = recommendations[0]['id']
        sim_score = recommendations[0]['similarity_score']
        
        new_log = RecommendationLog(
            input_interest=interest_text,
            top_recommended_ukm_id=top_ukm_id,
            similarity_score=sim_score
        )
        db.session.add(new_log)
        db.session.commit()
        
    return jsonify({'status': 'success', 'data': recommendations})

@bp.route('/api/chat', methods=['POST'])
def api_chat():
    from .gemini_service import generate_chat_response
    try:
        data = request.json
        user_message = data.get('message', '')
        ukm_data = data.get('ukm_data', [])
        user_input = data.get('user_input', '')
        
        if not user_message:
            return jsonify({'status': 'error', 'message': 'Pesan tidak boleh kosong'}), 400
            
        result = generate_chat_response(user_message, ukm_data, user_input)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
