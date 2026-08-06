import { useQuery } from '@tanstack/react-query';
import { emailsApi } from '../services/api';
import { EmailThread } from '../services/types';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { AlertCircle, Star, Info, Mail, CheckCircle, Clock } from 'lucide-react';

const priorityConfig: Record<string, { color: string }> = {
  urgent: { color: 'bg-red-100 text-red-700 border-red-200' },
  important: { color: 'bg-yellow-100 text-yellow-700 border-yellow-200' },
  informational: { color: 'bg-blue-100 text-blue-700 border-blue-200' },
};

export default function Dashboard() {
  const { user } = useAuth();
  
  const { data: threads = [], isLoading } = useQuery({
    queryKey: ['threads', user?.user_id],
    queryFn: () => user?.user_id ? emailsApi.getThreads(user.user_id).then(r => r.data) : Promise.resolve([]),
    enabled: !!user?.user_id,
  });

  const urgent = threads.filter((t: EmailThread) => t.priority === 'urgent');
  const important = threads.filter((t: EmailThread) => t.priority === 'important');
  const processed = threads.filter((t: EmailThread) => t.processed);

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 text-sm mt-1">Your email intelligence overview</p>
      </div>
      <div className="grid grid-cols-4 gap-4 mb-6">
        {[
          { label: 'Total Threads', value: threads.length, icon: Mail, color: 'text-blue-600', bg: 'bg-blue-50' },
          { label: 'Urgent', value: urgent.length, icon: AlertCircle, color: 'text-red-600', bg: 'bg-red-50' },
          { label: 'Important', value: important.length, icon: Star, color: 'text-yellow-600', bg: 'bg-yellow-50' },
          { label: 'Processed', value: processed.length, icon: CheckCircle, color: 'text-green-600', bg: 'bg-green-50' },
        ].map(({ label, value, icon: Icon, color, bg }) => (
          <div key={label} className="bg-white rounded-xl border border-gray-200 p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">{label}</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
              </div>
              <div className={`w-10 h-10 ${bg} rounded-lg flex items-center justify-center`}>
                <Icon size={20} className={color} />
              </div>
            </div>
          </div>
        ))}
      </div>
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="p-4 border-b border-gray-200">
          <h2 className="font-semibold text-gray-900">Email Threads</h2>
        </div>
        {isLoading ? (
          <div className="p-8 text-center text-gray-400">Loading threads...</div>
        ) : threads.length === 0 ? (
          <div className="p-8 text-center">
            <Mail size={40} className="text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500 font-medium">No threads yet</p>
            <p className="text-gray-400 text-sm mt-1">Go to Demo tab to add sample emails</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-100">
            {threads.map((thread: EmailThread) => {
              const config = thread.priority ? priorityConfig[thread.priority] : null;
              const subject = thread.messages?.[0]?.subject || 'No subject';
              const sender = thread.messages?.[0]?.sender || 'Unknown';
              return (
                <Link key={thread.thread_id} to={`/thread/${thread.thread_id}`}
                  className="flex items-center gap-4 p-4 hover:bg-gray-50 transition-colors">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <p className="font-medium text-gray-900 truncate">{subject}</p>
                      {config && (
                        <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${config.color}`}>
                          {thread.priority}
                        </span>
                      )}
                      {thread.is_meeting && (
                        <span className="text-xs px-2 py-0.5 rounded-full bg-purple-100 text-purple-700 border border-purple-200">
                          meeting
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-gray-500 truncate">From: {sender}</p>
                    {thread.summary && <p className="text-sm text-gray-400 truncate mt-1">{thread.summary}</p>}
                  </div>
                  <div className="flex items-center gap-3 text-xs text-gray-400">
                    {thread.processed && <CheckCircle size={14} className="text-green-500" />}
                    <Clock size={14} />
                    {new Date(thread.created_at).toLocaleDateString()}
                  </div>
                </Link>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
