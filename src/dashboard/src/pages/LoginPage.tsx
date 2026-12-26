import { Alert, Button, Form, Input } from 'antd';
import { useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { ApiError } from '../api/client';
import { signIn, useSession } from '../auth/session';
import styles from './LoginPage.module.css';

interface Fields {
  email: string;
  password: string;
}

export function LoginPage() {
  const { user, expired } = useSession();
  const location = useLocation();
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  if (user) {
    const from = (location.state as { from?: string } | null)?.from;
    return <Navigate to={from ?? '/'} replace />;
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
      <img className={styles.logo} src="/bond-logo.png" alt="BOND" />
      <h1>
        BOND watches <em>how</em> you work, never <em>what</em> you write.
      </h1>
      <p className={`muted ${styles.lead}`}>Sign in to see your own work rhythm.</p>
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
        <Button type="primary" htmlType="submit" loading={loading}>
          Sign in
        </Button>
      </Form>
    </main>
  );
}

function explain(reason: unknown): string {
  const status = reason instanceof ApiError ? reason.status : -1;
  if (status === 401 || status === 400) return 'Wrong e-mail or password.';
  if (status === 0) return 'The server does not answer. Check your connection and try again.';
  return 'Something went wrong on the server. Try again in a minute.';
}
