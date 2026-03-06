import { useState } from 'react';
import { searchApi } from '../services/api';
import { Search as SearchIcon, Mail } from 'lucide-react';
import { Link } from 'react-router-dom';

const USER_ID = 'user-001';

export default function Search() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true); setSearched(true);
    try {
      const res = await searchApi.search(query, USER_ID);
      setResults(res.data);
    } catch { setResults([]); }
    finally { setLoading(false); }
  };

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Search Emails</h1>
        <p className="text-gray-500 text-sm mt-1">Search through your email threads</p>
      </div>
      <div className="flex gap-2 mb-6">
        <div className="flex-1 relative">
          <SearchIcon size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input type="text" value={query} onChange={e => setQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSearch()}
            placeholder='e.g. "marketing campaign" or "project deadline"'
            className="w-full pl-9 pr-4 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <button onClick={handleSearch} disabled={loading}
          className="px-4 py-2.5 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 transition-colors">
          {loading ? 'Searching...' : 'Search'}
        </button>
      </div>
      {searched && (
        <div className="bg-white rounded-xl border border-gray-200">
          {results.length === 0 ? (
            <div className="p-8 text-center text-gray-400">
              <Mail size={32} className="mx-auto mb-2 opacity-30" />
              <p>No results found for "{query}"</p>
            </div>
          ) : (
            <div className="divide-y divide-gray-100">
              {results.map((thread: any) => (
                <Link key={thread.thread_id} to={`/thread/${thread.thread_id}`}
                  className="block p-4 hover:bg-gray-50 transition-colors">
                  <p className="font-medium text-gray-900">{thread.messages?.[0]?.subject || 'No subject'}</p>
                  <p className="text-sm text-gray-500 mt-1">{thread.summary || 'No summary available'}</p>
                </Link>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
