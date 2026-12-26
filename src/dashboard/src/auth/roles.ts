import type { Role } from './session';

/** Who can open the team pages. They show totals only, for groups of 5 or more people. */
export const TEAM_ROLES: Role[] = ['manager', 'hr_admin'];
