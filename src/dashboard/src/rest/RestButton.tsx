import { Button, Dropdown } from 'antd';
import { startRest } from './rest';

const MINUTES = [5, 10, 15];

export function RestButton({ label = 'Take a break' }: { label?: string }) {
  return (
    <Dropdown
      trigger={['click']}
      menu={{
        items: MINUTES.map((minutes) => ({ key: minutes, label: `${minutes} minutes` })),
        onClick: ({ key }) => startRest(Number(key)),
      }}
    >
      <Button size="large" type="primary">
        {label}
      </Button>
    </Dropdown>
  );
}
