import { useQuery } from '@tanstack/react-query';
import { authorizedRequest } from '../auth/session';

export interface GroupDay {
  date: string;
  enough: boolean;
  people: number | null;
  active_min: number | null;
  longest_min: number | null;
  breaks: number | null;
  after_hours_min: number | null;
}

export interface Team {
  name: string;
  members: number;
  min_people: number;
  days: GroupDay[];
}

export function useTeam(today: string) {
  return useQuery({
    queryKey: ['team', today],
    queryFn: () => authorizedRequest<Team>(`/team/trend?to=${today}&days=28`),
    refetchInterval: 60_000,
  });
}
