import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in on mount
    api.get('/auth/me/')
      .then(res => {
        if (res.data.success) {
          setUser(res.data.data);
        }
      })
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, []);

  const login = async (email, password) => {
    const res = await api.post('/auth/login/', { email, password });
    if (res.data.success) {
      setUser(res.data.data);
    }
    return res.data;
  };

  const logout = async () => {
    await api.post('/auth/logout/');
    setUser(null);
  };

  const register = async (userData) => {
    const res = await api.post('/auth/register/', userData);
    return res.data;
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, register }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
