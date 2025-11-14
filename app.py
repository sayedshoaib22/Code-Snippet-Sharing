from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
import os

app = Flask(__name__)
CORS(app)

# Storage
snippets = []
next_id = 1
DATA_FILE = 'snippets_data.json'

def load_data():
    """Load snippets from file"""
    global snippets, next_id
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                snippets.clear()
                snippets.extend(data.get('snippets', []))
                next_id = data.get('next_id', 1)
        except Exception as e:
            print(f"Error loading data: {e}")

def save_data():
    """Save snippets to file"""
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump({
                'snippets': snippets,
                'next_id': next_id
            }, f, indent=2)
    except Exception as e:
        print(f"Error saving data: {e}")

@app.route('/snippets', methods=['GET'])
def get_snippets():
    """Get all snippets sorted by creation time"""
    sorted_snippets = sorted(snippets, key=lambda x: x['created_at'], reverse=True)
    return jsonify(sorted_snippets)

@app.route('/snippets', methods=['POST'])
def create_snippet():
    """Create a new code snippet"""
    global next_id
    
    data = request.get_json()
    
    # Validation
    required_fields = ['author', 'title', 'language', 'code']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Create snippet
    snippet = {
        'id': next_id,
        'author': data['author'],
        'title': data['title'],
        'language': data['language'],
        'code': data['code'],
        'likes': 0,
        'created_at': datetime.now().isoformat()
    }
    
    snippets.append(snippet)
    next_id += 1
    save_data()
    
    return jsonify(snippet), 201

@app.route('/snippets/<int:snippet_id>/like', methods=['POST'])
def like_snippet(snippet_id):
    """Like a code snippet"""
    for snippet in snippets:
        if snippet['id'] == snippet_id:
            snippet['likes'] += 1
            save_data()
            return jsonify(snippet)
    
    return jsonify({'error': 'Snippet not found'}), 404

@app.route('/snippets/<int:snippet_id>', methods=['DELETE'])
def delete_snippet(snippet_id):
    """Delete a snippet"""
    global snippets
    snippets = [s for s in snippets if s['id'] != snippet_id]
    save_data()
    return jsonify({'message': 'Snippet deleted'}), 200

@app.route('/snippets/<int:snippet_id>', methods=['PUT'])
def update_snippet(snippet_id):
    """Update a snippet"""
    data = request.get_json()
    
    for snippet in snippets:
        if snippet['id'] == snippet_id:
            if 'title' in data:
                snippet['title'] = data['title']
            if 'code' in data:
                snippet['code'] = data['code']
            if 'language' in data:
                snippet['language'] = data['language']
            save_data()
            return jsonify(snippet)
    
    return jsonify({'error': 'Snippet not found'}), 404

@app.route('/snippets/language/<language>', methods=['GET'])
def get_snippets_by_language(language):
    """Get snippets filtered by language"""
    filtered = [s for s in snippets if s['language'].lower() == language.lower()]
    return jsonify(filtered)

@app.route('/snippets/search', methods=['GET'])
def search_snippets():
    """Search snippets by title or code"""
    query = request.args.get('q', '').lower()
    
    if not query:
        return jsonify([])
    
    results = [
        s for s in snippets 
        if query in s['title'].lower() or query in s['code'].lower()
    ]
    return jsonify(results)

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get statistics about snippets"""
    stats = {
        'total_snippets': len(snippets),
        'total_likes': sum(s['likes'] for s in snippets),
        'languages': list(set(s['language'] for s in snippets)),
        'top_snippets': sorted(snippets, key=lambda x: x['likes'], reverse=True)[:5]
    }
    return jsonify(stats)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'total_snippets': len(snippets),
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    load_data()
    print("=" * 60)
    print("💻 CodeShare API Server")
    print("=" * 60)
    print("Server running on: http://localhost:5000")
    print("\nAvailable Endpoints:")
    print("  GET    /snippets              - Get all snippets")
    print("  POST   /snippets              - Create new snippet")
    print("  GET    /snippets/:id          - Get specific snippet")
    print("  PUT    /snippets/:id          - Update snippet")
    print("  DELETE /snippets/:id          - Delete snippet")
    print("  POST   /snippets/:id/like     - Like a snippet")
    print("  GET    /snippets/language/:lang - Filter by language")
    print("  GET    /snippets/search?q=... - Search snippets")
    print("  GET    /stats                 - Get statistics")
    print("  GET    /health                - Health check")
    print("=" * 60)
    app.run(debug=True, port=5000)