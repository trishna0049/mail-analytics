import { useState } from 'react';
import { emailsApi } from '../services/api';
import { useQueryClient } from '@tanstack/react-query';
import { useAuth } from '../context/AuthContext';
import { Zap, CheckCircle, Loader } from 'lucide-react';

const SAMPLE_THREADS = (userId: string) => {
  const timestamp = Date.now();
  return [
    {
      thread_id: `thread-001-${timestamp}`, user_id: userId,
      messages: [{
        id: `msg-001-${timestamp}`, thread_id: `thread-001-${timestamp}`,
        sender: 'sarah@company.com', recipients: ['team@company.com'],
        subject: 'Marketing Campaign - Action Required',
        body: 'Hi team,\n\nWe need to finalize the Q2 marketing campaign by Friday. Alex please send the proposal by tomorrow. John, can you review the budget and approve it ASAP?\n\nWe decided to go with the digital-first approach. The campaign launch is scheduled for next Monday.\n\nThis is urgent - client is waiting.\n\nBest, Sarah',
        timestamp: new Date().toISOString()
      }],
      priority: 'urgent',
      processed: false, decisions: [], questions: [], is_meeting: false, created_at: new Date().toISOString()
    },
    {
      thread_id: `thread-002-${timestamp}`, user_id: userId,
      messages: [{
        id: `msg-002-${timestamp}`, thread_id: `thread-002-${timestamp}`,
        sender: 'mike@company.com', recipients: ['dev@company.com'],
        subject: 'Sprint Planning Meeting',
        body: 'Hey team,\n\nLet\'s schedule a zoom meeting for sprint planning. Can everyone join on Tuesday at 2pm?\n\nPlease review the backlog before the meeting. We need to complete the authentication module by end of week.\n\nWho is available? Is the API integration done?\n\nThanks, Mike',
        timestamp: new Date().toISOString()
      }],
      priority: 'important',
      processed: false, decisions: [], questions: [], is_meeting: true, created_at: new Date().toISOString()
    },
    {
      thread_id: `thread-003-${timestamp}`, user_id: userId,
      messages: [{
        id: `msg-003-${timestamp}`, thread_id: `thread-003-${timestamp}`,
        sender: 'ceo@company.com', recipients: ['all@company.com'],
        subject: 'Q1 Report - Please Review',
        body: 'All,\n\nPlease find attached the Q1 report. Finance team, prepare the summary presentation by end of day.\n\nWe agreed to expand to 3 new markets in Q2. Lisa will coordinate the market research.\n\nLet me know if you have any questions.\n\nRegards',
        timestamp: new Date().toISOString()
      }],
      priority: 'informational',
      processed: false, decisions: [], questions: [], is_meeting: false, created_at: new Date().toISOString()
    }
  ];
};

export default function Demo() {
  const { user } = useAuth();
  const [status, setStatus] = useState<Record<string, string>>({});
  const queryClient = useQueryClient();

  const sampleThreads = SAMPLE_THREADS(user?.user_id || 'user-001');

  const addThread = async (thread: any) => {
    setStatus(s => ({ ...s, [thread.thread_id]: 'adding' }));
    try {
      await emailsApi.createThread(thread);
      setStatus(s => ({ ...s, [thread.thread_id]: 'added' }));
      queryClient.invalidateQueries({ queryKey: ['threads'] });
    } catch (e: any) {
      console.error('Error adding thread:', e);
      setStatus(s => ({ ...s, [thread.thread_id]: 'error' }));
      alert(`Error adding thread: ${e.response?.data?.detail || e.message}`);
    }
  };

  const addAll = async () => { for (const t of sampleThreads) await addThread(t); };

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Demo / Test</h1>
        <p className="text-gray-500 text-sm mt-1">Add sample email threads to test MailMind</p>
      </div>
      <div className="bg-blue-50 border border-blue-200 rounded-xl p-4 mb-6">
        <p className="text-sm text-blue-700 font-medium mb-1">How to test:</p>
        <ol className="text-sm text-blue-600 space-y-1 list-decimal list-inside">
          <li>Add sample threads below</li>
          <li>Go to Dashboard and click a thread</li>
          <li>Click "Analyze with AI" to extract tasks</li>
          <li>Check Task Board to see extracted tasks</li>
        </ol>
      </div>
      <button onClick={addAll}
        className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors mb-6">
        <Zap size={14} /> Add All Sample Threads
      </button>
      <div className="space-y-4">
        {sampleThreads.map(thread => (
          <div key={thread.thread_id} className="bg-white rounded-xl border border-gray-200 p-4">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="font-medium text-gray-900">{thread.messages[0].subject}</p>
                <p className="text-sm text-gray-500 mt-1">From: {thread.messages[0].sender}</p>
                <p className="text-sm text-gray-400 mt-2 line-clamp-2">{thread.messages[0].body}</p>
              </div>
              <button onClick={() => addThread(thread)}
                disabled={['adding','added'].includes(status[thread.thread_id])}
                className="ml-4 flex items-center gap-2 px-3 py-1.5 bg-gray-100 hover:bg-gray-200 disabled:opacity-50 rounded-lg text-sm font-medium text-gray-700 transition-colors">
                {status[thread.thread_id] === 'adding' && <Loader size={12} className="animate-spin" />}
                {status[thread.thread_id] === 'added' && <CheckCircle size={12} className="text-green-500" />}
                {status[thread.thread_id] === 'added' ? 'Added!' : status[thread.thread_id] === 'adding' ? 'Adding...' : 'Add Thread'}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
