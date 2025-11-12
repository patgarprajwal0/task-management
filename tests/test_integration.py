"""
Integration Tests for Task Management API
Tests complete workflows and interactions
"""
import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app

class TestTaskWorkflow(unittest.TestCase):
    """Integration tests for complete task workflows"""
    
    def setUp(self):
        """Set up test client and clear tasks"""
        self.app = app.test_client()
        self.app.testing = True
        import app as app_module
        app_module.tasks.clear()
        app_module.task_id_counter = 1
    
    def test_complete_task_lifecycle(self):
        """Test complete lifecycle: create, update, complete, delete"""
        # Create a task
        create_response = self.app.post('/api/tasks',
                                       json={
                                           'title': 'Complete Task',
                                           'description': 'This is a complete task',
                                           'status': 'pending'
                                       })
        self.assertEqual(create_response.status_code, 201)
        task_data = create_response.get_json()
        task_id = task_data['id']
        
        # Verify task was created
        self.assertEqual(task_data['title'], 'Complete Task')
        self.assertEqual(task_data['status'], 'pending')
        
        # Update task to in_progress
        update_response = self.app.put(f'/api/tasks/{task_id}',
                                      json={'status': 'in_progress'})
        self.assertEqual(update_response.status_code, 200)
        updated_data = update_response.get_json()
        self.assertEqual(updated_data['status'], 'in_progress')
        
        # Complete the task
        complete_response = self.app.put(f'/api/tasks/{task_id}',
                                        json={'status': 'completed'})
        self.assertEqual(complete_response.status_code, 200)
        completed_data = complete_response.get_json()
        self.assertEqual(completed_data['status'], 'completed')
        
        # Verify in stats
        stats_response = self.app.get('/api/tasks/stats')
        stats = stats_response.get_json()
        self.assertEqual(stats['completed'], 1)
        self.assertEqual(stats['total'], 1)
        
        # Delete the task
        delete_response = self.app.delete(f'/api/tasks/{task_id}')
        self.assertEqual(delete_response.status_code, 200)
        
        # Verify deletion
        get_response = self.app.get(f'/api/tasks/{task_id}')
        self.assertEqual(get_response.status_code, 404)
    
    def test_multiple_tasks_management(self):
        """Test managing multiple tasks simultaneously"""
        # Create multiple tasks
        task_ids = []
        for i in range(5):
            response = self.app.post('/api/tasks',
                                    json={'title': f'Task {i+1}', 'status': 'pending'})
            task_ids.append(response.get_json()['id'])
        
        # Get all tasks
        response = self.app.get('/api/tasks')
        self.assertEqual(response.status_code, 200)
        all_tasks = response.get_json()
        self.assertEqual(len(all_tasks), 5)
        
        # Update some tasks
        self.app.put(f'/api/tasks/{task_ids[0]}', json={'status': 'in_progress'})
        self.app.put(f'/api/tasks/{task_ids[1]}', json={'status': 'completed'})
        self.app.put(f'/api/tasks/{task_ids[2]}', json={'status': 'completed'})
        
        # Check stats
        stats_response = self.app.get('/api/tasks/stats')
        stats = stats_response.get_json()
        self.assertEqual(stats['total'], 5)
        self.assertEqual(stats['pending'], 2)
        self.assertEqual(stats['in_progress'], 1)
        self.assertEqual(stats['completed'], 2)
        
        # Filter completed tasks
        completed_response = self.app.get('/api/tasks?status=completed')
        completed_tasks = completed_response.get_json()
        self.assertEqual(len(completed_tasks), 2)
    
    def test_error_handling_workflow(self):
        """Test error handling in various scenarios"""
        # Try to get non-existent task
        response = self.app.get('/api/tasks/999')
        self.assertEqual(response.status_code, 404)
        
        # Try to update non-existent task
        response = self.app.put('/api/tasks/999', json={'title': 'Updated'})
        self.assertEqual(response.status_code, 404)
        
        # Try to delete non-existent task
        response = self.app.delete('/api/tasks/999')
        self.assertEqual(response.status_code, 404)
        
        # Create a task
        create_response = self.app.post('/api/tasks', json={'title': 'Valid Task'})
        task_id = create_response.get_json()['id']
        
        # Try invalid status update
        response = self.app.put(f'/api/tasks/{task_id}',
                               json={'status': 'invalid'})
        self.assertEqual(response.status_code, 400)
        
        # Verify original task is still valid
        get_response = self.app.get(f'/api/tasks/{task_id}')
        self.assertEqual(get_response.status_code, 200)
    
    def test_concurrent_operations(self):
        """Test that operations work correctly when performed in sequence"""
        # Create tasks
        task1 = self.app.post('/api/tasks', json={'title': 'Task 1'}).get_json()
        task2 = self.app.post('/api/tasks', json={'title': 'Task 2'}).get_json()
        
        # Update both
        self.app.put(f'/api/tasks/{task1["id"]}', json={'status': 'in_progress'})
        self.app.put(f'/api/tasks/{task2["id"]}', json={'status': 'completed'})
        
        # Verify both updates
        updated_task1 = self.app.get(f'/api/tasks/{task1["id"]}').get_json()
        updated_task2 = self.app.get(f'/api/tasks/{task2["id"]}').get_json()
        
        self.assertEqual(updated_task1['status'], 'in_progress')
        self.assertEqual(updated_task2['status'], 'completed')
        
        # Delete one, verify the other still exists
        self.app.delete(f'/api/tasks/{task1["id"]}')
        
        response1 = self.app.get(f'/api/tasks/{task1["id"]}')
        response2 = self.app.get(f'/api/tasks/{task2["id"]}')
        
        self.assertEqual(response1.status_code, 404)
        self.assertEqual(response2.status_code, 200)

if __name__ == '__main__':
    unittest.main()

