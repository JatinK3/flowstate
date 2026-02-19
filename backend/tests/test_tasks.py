import unittest
import sys
import os
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from main import create_app
from database.db import db
from models.task_model import Task, TaskStatus

class TestTaskLogic(unittest.TestCase):
    def setUp(self):
        os.environ['TESTING'] = 'True'
        self.app = create_app()
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_draft_to_active(self):
        """ --SHOULD PASS """
        # Create draft
        res = self.client.post('/create', json={
            'title': 'Test Task',
            'description': 'Description'
        })
        self.assertEqual(res.status_code, 201)
        task_id = res.get_json()['id']

        # Update to active
        res = self.client.post(f'/task/{task_id}/activate')
        self.assertEqual(res.status_code, 200)

        with self.app.app_context():
            task = db.session.get(Task, task_id)
            self.assertEqual(task.status, TaskStatus.active)

    def test_invalid_transition(self):
        """ --SHOULD FAIL """
        # Create draft
        res = self.client.post('/create', json={
            'title': 'Jump Task',
            'description': 'Desc'
        })
        task_id = res.get_json()['id']

        # Try jumping to completed (Draft -> Completed is invalid)
        res = self.client.post(f'/task/{task_id}/complete')
        self.assertEqual(res.status_code, 400)
        self.assertIn('Invalid transition', res.get_json()['message'])

    def test_archive_immutable(self):
        """ --SHOULD FAIL """
        # Create active task to reach archive properly
        res = self.client.post('/create', json={'title': 'Archive Me', 'description': 'Desc'})
        task_id = res.get_json()['id']
        self.client.post(f'/task/{task_id}/activate')
        self.client.post(f'/task/{task_id}/complete')
        self.client.post(f'/task/{task_id}/archive')

        # Try to update archived task
        res = self.client.put(f'/update/{task_id}', json={'title': 'New Title'})
        self.assertEqual(res.status_code, 400) # Should fail

    def test_duplicate_title(self):
        """ --SHOULD FAIL """
        self.client.post('/create', json={'title': 'Navi', 'description': 'Hey'})
        res = self.client.post('/create', json={'title': 'Navi', 'description': 'Listen'})
        self.assertEqual(res.status_code, 400)
        self.assertIn('already exists', res.get_json()['message'])

    def test_delete_active_fails(self):
        """ --SHOULD FAIL """
        # Create draft
        res = self.client.post('/create', json={'title': 'Active Del', 'description': 'Desc'})
        task_id = res.get_json()['id']
        
        # Make active
        self.client.post(f'/task/{task_id}/activate')

        # Try delete
        res = self.client.delete(f'/delete/{task_id}')
        self.assertEqual(res.status_code, 400) # Should fail or be forbidden
        # Note: logic needs implementation in route

class TestTaskCRUD(unittest.TestCase):
    def setUp(self):
        os.environ['TESTING'] = 'True'
        self.app = create_app()
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_create_task_success(self):
        """ --SHOULD PASS """
        res = self.client.post('/create', json={'title': 'New Task', 'description': 'Desc'})
        self.assertEqual(res.status_code, 201)
        self.assertIn('id', res.get_json())

    def test_get_all_tasks(self):
        """ --SHOULD PASS """
        self.client.post('/create', json={'title': 'T1', 'description': 'D1'})
        self.client.post('/create', json={'title': 'T2', 'description': 'D2'})
        res = self.client.get('/tasks')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.get_json()), 2)

    def test_get_single_task(self):
        """ --SHOULD PASS """
        res = self.client.post('/create', json={'title': 'T1', 'description': 'D1'})
        task_id = res.get_json()['id']
        res = self.client.get(f'/task/{task_id}')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()['title'], 'T1')

    def test_update_task_details(self):
        """ --SHOULD PASS """
        res = self.client.post('/create', json={'title': 'Old Title', 'description': 'Old Desc'})
        task_id = res.get_json()['id']
        res = self.client.put(f'/update/{task_id}', json={'title': 'New Title'})
        self.assertEqual(res.status_code, 200)
        
        # Verify
        res = self.client.get(f'/task/{task_id}')
        self.assertEqual(res.get_json()['title'], 'New Title')
        self.assertEqual(res.get_json()['description'], 'Old Desc')

    def test_delete_draft_task(self):
        """ --SHOULD PASS """
        res = self.client.post('/create', json={'title': 'Delete Me', 'description': 'Desc'})
        task_id = res.get_json()['id']
        res = self.client.delete(f'/delete/{task_id}')
        self.assertEqual(res.status_code, 200)
        
        # Verify gone
        res = self.client.get(f'/task/{task_id}')
        self.assertEqual(res.status_code, 404)

    # Error Handling
    def test_get_task_not_found(self):
        """ --SHOULD FAIL """
        res = self.client.get('/task/9999')
        self.assertEqual(res.status_code, 404)

    def test_update_task_not_found(self):
        """ --SHOULD FAIL """
        res = self.client.put('/update/9999', json={'title': 'Ghost'})
        self.assertEqual(res.status_code, 404)

    def test_delete_task_not_found(self):
        """ --SHOULD FAIL """
        res = self.client.delete('/delete/9999')
        self.assertEqual(res.status_code, 404)

    # Input Validation
    def test_create_task_missing_fields(self):
        """ --SHOULD FAIL """
        # Missing title
        res = self.client.post('/create', json={'description': 'Desc'})
        self.assertEqual(res.status_code, 400)
        
    def test_create_task_invalid_status(self):
        """ --SHOULD PASS """
        # Task creation ignores status, always defaults to draft
        res = self.client.post('/create', json={'title': 'T', 'description': 'D', 'status': 'invalid_status'})
        self.assertEqual(res.status_code, 201)

class TestStateGranularity(unittest.TestCase):
    def setUp(self):
        os.environ['TESTING'] = 'True'
        self.app = create_app()
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_completed_at_null_before_completion(self):
        """ --SHOULD PASS """
        # Create draft
        res = self.client.post('/create', json={'title': 'T', 'description': 'D'})
        task_id = res.get_json()['id']
        
        # Check draft
        res = self.client.get(f'/task/{task_id}')
        self.assertIsNone(res.get_json().get('completed_at'))

        # Activate
        self.client.post(f'/task/{task_id}/activate')
        
        # Check active
        res = self.client.get(f'/task/{task_id}')
        self.assertIsNone(res.get_json().get('completed_at'))

    def test_complete_sets_completed_at(self):
        """ --SHOULD PASS """
        # Create and Activate
        res = self.client.post('/create', json={'title': 'T', 'description': 'D'})
        task_id = res.get_json()['id']
        self.client.post(f'/task/{task_id}/activate')

        # Complete
        res = self.client.post(f'/task/{task_id}/complete')
        self.assertEqual(res.status_code, 200)

        # Verify timestamp
        res = self.client.get(f'/task/{task_id}')
        self.assertIsNotNone(res.get_json().get('completed_at'))

    def test_cannot_complete_twice(self):
        """ --SHOULD FAIL """
        # Create, Activate, Complete
        res = self.client.post('/create', json={'title': 'T', 'description': 'D'})
        task_id = res.get_json()['id']
        self.client.post(f'/task/{task_id}/activate')
        self.client.post(f'/task/{task_id}/complete')

        # Try Complete again
        res = self.client.post(f'/task/{task_id}/complete')
        self.assertEqual(res.status_code, 400)
        self.assertIn('Invalid transition', res.get_json()['message'])

    def test_update_cannot_modify_status(self):
        """ --SHOULD FAIL """
        # Create Draft
        res = self.client.post('/create', json={'title': 'T', 'description': 'D'})
        task_id = res.get_json()['id']

        # Try to sneakily update status to 'completed' via update endpoint--SHOULD FAIL
        res = self.client.put(f'/update/{task_id}', json={'status': 'completed', 'title': 'Hacked Title'})
        
        # Update should FAIL because status is forbidden in update payload
        self.assertEqual(res.status_code, 400)

if __name__ == '__main__':
    unittest.main()
