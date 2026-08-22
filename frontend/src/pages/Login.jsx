import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const redirectPath = location.state?.from?.pathname || '/dashboard';
  const signupMessage = location.state?.signupMessage;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(email, password);
      navigate(redirectPath, { replace: true });
    } catch (err) {
      console.error('Login error:', err);
      setError(
        err.message || 'Invalid email or password. Please verify your credentials and try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="row justify-content-center py-5">
      <div className="col-12 col-md-8 col-lg-5">
        <div className="card shield-card p-4 p-sm-5">
          <div className="text-center mb-4">
            <div className="d-inline-flex p-3 rounded-circle bg-dark border border-info border-opacity-25 mb-3">
              <i className="bi bi-shield-lock text-info fs-3"></i>
            </div>
            <h3 className="fw-bold text-white">Log in to EvidenceIQ</h3>
            <p className="text-secondary small">Access your active fraud investigation cases</p>
          </div>

          {signupMessage && (
            <div className="alert alert-success border-0 bg-success bg-opacity-10 text-success py-2 px-3 small d-flex align-items-center gap-2 mb-3" role="alert">
              <i className="bi bi-check-circle-fill flex-shrink-0"></i>
              <div>{signupMessage}</div>
            </div>
          )}

          {error && (
            <div className="alert alert-danger border-0 bg-danger bg-opacity-10 text-danger py-2 px-3 small d-flex align-items-center gap-2 mb-3" role="alert">
              <i className="bi bi-exclamation-triangle-fill flex-shrink-0"></i>
              <div>{error}</div>
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label className="form-label text-secondary small">Email Address</label>
              <div className="input-group">
                <span className="input-group-text bg-dark border-secondary border-opacity-25 text-secondary">
                  <i className="bi bi-envelope"></i>
                </span>
                <input
                  type="email"
                  className="form-control bg-dark text-light border-secondary border-opacity-25"
                  placeholder="name@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  disabled={loading}
                />
              </div>
            </div>

            <div className="mb-4">
              <label className="form-label text-secondary small">Password</label>
              <div className="input-group">
                <span className="input-group-text bg-dark border-secondary border-opacity-25 text-secondary">
                  <i className="bi bi-key"></i>
                </span>
                <input
                  type="password"
                  className="form-control bg-dark text-light border-secondary border-opacity-25"
                  placeholder="••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  disabled={loading}
                />
              </div>
            </div>

            <button
              type="submit"
              className="btn btn-info w-100 py-2 fw-semibold text-dark mb-3"
              disabled={loading}
            >
              {loading ? (
                <>
                  <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                  Signing In...
                </>
              ) : (
                'Log In'
              )}
            </button>

            <div className="text-center">
              <span className="text-secondary small">
                Don't have an account?{' '}
                <Link to="/signup" className="text-info text-decoration-none">
                  Sign up
                </Link>
              </span>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
