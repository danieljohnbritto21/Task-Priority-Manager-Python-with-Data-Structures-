from flask import Flask, render_template, request, jsonify
import heapq
from datetime import datetime

app = Flask(__name__)

class TaskPriorityManager:
    PRIORITY_MAP = {'High': 1, 'Medium': 2, 'Low': 3}

    def __init__(self):
        self.tasks = {}
        self.heap = []
        self.counter = 1

    def add_task(self, title, description, priority, deadline_str):
        if priority not in self.PRIORITY_MAP:
            return None, "Priority must be 'High', 'Medium', or 'Low'"
        
        try:
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
        except ValueError:
            return None, "Deadline must be in YYYY-MM-DD format"

        task_id = self.counter
        self.counter += 1

        self.tasks[task_id] = {
            'id': task_id,
            'title': title,
            'description': description,
            'priority': priority,
            'deadline': deadline,
            'status': 'Pending',
            'active': True
        }

        heapq.heappush(self.heap, (self.PRIORITY_MAP[priority], deadline, task_id))
        return self.tasks[task_id], None

    def delete_task(self, task_id):
        if task_id in self.tasks and self.tasks[task_id]['active']:
            self.tasks[task_id]['active'] = False
            return True
        return False

    def update_status(self, task_id, status):
        if task_id in self.tasks and self.tasks[task_id]['active']:
            self.tasks[task_id]['status'] = status
            return True
        return False

    def get_highest_priority_task(self):
        self._clean_heap()
        if not self.heap:
            return None
        _, _, task_id = self.heap[0]
        return self.tasks[task_id]

    def _clean_heap(self):
        while self.heap:
            priority_score, deadline, task_id = self.heap[0]
            if not self.tasks[task_id]['active']:
                heapq.heappop(self.heap)
                continue
            current_priority = self.PRIORITY_MAP[self.tasks[task_id]['priority']]
            current_deadline = self.tasks[task_id]['deadline']
            if priority_score != current_priority or deadline != current_deadline:
                heapq.heappop(self.heap)
                continue
            break

    def get_all_active_tasks(self):
        active_tasks = [t for t in self.tasks.values() if t['active']]
        return sorted(active_tasks, key=lambda x: (self.PRIORITY_MAP[x['priority']], x['deadline']))

manager = TaskPriorityManager()
# Add initial tasks for demonstration
manager.add_task("Fix Database Bug", "Resolve the critical connection timeout issue in production.", "High", "2026-04-22")
manager.add_task("Write Documentation", "Update the README with new installation steps.", "Low", "2026-04-25")
manager.add_task("Review PR #104", "Review the new frontend changes.", "Medium", "2026-04-23")

def task_to_dict(task):
    t = task.copy()
    t['deadline'] = t['deadline'].strftime("%Y-%m-%d")
    return t

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = manager.get_all_active_tasks()
    return jsonify([task_to_dict(t) for t in tasks])

@app.route('/api/tasks', methods=['POST'])
def add_task():
    data = request.json
    task, err = manager.add_task(data.get('title'), data.get('description'), data.get('priority'), data.get('deadline'))
    if err:
        return jsonify({'error': err}), 400
    return jsonify(task_to_dict(task)), 201

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    if manager.delete_task(task_id):
        return jsonify({'success': True})
    return jsonify({'error': 'Task not found'}), 404

@app.route('/api/tasks/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    if manager.delete_task(task_id):
        return jsonify({'success': True})
    return jsonify({'error': 'Task not found'}), 404

@app.route('/api/tasks/highest', methods=['GET'])
def highest_task():
    task = manager.get_highest_priority_task()
    if task:
        return jsonify(task_to_dict(task))
    return jsonify(None)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
