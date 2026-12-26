import { Alert, Button, Form, Input } from 'antd';
import { useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { ApiError } from '../api/client';
import { signIn, useSession } from '../auth/session';
import { usePageTitle } from '../usePageTitle';
import styles from './LoginPage.module.css';

interface Fields {
  email: string;
  password: string;
}

// a work day: gaps are breaks
const BARS = [
  58, 66, 61, 74, 70, 63, 0, 0, 55, 72, 80, 68, 77, 84, 73, 66, 0, 0, 0, 0, 62, 70, 59, 75, 0, 52,
  60, 48,
];

export function LoginPage() {
  usePageTitle('Sign in');
  const { user, expired } = useSession();
  const location = useLocation();
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  if (user) {
    const from = (location.state as { from?: string } | null)?.from;
    // '/' picks the start page of the role, it can be another person now
    return <Navigate to={from && from !== '/today' ? from : '/'} replace />;
  }

  async function submit({ email, password }: Fields) {
    setError(null);
    setLoading(true);
    try {
      await signIn(email.trim(), password);
    } catch (reason) {
      setError(explain(reason));
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className={styles.page}>
      <section className={styles.intro}>
        <div>
          <h1>BOND watches how you work, never what you write.</h1>
          <p>See your own work rhythm, what is different from your usual days, and when to rest.</p>
        </div>
        <div className={styles.bars} aria-hidden>
          {BARS.map((height, i) => (
            <i key={i} style={{ height: `${height}%` }} />
          ))}
        </div>
      </section>
      <div className={styles.form}>
        <img className={styles.logo} src="/bond-logo.png" alt="BOND" />
        <h2>Sign in</h2>
        {error ? (
          <Alert className={styles.alert} type="error" showIcon title={error} />
        ) : (
          expired && (
            <Alert
              className={styles.alert}
              type="info"
              showIcon
              title="Your session has ended. Please sign in again."
            />
          )
        )}
        <Form<Fields> layout="vertical" size="large" requiredMark={false} onFinish={submit}>
          <Form.Item
            name="email"
            label="E-mail"
            rules={[{ required: true, type: 'email', message: 'Enter your e-mail' }]}
            validateTrigger="onBlur"
          >
            <Input type="email" autoComplete="username" autoFocus />
          </Form.Item>
          <Form.Item
            name="password"
            label="Password"
            rules={[{ required: true, message: 'Enter your password' }]}
            validateTrigger="onBlur"
          >
            <Input.Password autoComplete="current-password" />
          </Form.Item>
          <Button block type="primary" htmlType="submit" loading={loading}>
            Sign in
          </Button>
        </Form>
      </div>
    </main>
  );
}

function explain(reason: unknown): string {
  const status = reason instanceof ApiError ? reason.status : -1;
  if (status === 401 || status === 400) return 'Wrong e-mail or password.';
  if (status === 0) return 'The server does not answer. Check your connection and try again.';
  return 'Something went wrong on the server. Try again in a minute.';
}
