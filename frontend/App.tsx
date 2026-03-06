import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider, useAuth } from './context/AuthContext';
import Dashboard from './pages/Dashboard';
import TaskBoard from './pages/TaskBoard';
import ThreadView from './pages/ThreadView';
import Search from './pages/Search';
import Demo from './pages/Demo';
import Login from './pages/Login';
import AuthCallback from './pages/AuthCallback';
import { Mail, CheckSquare, Search as SearchIcon, LayoutDashboard, Zap, LogOut } from 'lucide-react';

const queryClient = new QueryClient();

function AppLayout() {
  const { user, logout, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center mx-auto mb-3">
            <Mail size={20} className="text-white" />
          </div>
          <p className="text-gray-500 text-sm">Loading MailMind...</p>
        </div>
      </div>
    );
  }

  // Allow callback route without auth
  if (window.location.pathname === '/auth/callback') {
    return <AuthCallback />;
  }

  if (!user) return <Login />;

  return (
    <div className="flex h-screen bg-gray-50">
      <aside className="w-64 bg-white border-r border-gray-200 flex flex-col">
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <Mail size={16} className="text-white" />
            </div>
            <span className="text-xl font-bold text-gray-900">MailMind</span>
          </div>
          <p className="text-xs text-gray-500 mt-1">AI Email Intelligence</p>
        </div>
        <nav className="flex-1 p-4 space-y-1">
          {[
            { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
            { to: '/tasks', icon: CheckSquare, label: 'Task Board' },
            { to: '/search', icon: SearchIcon, label: 'Search' },
            { to: '/demo', icon: Zap, label: 'Demo / Test' },
          ].map(({ to, icon: Icon, label }) => (
            <NavLink key={to} to={to} end
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  isActive ? 'bg-blue-50 text-blue-700' : 'text-gray-600 hover:bg-gray-100'
                }`}>
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="p-4 border-t border-gray-200">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center text-xs font-bold text-blue-600">
              {user.name.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">{user.name}</p>
              <p className="text-xs text-gray-500 truncate">{user.email}</p>
            </div>
            <button onClick={logout} title="Sign out"
              className="p-1.5 hover:bg-gray-100 rounded-lg text-gray-400 hover:text-gray-600 transition-colors">
              <LogOut size={14} />
            </button>
          </div>
        </div>
      </aside>
      <main className="flex-1 overflow-auto">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/tasks" element={<TaskBoard />} />
          <Route path="/thread/:threadId" element={<ThreadView />} />
          <Route path="/search" element={<Search />} />
          <Route path="/demo" element={<Demo />} />
          <Route path="/auth/callback" element={<AuthCallback />} />
        </Routes>
      </main>
    </div>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <AppLayout />
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}

export default App;
