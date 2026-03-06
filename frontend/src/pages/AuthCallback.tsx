import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Mail } from 'lucide-react';

export default function AuthCallback() {
  const navigate = useNavigate();
  const { loginWithToken } = useAuth();

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const token = params.get('token');
    const user_id = params.get('user_id');
    const name = params.get('name');
    const email = params.get('email');
    const error = params.get('error');

    if (error) {
      navigate('/?error=google_auth_failed');
      return;
    }

    if (token && user_id && name && email) {
      loginWithToken({ access_token: token, user_id, name, email });
      navigate('/');
    } else {
      navigate('/');
    }
  }, []);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="text-center">
        <div className="w-12 h-12 bg-blue-600 rounded-xl flex items-center justify-center mx-auto mb-4">
          <Mail size={22} className="text-white" />
        </div>
        <p className="text-gray-600 font-medium">Signing you in...</p>
        <p className="text-gray-400 text-sm mt-1">Please wait</p>
      </div>
    </div>
  );
}
