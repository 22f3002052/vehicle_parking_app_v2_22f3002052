from flask import Blueprint, request, jsonify, send_file, current_app
from flask_restful import Api, Resource
from flask_security import auth_required, current_user
from worker.tasks import create_csv
from celery.result import AsyncResult
import os

export_bp = Blueprint("export_api", __name__)
api = Api(export_bp)

class ExportCSV(Resource):
    @auth_required()
    def post(self):
        if not current_user.is_authenticated:
            return {'message': 'Unauthorized'}, 401
            
        data = request.get_json() or {}
        report_type = data.get('report_type')
        
        # If user is requesting their own history
        if not report_type:
            # Default to user history if no type specified
            task = create_csv.delay(user_id=current_user.id)
        elif report_type == 'admin_lots':
            if not current_user.has_role('admin'):
                return {'message': 'Unauthorized'}, 403
            task = create_csv.delay(report_type='admin_lots')
        else:
            return {'message': 'Invalid report type'}, 400
            
        return {'task_id': task.id}, 202

class ExportStatus(Resource):
    @auth_required("token", "session")
    def get(self, task_id):
        task_result = AsyncResult(task_id)
        
        if task_result.state == 'PENDING':
            return {'state': 'PENDING', 'status': 'Task is pending...'}, 202
        elif task_result.state != 'FAILURE':
            if task_result.state == 'SUCCESS':
                filepath = task_result.result
                
                if os.path.exists(filepath):
                     return send_file(filepath, as_attachment=True)
                else:
                    return {'state': 'FAILURE', 'status': 'File not found'}, 404
            
            return {'state': task_result.state, 'status': str(task_result.info)}, 200
        else:
            return {'state': 'FAILURE', 'status': str(task_result.info)}, 500

api.add_resource(ExportCSV, "/export/csv")
api.add_resource(ExportStatus, "/export/csv/<task_id>")
