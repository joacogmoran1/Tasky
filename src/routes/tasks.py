from uuid import UUID

# Flask
from flask import Blueprint, current_app, request, jsonify
from flask_login import login_required, current_user

# Rate limits
from src.limiter import limit_tasks

# Queries
from src.database.queries.tasks import fetch_tasks, create_new_task, update_task, delete_task

# Utils
from src.utils.validateName import validateName
from src.utils.validateDescription import validateDescription


tasks_bp = Blueprint("tasks", __name__)


# Turns a database row into data that can be sent as JSON
def serialize_task(task):
    return {
        "id": str(task["id"]),
        "name": task["name"],
        "description": task["description"],
        "created_at": task["created_at"].isoformat(),
    }


@tasks_bp.route("/api/tasks/getall", methods=["GET"])
@login_required
def get_all_tasks():
    try:
        tasks = fetch_tasks(current_user.id)
        return jsonify({
            "state": True,
            "message": "Tasks fetched successfully",
            "data": [serialize_task(task) for task in tasks],
        }), 200
    except Exception:
        current_app.logger.exception("Unable to get tasks")
        return jsonify({"state": False, "message": "Unable to get tasks"}), 500


@tasks_bp.route("/api/tasks/create", methods=["POST"])
@login_required
@limit_tasks
def create_task():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        name = data.get("name")
        description = data.get("description")

        name = name.strip() if isinstance(name, str) else name
        description = description.strip() if isinstance(description, str) else description

        if not validateName(name):
            return jsonify({"state": False, "message": "Name must be between 3 and 255 characters."}), 400

        if not validateDescription(description):
            return jsonify({"state": False, "message": "Description must be up to 255 characters."}), 400

        task = create_new_task(current_user.id, name, description)

        return jsonify({
            "state": True,
            "message": "Task created successfully",
            "data": serialize_task(task),
        }), 200
    except Exception:
        current_app.logger.exception("Unable to create task")
        return jsonify({"state": False, "message": "Unable to create task"}), 500


@tasks_bp.route("/api/tasks/update", methods=["PUT"])
@login_required
@limit_tasks
def edit_task():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        # UUID raises an error if the id does not have a valid format
        try:
            task_id = str(UUID(data.get("id")))
        except (AttributeError, TypeError, ValueError):
            return jsonify({"state": False, "message": "Invalid task id"}), 400

        name = data.get("name")
        description = data.get("description")

        name = name.strip() if isinstance(name, str) else name
        description = description.strip() if isinstance(description, str) else description

        if not validateName(name):
            return jsonify({"state": False, "message": "Name must be between 3 and 255 characters."}), 400

        if not validateDescription(description):
            return jsonify({"state": False, "message": "Description must be up to 255 characters."}), 400

        task = update_task(current_user.id, task_id, name, description)
        if task is None:
            return jsonify({"state": False, "message": "Task not found"}), 404

        return jsonify({
            "state": True,
            "message": "Task updated successfully",
            "data": serialize_task(task),
        }), 200
    except Exception:
        current_app.logger.exception("Unable to update task")
        return jsonify({"state": False, "message": "Unable to update task"}), 500


@tasks_bp.route("/api/tasks/delete", methods=["DELETE"])
@login_required
@limit_tasks
def remove_task():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        # UUID raises an error if the id does not have a valid format
        try:
            task_id = str(UUID(data.get("id")))
        except (AttributeError, TypeError, ValueError):
            return jsonify({"state": False, "message": "Invalid task id"}), 400

        if not delete_task(current_user.id, task_id):
            return jsonify({"state": False, "message": "Task not found"}), 404

        return jsonify({"state": True, "message": "Task deleted successfully"}), 200
    except Exception:
        current_app.logger.exception("Unable to delete task")
        return jsonify({"state": False, "message": "Unable to delete task"}), 500
