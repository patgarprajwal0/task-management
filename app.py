"""
Main Flask Application
A simple REST API for managing tasks
"""
from flask import Flask, request, jsonify
from datetime import datetime
import os

app = Flask(__name__)

# In-memory storage (for demo purposes)
tasks = []
task_id_counter = 1

class Task:
    """Task model"""
    def __init__(self, title, description, status="pending"):
        global task_id_counter
        self.id = task_id_counter
        task_id_counter += 1
        self.title = title
        self.description = description
        self.status = status
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        'message': 'Task Management API',
        'version': '1.0.0',
        'status': 'running'
    }), 200

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks"""
    status_filter = request.args.get('status')
    if status_filter:
        filtered_tasks = [task.to_dict() for task in tasks if task.status == status_filter]
        return jsonify(filtered_tasks), 200
    return jsonify([task.to_dict() for task in tasks]), 200

@app.route('/api/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Get a specific task by ID"""
    task = next((t for t in tasks if t.id == task_id), None)
    if task:
        return jsonify(task.to_dict()), 200
    return jsonify({'error': 'Task not found'}), 404

@app.route('/api/tasks', methods=['POST'])
def create_task():
    """Create a new task"""
    data = request.get_json()
    
    if not data or not data.get('title'):
        return jsonify({'error': 'Title is required'}), 400
    
    task = Task(
        title=data.get('title'),
        description=data.get('description', ''),
        status=data.get('status', 'pending')
    )
    tasks.append(task)
    return jsonify(task.to_dict()), 201

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Update an existing task"""
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    data = request.get_json()
    if data.get('title'):
        task.title = data['title']
    if data.get('description') is not None:
        task.description = data['description']
    if data.get('status'):
        if data['status'] not in ['pending', 'in_progress', 'completed']:
            return jsonify({'error': 'Invalid status. Must be: pending, in_progress, or completed'}), 400
        task.status = data['status']
    
    task.updated_at = datetime.now().isoformat()
    return jsonify(task.to_dict()), 200

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task"""
    global tasks
    task = next((t for t in tasks if t.id == task_id), None)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    tasks = [t for t in tasks if t.id != task_id]
    return jsonify({'message': 'Task deleted successfully'}), 200

@app.route('/api/tasks/stats', methods=['GET'])
def get_stats():
    """Get statistics about tasks"""
    total = len(tasks)
    pending = len([t for t in tasks if t.status == 'pending'])
    in_progress = len([t for t in tasks if t.status == 'in_progress'])
    completed = len([t for t in tasks if t.status == 'completed'])
    
    return jsonify({
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'completed': completed
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

