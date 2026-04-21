document.addEventListener('DOMContentLoaded', () => {
    const taskForm = document.getElementById('task-form');
    const taskList = document.getElementById('task-list');
    const highestTaskContent = document.getElementById('highest-task-content');

    // Load initial tasks
    fetchTasks();

    // Form Submit
    taskForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const newTask = {
            title: document.getElementById('title').value,
            description: document.getElementById('description').value,
            priority: document.getElementById('priority').value,
            deadline: document.getElementById('deadline').value
        };

        try {
            const res = await fetch('/api/tasks', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(newTask)
            });
            if (res.ok) {
                taskForm.reset();
                fetchTasks();
            } else {
                const data = await res.json();
                alert('Error: ' + data.error);
            }
        } catch (error) {
            console.error('Error adding task:', error);
        }
    });

    async function fetchTasks() {
        try {
            const [tasksRes, highestRes] = await Promise.all([
                fetch('/api/tasks'),
                fetch('/api/tasks/highest')
            ]);
            
            const tasks = await tasksRes.json();
            const highestTask = await highestRes.json();
            
            renderTasks(tasks);
            renderHighestTask(highestTask);
        } catch (error) {
            console.error('Error fetching tasks:', error);
        }
    }

    function renderTasks(tasks) {
        if (tasks.length === 0) {
            taskList.innerHTML = '<p style="color: var(--text-secondary); text-align: center; padding: 20px;">No active tasks. Add one to get started!</p>';
            return;
        }

        taskList.innerHTML = tasks.map(task => `
            <div class="task-card">
                <div class="task-info">
                    <div class="task-header">
                        <span class="task-title">${task.title}</span>
                        <span class="badge ${task.priority.toLowerCase()}">${task.priority}</span>
                    </div>
                    <p class="task-desc">${task.description || 'No description provided.'}</p>
                    <div class="task-meta">
                        <span>📅 ${task.deadline}</span>
                    </div>
                </div>
                <div class="task-actions">
                    <button class="complete" onclick="completeTask(${task.id})">✔ Complete</button>
                    <button class="delete" onclick="deleteTask(${task.id})">✖</button>
                </div>
            </div>
        `).join('');
    }

    function renderHighestTask(task) {
        if (!task) {
            highestTaskContent.innerHTML = '<p style="color: var(--text-secondary);">Your queue is empty!</p>';
            return;
        }

        highestTaskContent.innerHTML = `
            <div class="task-card" style="background: rgba(0,0,0,0.2); border: none;">
                <div class="task-info">
                    <div class="task-header">
                        <span class="task-title">${task.title}</span>
                        <span class="badge ${task.priority.toLowerCase()}">${task.priority}</span>
                    </div>
                    <p class="task-desc">${task.description || 'No description provided.'}</p>
                    <div class="task-meta">
                        <span>📅 ${task.deadline}</span>
                    </div>
                </div>
                <div class="task-actions">
                    <button class="complete" onclick="completeTask(${task.id})" style="padding: 10px 20px; font-weight: 600;">Let's do this! ✔</button>
                </div>
            </div>
        `;
    }

    window.completeTask = async (id) => {
        try {
            await fetch(`/api/tasks/${id}/complete`, { method: 'POST' });
            fetchTasks();
        } catch (error) {
            console.error('Error completing task:', error);
        }
    };

    window.deleteTask = async (id) => {
        if(!confirm('Are you sure you want to delete this task?')) return;
        try {
            await fetch(`/api/tasks/${id}`, { method: 'DELETE' });
            fetchTasks();
        } catch (error) {
            console.error('Error deleting task:', error);
        }
    };
});
