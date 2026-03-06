import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import axios from 'axios';

interface User {
  user_id: string;
  email: string;
  name: string;
  access_token: string;
}

interface AuthContextType {
  user: User | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, name: string, password: string) => Promise<void>;
  loginWithToken: (data: { access_token: string; user_id: string; name: string; email: string }) => void;
  logout: () => void;
  isLoading: boolean;
}

const AuthContext = createContext<AuthContextType | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem('mailmind_user');
    if (stored) {
      const parsed = JSON.parse(stored);
      setUser(parsed);
      axios.defaults.headers.common['Authorization'] = `Bearer ${parsed.access_token}`;
    }
    setIsLoading(false);
  }, []);

  const setUserData = (userData: User) => {
    setUser(userData);
    localStorage.setItem('mailmind_user', JSON.stringify(userData));
    axios.defaults.headers.common['Authorization'] = `Bearer ${userData.access_token}`;
  };

  const login = async (email: string, password: string) => {
    const form = new URLSearchParams();
    form.append('username', email);
    form.append('password', password);
    const res = await axios.post('http://127.0.0.1:8000/auth/login', form, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
    setUserData(res.data);
  };

  const register = async (email: string, name: string, password: string) => {
    const res = await axios.post('http://127.0.0.1:8000/auth/register', { email, name, password });
    setUserData(res.data);
  };

  const loginWithToken = (data: { access_token: string; user_id: string; name: string; email: string }) => {
    const userData: User = {
      user_id: data.user_id,
      email: data.email,
      name: data.name,
      access_token: data.access_token,
    };
    setUserData(userData);
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('mailmind_user');
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider value={{ user, login, register, loginWithToken, logout, isLoading }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
