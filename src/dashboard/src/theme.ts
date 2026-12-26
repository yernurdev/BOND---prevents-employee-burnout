import type { ThemeConfig } from 'antd';

/** The colors of the prototype for Ant Design. The same values are CSS variables in styles.css. */
export const theme: ThemeConfig = {
  token: {
    colorPrimary: '#3b5bff',
    colorText: '#0b0b0c',
    colorTextSecondary: '#5e626b',
    colorBorder: '#e7e8ec',
    colorBorderSecondary: '#e7e8ec',
    borderRadius: 8,
    borderRadiusLG: 12,
    fontFamily: 'var(--font-sans)',
    fontSize: 15,
  },
  components: {
    Button: { borderRadius: 999, borderRadiusLG: 999, controlHeightLG: 48, fontWeight: 600 },
  },
};
