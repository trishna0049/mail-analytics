import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { tasksApi } from '../services/api';
import { Task } from '../services/types';
import { CheckCircle, User, Calendar, Trash2 } from 'lucide-react';

const USER_ID = 'user-001';
const columns = [
  { key: 'pending', label: 'Pending', color: 'bg-gray-100', dot: 'bg-gray-400' },
  { key: 'in_progress', label: 'In Progress', color: 'bg-blue-50', dot: 'bg-blue-500' },
  { key: 'done', label: 'Done', color: 'bg-green-50', dot: 'bg-green-500' },
];
const priorityColors: Record<string, string> = {
  high: 'text-red-600 bg-red-50 border-red-200',
  medium: 'text-yellow-600 bg-yellow-50 border-yellow-200',
  low: 'text-gray-600 bg-gray-50 border-gray-200',
};

export default function TaskBoard() {
  const queryClient = useQueryClient();
  const { data: tasks = [], isLoading } = useQuery({
    queryKey: ['tasks', USER_ID],
    queryFn: () => tasksApi.getTasks(USER_ID).then(r => r.data),
  });
  const updateMutation = useMutation({
    mutationFn: ({ taskId, data }: { taskId: string; data: any }) => tasksApi.updateTask(taskId, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['tasks'] }),
  });
  const deleteMutation = useMutation({
    mutationFn: (taskId: string) => tasksApi.deleteTask(taskId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['tasks'] }),
  });

  if (isLoading) return <div className="p-6 text-gray-400">Loading tasks...</div>;

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Task Board</h1>
        <p className="text-gray-500 text-sm mt-1">AI-extracted tasks from your emails</p>
      </div>
      {tasks.length === 0 ? (
        <div className="bg-white rounded-xl border border-gray-200 p-12 text-center">
          <CheckCircle size={40} className="text-gray-300 mx-auto mb-3" />
          <p className="text-gray-500 font-medium">No tasks yet</p>
          <p className="text-gray-400 text-sm mt-1">Process email threads to extract tasks automatically</p>
        </div>
      ) : (
        <div className="grid grid-cols-3 gap-4">
          {columns.map(col => {
            const colTasks = tasks.filter((t: Task) => t.status === col.key);
            return (
              <div key={col.key} className={`${col.color} rounded-xl p-4`}>
                <div className="flex items-center gap-2 mb-4">
                  <div className={`w-2 h-2 rounded-full ${col.dot}`} />
                  <h3 className="font-semibold text-gray-700">{col.label}</h3>
                  <span className="ml-auto text-xs bg-white rounded-full px-2 py-0.5 text-gray-500 font-medium">{colTasks.length}</span>
                </div>
                <div className="space-y-3">
                  {colTasks.map((task: Task) => (
                    <div key={task.id} className="bg-white rounded-lg p-3 shadow-sm border border-gray-100">
                      <p className="text-sm text-gray-800 font-medium mb-2 leading-snug">{task.description}</p>
                      <div className="flex flex-wrap gap-1 mb-2">
                        <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${priorityColors[task.priority]}`}>{task.priority}</span>
                        {task.owner && (
                          <span className="text-xs px-2 py-0.5 rounded-full bg-purple-50 text-purple-600 border border-purple-200 flex items-center gap-1">
                            <User size={10} /> {task.owner}
                          </span>
                        )}
                        {task.deadline && (
                          <span className="text-xs px-2 py-0.5 rounded-full bg-orange-50 text-orange-600 border border-orange-200 flex items-center gap-1">
                            <Calendar size={10} /> {task.deadline}
                          </span>
                        )}
                      </div>
                      <div className="flex gap-1 mt-2">
                        {columns.filter(c => c.key !== col.key).map(c => (
                          <button key={c.key}
                            onClick={() => updateMutation.mutate({ taskId: task.id, data: { status: c.key } })}
                            className="text-xs px-2 py-1 bg-gray-100 hover:bg-gray-200 rounded text-gray-600 transition-colors">
                            → {c.label}
                          </button>
                        ))}
                        <button onClick={() => deleteMutation.mutate(task.id)}
                          className="ml-auto text-xs p-1 hover:bg-red-50 rounded text-red-400 transition-colors">
                          <Trash2 size={12} />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
