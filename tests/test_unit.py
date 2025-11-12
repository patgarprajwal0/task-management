"""
Unit Tests for Task Management API
Tests individual components and functions
"""
import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import Task, app

class TestTaskModel(unittest.TestCase):
    """Test the Task model"""
    
    def setUp(self):
        """Reset task counter before each test"""
        import app
        app.task_id_counter = 1
    
    def test_task_creation(self):
        """Test creating a task"""
        task = Task("Test Task", "Test Description", "pending")
        self.assertEqual(task.title, "Test Task")
        self.assertEqual(task.description, "Test Description")
        self.assertEqual(task.status, "pending")
        self.assertEqual(task.id, 1)
    
    def test_task_to_dict(self):
        """Test task conversion to dictionary"""
        task = Task("Test Task", "Test Description", "pending")
        task_dict = task.to_dict()
        
        self.assertIn('id', task_dict)
        self.assertIn('title', task_dict)
        self.assertIn('description', task_dict)
        self.assertIn('status', task_dict)
        self.assertIn('created_at', task_dict)
        self.assertIn('updated_at', task_dict)
        self.assertEqual(task_dict['title'], "Test Task")
    
    def test_task_id_increment(self):
        """Test that task IDs increment correctly"""
        task1 = Task("Task 1", "Description 1")
        task2 = Task("Task 2", "Description 2")
        
        self.assertEqual(task1.id, 1)
        self.assertEqual(task2.id, 2)

class TestAppRoutes(unittest.TestCase):
    """Test Flask application routes"""
    
    def setUp(self):
        """Set up test client and clear tasks"""
        self.app = app.test_client()
        self.app.testing = True
        import app as app_module
        app_module.tasks.clear()
        app_module.task_id_counter = 1
    
    def test_home_endpoint(self):
        """Test home/health check endpoint"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('message', data)
        self.assertIn('status', data)
        self.assertEqual(data['status'], 'running')
    
    def test_get_tasks_empty(self):
        """Test getting tasks when list is empty"""
        response = self.app.get('/api/tasks')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data, [])
    
    def test_create_task(self):
        """Test creating a new task"""
        response = self.app.post('/api/tasks',
                                json={'title': 'New Task', 'description': 'Task description'})
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data['title'], 'New Task')
        self.assertEqual(data['description'], 'Task description')
        self.assertEqual(data['status'], 'pending')
        self.assertIn('id', data)
    
    def test_create_task_missing_title(self):
        """Test creating task without title"""
        response = self.app.post('/api/tasks', json={'description': 'No title'})
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)
    
    def test_get_task_by_id(self):
        """Test getting a specific task"""
        # Create a task first
        create_response = self.app.post('/api/tasks',
                                       json={'title': 'Test Task', 'description': 'Test'})
        task_id = create_response.get_json()['id']
        
        # Get the task
        response = self.app.get(f'/api/tasks/{task_id}')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['title'], 'Test Task')
    
    def test_get_task_not_found(self):
        """Test getting non-existent task"""
        response = self.app.get('/api/tasks/999')
        self.assertEqual(response.status_code, 404)
        data = response.get_json()
        self.assertIn('error', data)
    
    def test_update_task(self):
        """Test updating a task"""
        # Create a task
        create_response = self.app.post('/api/tasks',
                                       json={'title': 'Original', 'description': 'Original desc'})
        task_id = create_response.get_json()['id']
        
        # Update the task
        response = self.app.put(f'/api/tasks/{task_id}',
                               json={'title': 'Updated', 'status': 'completed'})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['title'], 'Updated')
        self.assertEqual(data['status'], 'completed')
    
    def test_update_task_invalid_status(self):
        """Test updating task with invalid status"""
        # Create a task
        create_response = self.app.post('/api/tasks',
                                       json={'title': 'Test Task'})
        task_id = create_response.get_json()['id']
        
        # Try to update with invalid status
        response = self.app.put(f'/api/tasks/{task_id}',
                               json={'status': 'invalid_status'})
        self.assertEqual(response.status_code, 400)
    
    def test_delete_task(self):
        """Test deleting a task"""
        # Create a task
        create_response = self.app.post('/api/tasks',
                                       json={'title': 'To Delete'})
        task_id = create_response.get_json()['id']
        
        # Delete the task
        response = self.app.delete(f'/api/tasks/{task_id}')
        self.assertEqual(response.status_code, 200)
        
        # Verify it's deleted
        get_response = self.app.get(f'/api/tasks/{task_id}')
        self.assertEqual(get_response.status_code, 404)
    
    def test_get_tasks_with_status_filter(self):
        """Test filtering tasks by status"""
        # Create tasks with different statuses
        self.app.post('/api/tasks', json={'title': 'Task 1', 'status': 'pending'})
        self.app.post('/api/tasks', json={'title': 'Task 2', 'status': 'completed'})
        self.app.post('/api/tasks', json={'title': 'Task 3', 'status': 'pending'})
        
        # Filter by pending
        response = self.app.get('/api/tasks?status=pending')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(len(data), 2)
        self.assertTrue(all(task['status'] == 'pending' for task in data))
    
    def test_get_stats(self):
        """Test getting task statistics"""
        # Create tasks with different statuses
        self.app.post('/api/tasks', json={'title': 'Task 1', 'status': 'pending'})
        self.app.post('/api/tasks', json={'title': 'Task 2', 'status': 'in_progress'})
        self.app.post('/api/tasks', json={'title': 'Task 3', 'status': 'completed'})
        self.app.post('/api/tasks', json={'title': 'Task 4', 'status': 'completed'})
        
        response = self.app.get('/api/tasks/stats')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['total'], 4)
        self.assertEqual(data['pending'], 1)
        self.assertEqual(data['in_progress'], 1)
        self.assertEqual(data['completed'], 2)

if __name__ == '__main__':
    unittest.main()

