from flask import Blueprint, request, jsonify
from services.task_service import TaskService
from schemas.task_schema import TaskCreate, TaskUpdate
from pydantic import ValidationError

task_bp = Blueprint('tasks', __name__)

@task_bp.route('/create', methods=['POST'])
def create():
    try:
        data = request.get_json()
        if not data:
             return {'status': 'error', 'message': 'No data provided'}, 400

        def process_item(item_data):
            try:
                payload = TaskCreate(**item_data)
                new_task = TaskService.create_task(payload)
                return {'status': 'ok', 'message': f'Task "{new_task.title}" created successfully', 'id': new_task.id}
            
            except ValidationError as ve:
                 return {'status': 'error', 'message': str(ve)}
            except ValueError as ve:
                 return {'status': 'error', 'message': str(ve)}
            except Exception as e:
                return {'status': 'error', 'message': str(e)}

        if isinstance(data, list):
            response = [process_item(item) for item in data]
            return jsonify(response), 201
        else:
            result = process_item(data)
            status_code = 201 if result['status'] == 'ok' else 400
            return jsonify(result), status_code

    except Exception as e:
        return {'status': 'error', 'message': str(e)}, 400


@task_bp.route('/update/<int:id>', methods=['PUT', 'POST']) # Allow POST for compatibility if needed, but standard is PUT
def update(id: int):
    try:
        data = request.get_json()
        
        # Validate input
        try:
             if data.get('status'):
                 return {'status': 'error', 'message': "Cannot change status directly!!"}, 400
             payload = TaskUpdate(**data)
        except ValidationError as ve:
             return {'status': 'error', 'message': str(ve)}, 400

        task, error = TaskService.update_task(id, payload)
        if error:
             return {'status': 'error', 'message': error}, 404

        return {'status': 'ok', 'message': 'Task updated successfully'}, 200

    except ValueError as ve: 
        return {'status': 'error', 'message': str(ve)}, 400
    except Exception as e:
        return {'status': 'error', 'message': str(e)}, 400

@task_bp.route('/task/<int:id>/activate', methods=['POST'])
def activate_task(id: int):
    try:
        task, error = TaskService.activate_task(id)
        if error:
             return {'status': 'error', 'message': error}, 404
             
        return {'status': 'ok', 'message': 'Task activated successfully'}, 200
    except ValueError as ve:
         return {'status': 'error', 'message': str(ve)}, 400
    except Exception as e:
         return {'status': 'error', 'message': str(e)}, 500

@task_bp.route('/task/<int:id>/complete', methods=['POST'])
def complete_task(id: int):
    try:
        task, error = TaskService.complete_task(id)
        if error:
             return {'status': 'error', 'message': error}, 404
             
        return {'status': 'ok', 'message': 'Task completed successfully'}, 200
    except ValueError as ve:
         return {'status': 'error', 'message': str(ve)}, 400
    except Exception as e:
         return {'status': 'error', 'message': str(e)}, 500

@task_bp.route('/task/<int:id>/archive', methods=['POST'])
def archive_task(id: int):
    try:
        task, error = TaskService.archive_task(id)
        if error:
             return {'status': 'error', 'message': error}, 404
             
        return {'status': 'ok', 'message': 'Task archived successfully'}, 200
    except ValueError as ve:
         return {'status': 'error', 'message': str(ve)}, 400
    except Exception as e:
         return {'status': 'error', 'message': str(e)}, 500


@task_bp.route('/tasks', methods=['GET'])
def listitems():
    try:
        tasks = TaskService.get_all_tasks()
        return jsonify([task.to_dict() for task in tasks]), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@task_bp.route('/task/<int:id>', methods=['GET'])
def listitem(id:int):
    try:
        task = TaskService.get_task_by_id(id)
        if not task:
            return jsonify({'status': 'error', 'message': 'item not found'}), 404
        
        return jsonify(task.to_dict()), 200
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@task_bp.route('/delete/<int:id>',methods=['DELETE'])
def deletetask(id:int):
    try:
        error = TaskService.delete_task(id)
        if error:
             if error == "Task not found":
                  return {"status":"error", "message":"item not found"}, 404
             # Fallback for other logical errors like "Cannot delete active"
             return {"status": "error", "message": error}, 400

        return {"status":"success", "message":"item deleted from database"}, 200
    except ValueError as ve:
         return {"status": "error", "message": str(ve)}, 400
    except Exception as e:
        return {"status":"error", "message":str(e)}, 500
