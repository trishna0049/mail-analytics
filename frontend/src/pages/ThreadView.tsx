import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useParams } from 'react-router-dom';
import { emailsApi } from '../services/api';
import { CheckCircle, HelpCircle, Calendar, Loader, Brain } from 'lucide-react';

const USER_ID = 'user-001';

export default function ThreadView() {
  const { threadId } = useParams<{ threadId: string }>();
  const queryClient = useQueryClient();
  const { data: thread, isLoading } = useQuery({
    queryKey: ['thread', threadId],
    queryFn: () => emailsApi.getThread(threadId!).then(r => r.data),
  });
  const processMutation = useMutation({
    mutationFn: () => emailsApi.processThread(threadId!, USER_ID),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['thread', threadId] });
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
    },
  });

  if (isLoading) return <div className="p-6 text-gray-400">Loading thread...</div>;
  if (!thread) return <div className="p-6 text-gray-400">Thread not found</div>;

  return (
    <div className="flex h-full">
      <div className="flex-1 p-6 overflow-auto">
        <div className="mb-4 flex items-center justify-between">
          <h1 className="text-xl font-bold text-gray-900">{thread.messages?.[0]?.subject || 'Email Thread'}</h1>
          {!thread.processed && (
            <button onClick={() => processMutation.mutate()} disabled={processMutation.isPending}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 transition-colors">
              {processMutation.isPending ? <Loader size={14} className="animate-spin" /> : <Brain size={14} />}
              {processMutation.isPending ? 'Processing...' : 'Analyze with AI'}
            </button>
          )}
        </div>
        <div className="space-y-4">
          {thread.messages?.map((msg: any) => (
            <div key={msg.id} className="bg-white rounded-xl border border-gray-200 p-4">
              <div className="flex items-center justify-between mb-3 pb-3 border-b border-gray-100">
                <div>
                  <p className="font-medium text-gray-900">{msg.sender}</p>
                  <p className="text-xs text-gray-400">To: {msg.recipients?.join(', ')}</p>
                </div>
                <p className="text-xs text-gray-400">{new Date(msg.timestamp).toLocaleString()}</p>
              </div>
              <p className="text-sm text-gray-700 whitespace-pre-wrap leading-relaxed">{msg.body}</p>
            </div>
          ))}
        </div>
      </div>
      <aside className="w-80 border-l border-gray-200 bg-white p-4 overflow-auto">
        <h2 className="font-bold text-gray-900 mb-4 flex items-center gap-2">
          <Brain size={16} className="text-blue-600" /> AI Insights
        </h2>
        {!thread.processed ? (
          <div className="text-center py-8 text-gray-400">
            <Brain size={32} className="mx-auto mb-2 opacity-30" />
            <p className="text-sm">Click "Analyze with AI" to extract insights</p>
          </div>
        ) : (
          <div className="space-y-4">
            {thread.priority && (
              <div className="bg-gray-50 rounded-lg p-3">
                <p className="text-xs font-semibold text-gray-500 uppercase mb-1">Priority</p>
                <span className={`text-sm font-medium px-2 py-1 rounded-full ${
                  thread.priority === 'urgent' ? 'bg-red-100 text-red-700' :
                  thread.priority === 'important' ? 'bg-yellow-100 text-yellow-700' : 'bg-blue-100 text-blue-700'
                }`}>{thread.priority}</span>
              </div>
            )}
            {thread.summary && (
              <div className="bg-gray-50 rounded-lg p-3">
                <p className="text-xs font-semibold text-gray-500 uppercase mb-2">Summary</p>
                <p className="text-sm text-gray-700 leading-relaxed">{thread.summary}</p>
              </div>
            )}
            {thread.decisions?.length > 0 && (
              <div className="bg-green-50 rounded-lg p-3">
                <p className="text-xs font-semibold text-green-700 uppercase mb-2 flex items-center gap-1">
                  <CheckCircle size={12} /> Decisions
                </p>
                <ul className="space-y-1">
                  {thread.decisions.map((d: string, i: number) => <li key={i} className="text-sm text-gray-700">• {d}</li>)}
                </ul>
              </div>
            )}
            {thread.questions?.length > 0 && (
              <div className="bg-yellow-50 rounded-lg p-3">
                <p className="text-xs font-semibold text-yellow-700 uppercase mb-2 flex items-center gap-1">
                  <HelpCircle size={12} /> Open Questions
                </p>
                <ul className="space-y-1">
                  {thread.questions.map((q: string, i: number) => <li key={i} className="text-sm text-gray-700">• {q}</li>)}
                </ul>
              </div>
            )}
            {thread.is_meeting && thread.meeting_details && (
              <div className="bg-purple-50 rounded-lg p-3">
                <p className="text-xs font-semibold text-purple-700 uppercase mb-2 flex items-center gap-1">
                  <Calendar size={12} /> Meeting Detected
                </p>
                {thread.meeting_details.times?.length > 0 && <p className="text-sm text-gray-700">Time: {thread.meeting_details.times.join(', ')}</p>}
                {thread.meeting_details.participants?.length > 0 && <p className="text-sm text-gray-700 mt-1">People: {thread.meeting_details.participants.join(', ')}</p>}
              </div>
            )}
          </div>
        )}
      </aside>
    </div>
  );
}
